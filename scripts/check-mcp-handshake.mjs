#!/usr/bin/env node
import { spawn, spawnSync } from "node:child_process";
import {
  existsSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { basename, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { ROOT, loadCatalog } from "./plugin-surfaces.mjs";

const DEFAULT_TIMEOUT_MS = 60000;
const SEMVER_PIN_RE =
  /^(?:@[a-z0-9._-]+\/)?[a-z0-9._-]+@\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$/i;
const NPX_VALUE_FLAGS = new Set([
  "-c",
  "--call",
  "--shell",
  "--userconfig",
  "--cache",
  "--registry",
]);
const INITIALIZE_REQUEST = `${JSON.stringify({
  jsonrpc: "2.0",
  id: 1,
  method: "initialize",
  params: {
    protocolVersion: "2024-11-05",
    capabilities: {},
    clientInfo: { name: "dstack-mcp-handshake", version: "1.0.0" },
  },
})}\n`;

function usage() {
  process.stderr.write(
    "usage: node scripts/check-mcp-handshake.mjs [--timeout <ms>] [--mcp-file <path>] | --self-test\n",
  );
  process.exit(2);
}

function isPlainObject(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function formatStderr(stderrTail) {
  const trimmed = stderrTail.trim();
  return trimmed ? `\nstderr:\n${trimmed}` : "";
}

function extractNpxPackages(args) {
  const explicitPackages = [];
  let positionalPackage = null;
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (arg === "--") break;
    if (arg === "-p" || arg === "--package") {
      if (i + 1 >= args.length) {
        throw new Error(`npx flag ${arg} is missing a package specifier`);
      }
      explicitPackages.push(args[i + 1]);
      i += 1;
      continue;
    }
    if (arg.startsWith("--package=")) {
      const spec = arg.slice("--package=".length);
      if (!spec) throw new Error("npx --package= requires a non-empty specifier");
      explicitPackages.push(spec);
      continue;
    }
    if (NPX_VALUE_FLAGS.has(arg)) {
      i += 1;
      continue;
    }
    if (arg.startsWith("-")) continue;
    if (explicitPackages.length === 0 && positionalPackage === null) {
      positionalPackage = arg;
    }
  }
  if (explicitPackages.length > 0) return explicitPackages;
  if (positionalPackage !== null) return [positionalPackage];
  throw new Error("npx invocation does not specify a package");
}

export function validateServerConfig(label, config) {
  if (!isPlainObject(config)) {
    throw new Error(`${label}: server entry must be an object`);
  }
  if (typeof config.command !== "string" || config.command.length === 0) {
    throw new Error(`${label}: command must be a non-empty string`);
  }
  if (!Array.isArray(config.args) || !config.args.every((a) => typeof a === "string")) {
    throw new Error(`${label}: args must be an array of strings`);
  }
  if (config.env !== undefined) {
    if (
      !isPlainObject(config.env) ||
      !Object.values(config.env).every((v) => typeof v === "string")
    ) {
      throw new Error(`${label}: env must map keys to strings`);
    }
  }
  const cmdName = basename(config.command);
  if (cmdName === "npx" || cmdName === "npx.cmd") {
    let packages;
    try {
      packages = extractNpxPackages(config.args);
    } catch (err) {
      throw new Error(`${label}: ${err.message}`);
    }
    for (const pkg of packages) {
      if (!SEMVER_PIN_RE.test(pkg)) {
        throw new Error(`${label}: npx package ${JSON.stringify(pkg)} must be pinned to an exact semver version`);
      }
    }
  }
}

function drainMessages(bufferRef) {
  const messages = [];
  while (bufferRef.buf.length > 0) {
    const head = bufferRef.buf
      .subarray(0, Math.min(bufferRef.buf.length, 512))
      .toString("utf8");
    const framedStart =
      /^(?:\r?\n)*(?:[A-Za-z0-9-]+:[^\r\n]*\r\n)*Content-Length:/i.test(head) ||
      /^(?:\r?\n)*Content-Type:[^\r\n]*\r\n/i.test(head);
    if (framedStart) {
      const sepIdx = bufferRef.buf.indexOf("\r\n\r\n");
      if (sepIdx === -1) break;
      const headerText = bufferRef.buf.subarray(0, sepIdx).toString("utf8");
      const match = /Content-Length:\s*(\d+)/i.exec(headerText);
      if (!match) throw new Error(`malformed Content-Length header: ${headerText}`);
      const contentLength = Number.parseInt(match[1], 10);
      const bodyStart = sepIdx + 4;
      if (bufferRef.buf.length < bodyStart + contentLength) break;
      const payload = bufferRef.buf
        .subarray(bodyStart, bodyStart + contentLength)
        .toString("utf8");
      bufferRef.buf = bufferRef.buf.subarray(bodyStart + contentLength);
      messages.push(JSON.parse(payload));
      continue;
    }
    const nlIdx = bufferRef.buf.indexOf(0x0a);
    if (nlIdx === -1) break;
    const line = bufferRef.buf
      .subarray(0, nlIdx)
      .toString("utf8")
      .replace(/\r$/, "")
      .trim();
    bufferRef.buf = bufferRef.buf.subarray(nlIdx + 1);
    if (!line.startsWith("{")) continue;
    try {
      messages.push(JSON.parse(line));
    } catch {
    }
  }
  return messages;
}

function terminateChild(child) {
  if (child.exitCode !== null || child.signalCode !== null) {
    return Promise.resolve();
  }
  return new Promise((resolveExit) => {
    let killTimer;
    const done = () => {
      clearTimeout(killTimer);
      resolveExit();
    };
    child.once("exit", done);
    try {
      child.kill("SIGTERM");
    } catch {
      done();
      return;
    }
    killTimer = setTimeout(() => {
      if (child.exitCode === null && child.signalCode === null) {
        try {
          child.kill("SIGKILL");
        } catch {
        }
      }
    }, 300);
    killTimer.unref();
  });
}

export async function probeServer(label, config, timeoutMs = DEFAULT_TIMEOUT_MS) {
  validateServerConfig(label, config);
  const cacheDir = mkdtempSync(join(tmpdir(), "mcp-handshake-cache-"));
  const child = spawn(config.command, config.args, {
    stdio: ["pipe", "pipe", "pipe"],
    env: {
      ...process.env,
      ...(config.env ?? {}),
      npm_config_cache: cacheDir,
      NPM_CONFIG_CACHE: cacheDir,
      XDG_CACHE_HOME: cacheDir,
    },
  });
  const bufferRef = { buf: Buffer.alloc(0) };
  let stderrTail = "";
  child.stdin.on("error", () => {});
  child.stderr.on("data", (chunk) => {
    stderrTail = (stderrTail + chunk.toString("utf8")).slice(-4096);
  });
  try {
    return await new Promise((resolveResult, rejectResult) => {
      let settled = false;
      const timer = setTimeout(() => {
        finish(
          new Error(
            `${label}: timed out after ${timeoutMs}ms waiting for MCP initialize response${formatStderr(stderrTail)}`,
          ),
        );
      }, timeoutMs);
      timer.unref();
      function finish(err, value) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        if (err) rejectResult(err);
        else resolveResult(value);
      }
      child.on("error", (err) => {
        finish(new Error(`${label}: failed to spawn ${config.command}: ${err.message}`));
      });
      child.on("close", (code, signal) => {
        if (!settled) {
          const detail = signal ? `signal ${signal}` : `code ${code}`;
          finish(
            new Error(
              `${label}: exited with ${detail} before completing MCP initialize${formatStderr(stderrTail)}`,
            ),
          );
        }
      });
      child.stdout.on("data", (chunk) => {
        if (settled) return;
        bufferRef.buf = Buffer.concat([bufferRef.buf, chunk]);
        let messages;
        try {
          messages = drainMessages(bufferRef);
        } catch (err) {
          finish(new Error(`${label}: ${err.message}`));
          return;
        }
        for (const msg of messages) {
          if (!isPlainObject(msg) || msg.id !== 1) continue;
          if ("error" in msg) {
            finish(
              new Error(`${label}: MCP initialize returned error: ${JSON.stringify(msg.error)}`),
            );
            return;
          }
          const res = msg.result;
          if (
            !isPlainObject(res) ||
            typeof res.protocolVersion !== "string" ||
            res.protocolVersion.length === 0 ||
            !isPlainObject(res.serverInfo) ||
            typeof res.serverInfo.name !== "string" ||
            res.serverInfo.name.length === 0
          ) {
            finish(
              new Error(`${label}: invalid MCP initialize result: ${JSON.stringify(msg)}`),
            );
            return;
          }
          finish(null, {
            label,
            protocolVersion: res.protocolVersion,
            serverInfo: res.serverInfo,
          });
          return;
        }
      });
      child.stdin.write(INITIALIZE_REQUEST);
    });
  } finally {
    if (child.stdin.writable) {
      try {
        child.stdin.end();
      } catch {
      }
    }
    await terminateChild(child);
    rmSync(cacheDir, { recursive: true, force: true });
  }
}

function collectManifestTargets(mcpFile) {
  if (mcpFile !== null) {
    const full = resolve(mcpFile);
    if (!existsSync(full)) {
      throw new Error(`mcp file not found: ${full}`);
    }
    return [{ pluginId: basename(full), path: full }];
  }
  const catalog = loadCatalog();
  const targets = [];
  for (const entry of catalog.entries) {
    const manifestPath = join(ROOT, entry.directory, "mcp.json");
    if (existsSync(manifestPath)) {
      targets.push({ pluginId: entry.id, path: manifestPath });
    }
  }
  if (targets.length === 0) {
    throw new Error("no plugins/*/mcp.json files found in catalog");
  }
  return targets;
}

function parseManifestServers(pluginId, manifestPath) {
  let doc;
  try {
    doc = JSON.parse(readFileSync(manifestPath, "utf8"));
  } catch (err) {
    throw new Error(`${pluginId}: failed to parse ${manifestPath}: ${err.message}`);
  }
  if (!isPlainObject(doc) || !isPlainObject(doc.mcpServers)) {
    throw new Error(`${pluginId}: ${manifestPath} must contain an mcpServers object`);
  }
  const entries = Object.entries(doc.mcpServers);
  if (entries.length === 0) {
    throw new Error(`${pluginId}: ${manifestPath} declares no servers`);
  }
  return entries.map(([serverName, config]) => ({
    label: `${pluginId}/${serverName}`,
    config,
  }));
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function assertRejects(promise, pattern, label) {
  let failed = false;
  try {
    await promise;
  } catch (err) {
    failed = true;
    assert(pattern.test(err.message), `${label}: unexpected error ${err.message}`);
  }
  assert(failed, `${label}: expected rejection matching ${pattern}`);
}

function isProcessAlive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    if (err && err.code === "ESRCH") return false;
    return true;
  }
}

