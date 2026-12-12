# Hono versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| `hono` | 5.0.1 | 2026-12-10 | no EOL published (unconfirmed on 2026-12-12) | `https://github.com/honojs/hono/releases/tag/v5.0.1` |
| `hono` v4 line | 4.13.24 | 2026-12-08 | 2027-04-30, security fixes only | `https://github.com/honojs/hono/issues/5707` |
| `@hono/node-server` | 2.1.11 | 2026-11-20 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/@hono/node-server` |
| `@hono/cli` | 1.0.0 | 2026-12-08 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/@hono/cli` |
| `create-hono` | 0.20.0 | 2026-12-08 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/create-hono` |
| `@hono/standard-validator` | 0.4.1 | 2026-10-26 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/@hono/standard-validator` |
| `@hono/zod-openapi` (OpenAPI 3.1 when an external schema is required; unpicked for TypeScript-only RPC) | 1.6.4 | 2026-12-04 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/@hono/zod-openapi` |
| `hono-openapi` (avoid on Hono v5) | 1.6.0 | unconfirmed on 2026-12-12 | no EOL published | `https://registry.npmjs.org/hono-openapi` |
| `@cloudflare/vitest-plugin` | 1.11.3 | 2026-12-10 | no EOL published (unconfirmed on 2026-12-12) | `https://registry.npmjs.org/@cloudflare/vitest-plugin` |
| `wrangler` | 4.173.1 | unconfirmed on 2026-12-12 | no EOL published | `https://registry.npmjs.org/wrangler` |
| `@cloudflare/vite-plugin` | 2.0.3 | unconfirmed on 2026-12-12 | no EOL published | `https://registry.npmjs.org/@cloudflare/vite-plugin` |
| Bun | 1.4.5 | 2026-11-19 | no EOL published (unconfirmed on 2026-12-12) | `https://endoflife.date/api/v1/products/bun/` |
| Deno | 2.9.9 | 2026-12-08 | no EOL published (unconfirmed on 2026-12-12) | `https://endoflife.date/api/v1/products/deno/` |

Runtime adapters, each on the `hono` v5 line (peer `hono` `>=4.13.9 || ^5.0.0-0`, except `@hono/node-server`):

| Runtime | Package | Version | Released |
|---|---|---|---|
| Node.js | `@hono/node-server` | 2.1.11 | 2026-11-20 |
| Cloudflare Workers | `@hono/cloudflare-workers` | 1.0.1 | 2026-10-08 |
| Bun | `@hono/bun` | 1.0.1 | 2026-10-08 |
| Deno | `@hono/deno` | 1.0.3 | 2026-10-08 |
| AWS Lambda | `@hono/aws-lambda` | 1.0.2 | 2026-11-22 |
| Lambda@Edge | `@hono/lambda-edge` | 1.0.2 | 2026-11-22 |
| Vercel | `@hono/vercel` | 1.0.1 | 2026-10-08 |
| Netlify | `@hono/netlify` | 1.0.2 | 2026-10-08 |
| Service Worker | `@hono/service-worker` | 1.0.1 | 2026-10-08 |
| Ant | `@hono/ant` | 1.0.0 | 2026-12-07 |

Runtime floors and notes:

- Hono v5 requires Node.js 22.12.0 or later. Node.js 22 reaches end of life on 2027-04-30.
- `@hono/cli` 1.0.0 requires Node.js 22.15.0 or later.
- Keep `hono` and third-party middleware on the same registry in `deno.json`.
- Router sizes: `hono/tiny` (PatternRouter) fits budgets under 15 KB; `hono/quick` (LinearRouter) suits one-shot environments.

## Maintenance evidence

| Pick or package | Latest checked | Archive status | Advisories seen |
|---|---|---|---|
| `hono` 5.0.1 | release tag `v5.0.1` | active | Nov 2026 advisories `GHSA-586x-c76g-h528`, `GHSA-656w-x92q-369m`, and `GHSA-mhwf-w6q6-q58w` patched in 4.13.23; OSV reports no vulnerabilities for 5.0.1 |
| `@hono/node-server` 2.1.11 | registry | active | `GHSA-8wcc-wqxr-28qp` and `GHSA-qhm2-7mpr-ghjp` fixed in 2.1.10 and 2.1.11; peer `hono` `^4 \|\| ^5.0.0-0` |
| `@hono/cli` 1.0.0 | registry | active | 0 published |
| `@hono/standard-validator` 0.4.1 | registry | active | 0 for validator packages; advisories affect `@hono/oauth-providers`; peer `hono` `>=4.11.2` |
| `@hono/zod-openapi` 1.6.4 | registry | active | `GHSA-mrhx-c7xc-m3w5` and `GHSA-m95q-7qp3-xv42` do not affect `zod` 4.6.7; peer `hono` `>=4.10.0` |
| `hono-openapi` 1.6.0 | registry | active | peer range `^4.11.2` does not cover Hono v5; avoid |
| `@cloudflare/vitest-plugin` 1.11.3 | registry | active | advisories checked |
| Bun 1.4.5, Deno 2.9.9 | endoflife | maintained | none checked |

