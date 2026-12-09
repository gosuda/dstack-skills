#!/usr/bin/env node
import { execFileSync, spawnSync } from "node:child_process";
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { ROOT, loadCatalog, skillRows } from "./plugin-surfaces.mjs";

const DEST = ".devin/skills";
const DEFAULT_TARGET = join(ROOT, "..", "dstack");

function usage() {
  process.stderr.write(
    "usage: node scripts/sync-outline-skills.mjs [--check] [--require-target] [--target <path>] | --self-test\n",
  );
  process.exit(2);
}

function assert(condition, message) {
  if (!condition) {
    process.stderr.write(`sync-outline-skills self-test: ${message}\n`);
    process.exit(1);
  }
}

function runSelfTest() {
  const scriptPath = fileURLToPath(import.meta.url);
  const runCli = (...args) =>
    spawnSync(process.execPath, [scriptPath, ...args], { encoding: "utf8" });
  const dir = mkdtempSync(join(tmpdir(), "sync-outline-self-test-"));
  try {
    const missingTarget = join(dir, "missing-outline");
    const r1 = runCli("--check", "--target", missingTarget);
    assert(r1.status === 0, `expected status 0 on absent target check, got ${r1.status}`);
    assert(
      r1.stdout.includes("outline mirror target absent, skipped"),
      `unexpected absent check stdout: ${r1.stdout}`,
    );

    const r2 = runCli("--check", "--require-target", "--target", missingTarget);
    assert(r2.status === 2, `expected status 2 with --require-target on check, got ${r2.status}`);
    assert(
      r2.stderr.includes("no outline checkout at"),
      `unexpected require-target stderr: ${r2.stderr}`,
    );

    const r3 = runCli("--require-target", "--target", missingTarget);
    assert(r3.status === 2, `expected status 2 with --require-target in write mode, got ${r3.status}`);
    assert(
      r3.stderr.includes("no outline checkout at"),
      `unexpected require-target write stderr: ${r3.stderr}`,
    );

    const badTarget = join(dir, "bad-target");
    mkdirSync(badTarget);
    const r4 = runCli("--check", "--require-target", "--target", badTarget);
    assert(r4.status === 2, `expected status 2 on invalid target, got ${r4.status}`);
    assert(
      r4.stderr.includes("does not look like the dstack checkout"),
      `unexpected invalid target stderr: ${r4.stderr}`,
    );

    const validTarget = join(dir, "valid-target");
    mkdirSync(validTarget);
    writeFileSync(join(validTarget, "manifest.json"), "{}\n");
    mkdirSync(join(validTarget, ".git"));
    const r5Write = runCli("--target", validTarget);
    assert(
      r5Write.status === 0,
      `expected status 0 syncing valid target, got ${r5Write.status}: ${r5Write.stderr}`,
    );
    assert(
      /^wrote \d+\/\d+ file\(s\) for \d+ skill\(s\), pruned 0\n$/.test(r5Write.stdout),
      `unexpected initial sync stdout: ${r5Write.stdout}`,
    );
    const r5Check = runCli("--check", "--require-target", "--target", validTarget);
    assert(
      r5Check.status === 0,
      `expected status 0 checking synced target, got ${r5Check.status}: ${r5Check.stderr}`,
    );
    assert(
      r5Check.stdout.includes("outline mirror matches"),
      `unexpected clean check stdout: ${r5Check.stdout}`,
    );

    const staleRef = join(
      validTarget,
      DEST,
      "brainstorm",
      "references",
      "__stale_deleted_probe__.md",
    );
    const retiredDir = join(validTarget, DEST, "__retired_slug_probe__");
    const retiredSkill = join(retiredDir, "SKILL.md");
    mkdirSync(dirname(staleRef), { recursive: true });
    writeFileSync(staleRef, "stale reference\n");
    mkdirSync(retiredDir, { recursive: true });
    writeFileSync(retiredSkill, "retired skill\n");
    const r6Check = runCli("--check", "--require-target", "--target", validTarget);
    assert(r6Check.status === 1, `expected status 1 on stale extra files, got ${r6Check.status}`);
    assert(
      r6Check.stderr.includes("2 extra") &&
        r6Check.stderr.includes("__stale_deleted_probe__.md") &&
        r6Check.stderr.includes("__retired_slug_probe__/SKILL.md"),
      `expected stale paths in stderr, got: ${r6Check.stderr}`,
    );
    const r6Prune = runCli("--target", validTarget);
    assert(r6Prune.status === 0, `expected status 0 pruning stale files, got ${r6Prune.status}`);
    assert(
      r6Prune.stdout.includes("pruned 2"),
      `expected pruned 2 in stdout, got: ${r6Prune.stdout}`,
    );
    assert(!existsSync(staleRef), "stale reference was not pruned");
    assert(!existsSync(retiredSkill), "retired slug file was not pruned");
    assert(!existsSync(retiredDir), "empty retired slug directory was not removed");
    const r6After = runCli("--check", "--require-target", "--target", validTarget);
    assert(r6After.status === 0, `expected clean check after prune, got ${r6After.status}`);

    const mirroredSkill = join(validTarget, DEST, "brainstorm", "SKILL.md");
    writeFileSync(mirroredSkill, `${readFileSync(mirroredSkill, "utf8")}\ndrift\n`);
    const r7Check = runCli("--check", "--require-target", "--target", validTarget);
    assert(r7Check.status === 1, `expected status 1 on mutated file, got ${r7Check.status}`);
    assert(
      r7Check.stderr.includes(".devin/skills/brainstorm/SKILL.md"),
      `expected drifted path in stderr, got: ${r7Check.stderr}`,
    );
    const r7Repair = runCli("--target", validTarget);
    assert(r7Repair.status === 0, `expected status 0 repairing drift, got ${r7Repair.status}`);
    const r7After = runCli("--check", "--require-target", "--target", validTarget);
    assert(r7After.status === 0, `expected clean check after repair, got ${r7After.status}`);

    const r8 = runCli("--self-test", "--check");
    assert(r8.status === 2, `expected status 2 on --self-test --check, got ${r8.status}`);

    process.stdout.write("sync-outline-skills self-test: 8/8 cases passed\n");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const argv = process.argv.slice(2);
if (argv.includes("--self-test")) {
  if (argv.length !== 1) usage();
  runSelfTest();
  process.exit(0);
}

let check = false;
let requireTarget = false;
let targetArg = null;
for (let i = 0; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === "--check") {
    check = true;
  } else if (arg === "--require-target") {
    requireTarget = true;
  } else if (arg === "--target") {
    if (i + 1 >= argv.length) usage();
    targetArg = argv[i + 1];
    i += 1;
  } else {
    usage();
  }
}

const target = resolve(targetArg ?? DEFAULT_TARGET);

if (!existsSync(target)) {
  if (check && !requireTarget) {
    process.stdout.write("outline mirror target absent, skipped\n");
    process.exit(0);
  }
  process.stderr.write(`sync-outline-skills: no outline checkout at ${target}\n`);
  process.exit(2);
}

if (!existsSync(join(target, "manifest.json")) || !existsSync(join(target, ".git"))) {
  process.stderr.write(
    `sync-outline-skills: ${target} does not look like the dstack checkout\n`,
  );
  process.exit(2);
}

const catalog = loadCatalog();

const tracked = new Map();
const out = execFileSync("git", ["ls-files", "-sz", "--", "plugins"], {
  cwd: ROOT,
  encoding: "utf8",
  maxBuffer: 64 * 1024 * 1024,
});
for (const rec of out.split("\0")) {
  if (!rec) continue;
  const tab = rec.indexOf("\t");
  if (tab === -1) continue;
  tracked.set(rec.slice(tab + 1), rec.slice(0, 6));
}

const wanted = new Map();
const errors = [];
const owner = new Map();
const counts = new Map();

for (const entry of catalog.entries) {
  for (const slug of skillRows(entry)) {
    const prefix = `${entry.directory}/skills/${slug}/`;

    if (owner.has(slug)) {
      errors.push(
        `duplicate slug ${slug}: ${owner.get(slug)} and ${entry.id} both claim it (the flat mirror needs one directory per slug)`,
      );
      continue;
    }

    const files = [...tracked.keys()].filter((p) => p.startsWith(prefix)).sort();

    if (!tracked.has(`${prefix}SKILL.md`)) {
      errors.push(
        `${entry.id}/${slug}: SKILL.md is not tracked by git, so the mirror would ship the skill without it`,
      );
      continue;
    }

    owner.set(slug, entry.id);
    counts.set(slug, 0);
    for (const path of files) {
      const relative = `${DEST}/${slug}/${path.slice(prefix.length)}`;
      wanted.set(relative, {
        source: join(ROOT, path),
        exec: tracked.get(path) === "100755",
      });
      counts.set(slug, counts.get(slug) + 1);
    }
  }
}

const licenseText = readFileSync(join(ROOT, "LICENSE"), "utf8");
const noticeText = readFileSync(join(ROOT, "licenses/NOTICE"), "utf8");
const skillCount = owner.size;
const sortedSlugs = [...owner.keys()].sort();

wanted.set(`${DEST}/LICENSE`, { render: licenseText });
wanted.set(`${DEST}/NOTICE`, { render: noticeText });
wanted.set(`${DEST}/README.md`, {
  render: [
    "# DStack skills (generated mirror)",
    "",
    `${skillCount} DStack skills, flattened from the plugin tree of`,
    `${catalog.repository} at release ${catalog.releaseVersion}.`,
    "",
    "Devin reads every immediate child directory here as a project skill",
    "(`.devin/skills/<skill-name>/SKILL.md`). Flattening drops the plugin a skill was authored",
    "under, so `index.json` records it.",
    "",
    "Every file here is generated. Edit the skill under `plugins/<plugin>/skills/<slug>/` in the",
    "source repository and run `just sync-outline` there. An edit made in this tree is reverted by",
    "the next sync.",
    "",
    "`LICENSE` and `NOTICE` carry the source tree's license and its third-party attribution.",
    "",
  ].join("\n"),
});
wanted.set(`${DEST}/index.json`, {
  render: `${JSON.stringify(
    {
      schema: "odin-devin-skill-mirror/v1",
      sourceRepository: catalog.repository,
      releaseVersion: catalog.releaseVersion,
      generator: "scripts/sync-outline-skills.mjs",
      skills: sortedSlugs.map((slug) => ({
        slug,
        plugin: owner.get(slug),
        files: counts.get(slug),
      })),
    },
    null,
    2,
  )}\n`,
});

if (errors.length) {
  for (const e of errors) process.stderr.write(`  ${e}\n`);
  process.exit(1);
}

const destRoot = join(target, DEST);
const drifted = [];
const extra = [];
let written = 0;

function isExec(path) {
  try {
    return (statSync(path).mode & 0o111) !== 0;
  } catch {
    return false;
  }
}

for (const [relative, spec] of wanted) {
  const path = join(target, relative);
  let next;
  if ("source" in spec) {
    next = readFileSync(spec.source);
  } else {
    next = Buffer.from(spec.render);
  }

  let current = null;
  try {
    current = readFileSync(path);
  } catch {
    current = null;
  }

  const execCurrent = current !== null ? isExec(path) : null;
  const execWanted = spec.exec === true;

  if (current !== null && Buffer.compare(current, next) === 0 && execCurrent === execWanted) {
    continue;
  }

  if (check) {
    drifted.push(relative);
    continue;
  }

  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, next);
  chmodSync(path, execWanted ? 0o755 : 0o644);
  written += 1;
}