async function runSelfTest() {
  const dir = mkdtempSync(join(tmpdir(), "mcp-handshake-self-test-"));
  const mockPath = join(dir, "mock-server.mjs");
  const hangPidFile = join(dir, "hang.pid");
  writeFileSync(
    mockPath,
    `import { readdirSync, writeFileSync } from "node:fs";
const mode = process.argv[2];
const pidFile = process.argv[3];
if (mode === "crash") {
  process.stderr.write("mock crash on startup\\n");
  process.exit(17);
}
if (mode === "hang") {
  writeFileSync(pidFile, String(process.pid));
  setInterval(() => {}, 10000);
} else {
let buf = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => {
  buf += chunk;
  const idx = buf.indexOf("\\n");
  if (idx === -1) return;
  const req = JSON.parse(buf.slice(0, idx));
  if (mode === "rpc-error") {
    process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: req.id, error: { code: -32601, message: "rejected" } }) + "\\n");
    return;
  }
  const cacheDir = process.env.NPM_CONFIG_CACHE ?? "";
  const entryCount = cacheDir ? readdirSync(cacheDir).length : -1;
  const res = {
    jsonrpc: "2.0",
    id: req.id,
    result: {
      protocolVersion: "2024-11-05",
      serverInfo: {
        name: "mock-mcp",
        version: JSON.stringify({ cacheDir, entryCount }),
      },
    },
  };
  const body = JSON.stringify(res);
  if (mode === "framed") {
    const header = "Content-Length: " + Buffer.byteLength(body, "utf8") + "\\r\\n\\r\\n";
    const mid = Math.floor(header.length / 2);
    process.stdout.write(header.slice(0, mid));
    setTimeout(() => {
      process.stdout.write(header.slice(mid) + body.slice(0, 10));
      setTimeout(() => process.stdout.write(body.slice(10)), 15);
    }, 15);
    return;
  }
  process.stdout.write("banner before json\\n" + body + "\\n");
});
}
`,
  );

  try {
    const ndjsonRes = await probeServer("self/ndjson", {
      command: process.execPath,
      args: [mockPath, "ndjson"],
    });
    assert(ndjsonRes.serverInfo.name === "mock-mcp", "ndjson server name mismatch");
    const cacheMeta = JSON.parse(ndjsonRes.serverInfo.version);
    assert(typeof cacheMeta.cacheDir === "string" && cacheMeta.cacheDir.length > 0, "missing cacheDir");
    assert(cacheMeta.cacheDir !== process.env.NPM_CONFIG_CACHE, "cacheDir reused parent NPM_CONFIG_CACHE");
    assert(cacheMeta.entryCount === 0, `expected empty temp cache dir, found ${cacheMeta.entryCount} entries`);
    assert(!existsSync(cacheMeta.cacheDir), `temp cacheDir ${cacheMeta.cacheDir} was not cleaned up`);

    const framedRes = await probeServer("self/framed", {
      command: process.execPath,
      args: [mockPath, "framed"],
    });
    assert(framedRes.protocolVersion === "2024-11-05", "framed protocolVersion mismatch");

    validateServerConfig("pin/ok", { command: "npx", args: ["-y", "repomix@1.19.0", "--mcp", "--compress"] });
    validateServerConfig("pin/scoped-ok", { command: "/usr/bin/npx", args: ["-p", "@scope/pkg@1.2.3", "bin"] });
    for (const badArgs of [
      ["-y", "repomix", "--mcp"],
      ["-y", "repomix@latest", "--mcp"],
      ["-y", "repomix@^1.19.0", "--mcp"],
      ["-y", "-p", "repomix@next", "repomix"],
    ]) {
      let threw = false;
      try {
        validateServerConfig("pin/bad", { command: "npx", args: badArgs });
      } catch (err) {
        threw = true;
        assert(/exact semver version/.test(err.message), `unexpected pin error: ${err.message}`);
      }
      assert(threw, `expected unpinned args ${JSON.stringify(badArgs)} to throw`);
    }

    await assertRejects(
      probeServer("self/rpc-error", { command: process.execPath, args: [mockPath, "rpc-error"] }),
      /MCP initialize returned error/,
      "rpc-error",
    );

    await assertRejects(
      probeServer("self/crash", { command: process.execPath, args: [mockPath, "crash"] }),
      /exited with code 17[\s\S]*mock crash on startup/,
      "crash",
    );

    await assertRejects(
      probeServer("self/hang", { command: process.execPath, args: [mockPath, "hang", hangPidFile] }, 300),
      /timed out after 300ms/,
      "hang",
    );
    const hungPid = Number.parseInt(readFileSync(hangPidFile, "utf8").trim(), 10);
    assert(Number.isInteger(hungPid) && hungPid > 0, "hang test did not record child pid");
    assert(!isProcessAlive(hungPid), `timed-out child process ${hungPid} remained alive`);

    const badCli = spawnSync(
      process.execPath,
      [fileURLToPath(import.meta.url), "--self-test", "--timeout", "1000"],
      { encoding: "utf8" },
    );
    assert(badCli.status === 2, `expected exit 2 on bad CLI combination, got ${badCli.status}`);

    process.stdout.write("check-mcp-handshake self-test: 7/7 cases passed\n");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

async function main() {
  const argv = process.argv.slice(2);
  if (argv.includes("--self-test")) {
    if (argv.length !== 1) usage();
    await runSelfTest();
    return;
  }

  let timeoutMs = DEFAULT_TIMEOUT_MS;
  let mcpFile = null;
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--timeout") {
      if (i + 1 >= argv.length) usage();
      const raw = argv[i + 1];
      if (!/^[1-9]\d*$/.test(raw)) usage();
      timeoutMs = Number.parseInt(raw, 10);
      i += 1;
    } else if (arg === "--mcp-file") {
      if (i + 1 >= argv.length || !argv[i + 1]) usage();
      mcpFile = argv[i + 1];
      i += 1;
    } else {
      usage();
    }
  }

  const targets = collectManifestTargets(mcpFile);
  const failures = [];
  let checked = 0;
  for (const target of targets) {
    let servers;
    try {
      servers = parseManifestServers(target.pluginId, target.path);
    } catch (err) {
      failures.push(err.message);
      continue;
    }
    for (const server of servers) {
      checked += 1;
      try {
        const res = await probeServer(server.label, server.config, timeoutMs);
        const versionSuffix =
          typeof res.serverInfo.version === "string" && res.serverInfo.version.length > 0
            ? ` ${res.serverInfo.version}`
            : "";
        process.stdout.write(
          `ok ${res.label}: ${res.serverInfo.name}${versionSuffix} (protocol ${res.protocolVersion})\n`,
        );
      } catch (err) {
        failures.push(err.message);
      }
    }
  }

  if (failures.length > 0) {
    for (const failure of failures) {
      process.stderr.write(`fail ${failure}\n`);
    }
    process.stderr.write(`${failures.length}/${checked || 1} MCP handshake probe(s) failed\n`);
    process.exit(1);
  }
}

main().catch((err) => {
  process.stderr.write(`${err.message}\n`);
  process.exit(1);
});