Adoption evidence: none recorded on 2026-12-12.

## Sources

- `https://github.com/honojs/hono/releases/tag/v5.0.1`
- `https://github.com/honojs/hono/releases/tag/v5.0.0`
- `https://github.com/honojs/hono/issues/5707`
- `https://github.com/honojs/hono/security/advisories`
- `https://github.com/honojs/node-server/releases`
- `https://github.com/honojs/node-server/security/advisories`
- `https://github.com/honojs/middleware/security/advisories`
- `https://github.com/honojs/cli/security/advisories`
- `https://github.com/cloudflare/workers-sdk/security/advisories`
- `https://github.com/vitest-dev/vitest/security/advisories/GHSA-xp26-3454-mjgp`
- `https://raw.githubusercontent.com/honojs/hono/main/docs/MIGRATION.md`
- `https://raw.githubusercontent.com/honojs/middleware/main/packages/standard-validator/README.md`
- `https://raw.githubusercontent.com/honojs/starter/main/templates/nodejs/package.json`
- `https://raw.githubusercontent.com/honojs/starter/main/templates/nodejs/AGENTS.md`
- `https://endoflife.date/api/v1/products/bun/`
- `https://endoflife.date/api/v1/products/deno/`
- `https://endoflife.date/api/v1/products/nodejs/`
- `https://registry.npmjs.org/hono`
- `https://registry.npmjs.org/@hono/cli`
- `https://registry.npmjs.org/@hono/node-server`
- `https://registry.npmjs.org/@hono/cloudflare-workers`
- `https://registry.npmjs.org/@hono/bun`
- `https://registry.npmjs.org/@hono/deno`
- `https://registry.npmjs.org/@hono/aws-lambda`
- `https://registry.npmjs.org/@hono/lambda-edge`
- `https://registry.npmjs.org/@hono/vercel`
- `https://registry.npmjs.org/@hono/netlify`
- `https://registry.npmjs.org/@hono/service-worker`
- `https://registry.npmjs.org/@hono/ant`
- `https://registry.npmjs.org/@hono/standard-validator`
- `https://registry.npmjs.org/@hono/zod-openapi`
- `https://registry.npmjs.org/hono-openapi`
- `https://registry.npmjs.org/create-hono`
- `https://registry.npmjs.org/@cloudflare/vitest-plugin`
- `https://registry.npmjs.org/@cloudflare/vite-plugin`
- `https://registry.npmjs.org/wrangler`
- `https://hono.dev/docs/agents/cli`
- `https://hono.dev/docs/concepts/routers`
- `https://hono.dev/docs/getting-started/nodejs`
- `https://hono.dev/docs/getting-started/cloudflare-workers`
- `https://hono.dev/docs/getting-started/deno`
- `https://hono.dev/docs/guides/best-practices`
- `https://hono.dev/docs/guides/rpc`
- `https://hono.dev/docs/guides/validation`
- `https://hono.dev/docs/guides/middleware`
- `https://hono.dev/docs/guides/testing`
- `https://hono.dev/docs/helpers/handler`
- `https://hono.dev/docs/helpers/factory`
- `https://hono.dev/docs/helpers/streaming`
- `https://hono.dev/docs/helpers/cookie`
- `https://hono.dev/docs/helpers/route`
- `https://hono.dev/docs/helpers/adapter`
- `https://hono.dev/docs/helpers/testing`
- `https://hono.dev/docs/api/hono`
- `https://hono.dev/docs/api/context`
- `https://hono.dev/docs/api/request`
- `https://hono.dev/docs/api/routing`
- `https://hono.dev/docs/api/exception`
- `https://hono.dev/docs/middleware/builtin/secure-headers`
- `https://hono.dev/docs/middleware/builtin/csrf`
- `https://hono.dev/docs/middleware/builtin/cors`
- `https://hono.dev/docs/middleware/builtin/jwt`
- `https://hono.dev/docs/middleware/builtin/body-limit`
- `https://hono.dev/docs/middleware/builtin/timeout`
- `https://hono.dev/docs/middleware/builtin/mount`
- `https://hono.dev/docs/middleware/builtin/context-storage`
- `https://hono.dev/docs/middleware/builtin/combine`
- `https://hono.dev/docs/getting-started/bun`
