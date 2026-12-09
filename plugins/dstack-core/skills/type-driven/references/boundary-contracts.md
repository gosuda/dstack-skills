# Boundary error envelopes and guard moves

Use this reference in `boundary` mode when defining an HTTP error surface, relocating an enforcement point, narrowing an adapter, or auditing violation tests.

## HTTP error envelope

When the surface is an HTTP API that returns errors, use one error shape everywhere: a machine-readable code, a human-readable message, and optional details. Never mix throwing, null returns, and error envelopes on one surface.

| Status | Meaning |
|---|---|
| `400` | Invalid client data |
| `401` | Unauthenticated |
| `403` | Unauthorized |
| `404` | Missing resource |
| `409` | Conflict or version mismatch |
| `422` | Semantically invalid input |
| `500` | Server failure with no internal detail |

## If the enforcement point moves, re-cover every entry

Relocating a guard or narrowing an adapter re-opens the boundary, so treat the move as the risky part:

- Entry re-enumeration: list every entry that reached the protected region through the old point, including callbacks, retries, forks, resume and replay paths, and test entries; record coverage or a justified exemption for each and exercise newly covered entries directly.
- Adapter argument narrowing: inventory every source field and state whether it is carried, explicitly refused, or genuinely irrelevant; a handwritten list is not automatic coverage for future fields.
- Earlier-moved validation: preserve applicability conditions, observable check order, and the established error contract, and leave a check at the later boundary when the required early state is unavailable there.
- Registry keys and path representations: use one explicit identity contract across registration, lookup, move, deletion, and busy checks, preserving public representations unless their change is authorized.
- Windows paths: distinguish operational namespace paths from comparison representations and settle drive, UNC, symlink, case, and filesystem-identity semantics before normalizing; never use naive prefix containment or universal lowercasing.
- Provider or model migrations: keep stable identifiers, display labels, credential scope, and actual request fields separate, tracing rejected fields through the current schema and request builder and proving the intended request difference offline before proposing any live call.
- Authority limit: none of this authorizes credential changes, retries, uploads, or paid services.

## Selective violation tests

Prove runtime guards and test-checked invariants with boundary, security, protocol, or integration violation tests that cover distinct plausible faults at the real owner or cross-module seam and fail explicitly on bad input or bad state. Reject mechanical one-test-per-clause suites and never invent test-only production seams to exercise a guard.