if (existsSync(destRoot)) {
  function walk(dir) {
    const entries = readdirSync(dir, { withFileTypes: true });
    for (const entry of entries) {
      const path = join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(path);
      } else {
        const suffix = path.slice(destRoot.length).split(sep).join("/");
        const relative = `${DEST}${suffix}`;
        if (!wanted.has(relative)) {
          extra.push(relative);
          if (!check) {
            if (!resolve(path).startsWith(resolve(destRoot) + sep)) {
              throw new Error(`refusing to remove path outside mirror: ${path}`);
            }
            rmSync(path);
          }
        }
      }
    }
  }
  walk(destRoot);
}

if (!check && existsSync(destRoot)) {
  function removeEmpty(dir) {
    const entries = readdirSync(dir, { withFileTypes: true });
    for (const entry of entries) {
      const path = join(dir, entry.name);
      if (entry.isDirectory()) removeEmpty(path);
    }
    if (resolve(dir) !== resolve(destRoot) && readdirSync(dir).length === 0) {
      rmSync(dir, { recursive: true });
    }
  }
  removeEmpty(destRoot);
}

if (check && (drifted.length || extra.length)) {
  const combined = [...drifted, ...extra];
  const show = combined.slice(0, 20);
  process.stderr.write(
    `outline mirror drifted (${drifted.length} missing/changed, ${extra.length} extra):\n${show
      .map((r) => `  ${r}`)
      .join("\n")}${combined.length > show.length ? `\n  ... and ${combined.length - show.length} more` : ""}\nrun: just sync-outline\n`,
  );
  process.exit(1);
}

process.stdout.write(
  check
    ? `outline mirror matches (${wanted.size} files, ${skillCount} skills)\n`
    : `wrote ${written}/${wanted.size} file(s) for ${skillCount} skill(s), pruned ${extra.length}\n`,
);
