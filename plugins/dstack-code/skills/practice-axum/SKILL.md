---
name: practice-axum
description: 'Use when writing, reviewing, or refactoring Axum services in Rust: routing, extractors, state, error responses, middleware, and serving. Not for general Rust idioms outside a web service or for other web frameworks.'
---
# Axum practice

This skill supplies the Axum 0.8 changes: `/{id}` routes, checked `State`, one typed error, `tower` layers, and an `axum::serve` drain on shutdown.

## Before you write

Rust tooling, versions, and checks follow the project's Rust setup and `practice-rust`. Read the `axum`, `tokio`, `tower`, and `tower-http` pins in `Cargo.toml` and `Cargo.lock` and the `axum` features the project enables. The project pin wins: never raise a pin unasked, and never mix 0.7 route syntax into a 0.8 router or the reverse.

Grounded on 2026-12-12 against Axum 0.8.9, tower 0.5.3, tower-http 0.7.1.

## Picks for new code

| Pick | Replaces | Why |
|---|---|---|
| `tokio` with the `macros` and `rt-multi-thread` features | `async-std` | `axum` targets `tokio` and `hyper` only, so anything else splits the runtime |
| `tower` `ServiceBuilder` with `tower-http` layers | hand-rolled layers | `axum` has no middleware system of its own |
| `State<T>` with `FromRef` substates | `Extension<T>` | a missing `State` fails to compile; a missing `Extension` answers 500 |
| One `thiserror` `AppError` that implements `IntoResponse` | `anyhow` in handlers | each variant names its status and payload. This is the typed boundary `practice-rust` names, so its `anyhow` pick does not reach the handler |
| `sqlx` 0.9.1 | `diesel` 2.4.1, `sea-orm` 2.0.4 | async-first with compile-time checked queries; 216M downloads against 51M and 32M |
| `utoipa` 6.0.0 with `utoipa-axum` 0.3.0 | `okapi` 0.7.0, hand-kept yaml | the bindings read path, query, and body types into OpenAPI 3.1 |
| `validator` 0.21.0 derive | hand-written checks | declared rules run before handler logic |
| `tracing` with `TraceLayer` and `tracing-subscriber` | `println` logging | spans follow each request through the layers |

Picks apply to new code and new projects. In an existing project, follow its choice and say so once; never migrate unless asked.

## What changed

| Stale form | Current form | Since | What the stale form does |
|---|---|---|---|
| `/:id` | `/{id}` | 0.8.0 | panic when the router is built |
| `/*rest` | `/{*rest}` | 0.8.0 | panic when the router is built |
| `axum::extract::Host` | `axum_extra::extract::Host` | 0.8.0 | compile error, item moved out of `axum` |
| `Serve::tcp_nodelay`, `WithGracefulShutdown::tcp_nodelay` | `serve::ListenerExt::tap_io` | 0.8.0 | compile error, methods removed |
| `WebSocket::close()` | send a close `Message` explicitly | 0.8.0 | compile error, method removed |
| `Message::Text(String)`, `Message::Binary(Vec<u8>)` | `Utf8Bytes`, `Bytes` | 0.8.0 | compile error, variants changed type |
| `BoxBody` | `axum::body::Body` | 0.7.0 | compile error, type removed |
| A router still on 0.7 routes | `Router::without_v07_checks` while migrating; remove it once every route uses the new form | 0.8.0 | 0.7 routes panic |
| `Path<(u32, u32)>` on `/{a}` | Match the tuple length to the route | 0.8.0 | the request is rejected instead of the gap ignored |
| `Option<T>` as an extractor | `T` implements `OptionalFromRequest` or `OptionalFromRequestParts` | 0.8.0 | compile error; `Query` lost its optional impl |
| `Option<Path<T>>` to make a parameter optional | Match the path in a separate route | 0.8.0 | malformed input is rejected, not `None` |
| A body with trailing characters after the JSON document | Send the document alone | 0.8.5 | the request is rejected |
| `Redirect` built from unchecked input | Validate the location first | 0.8.5 | answers 500 |
| Upload routes with no limit | Raise the limit where a route needs it | unconfirmed on 2026-12-12 | `Bytes`, `Json`, `String`, and `Form` refuse bodies over 2 MB by default; `RequestBodyLimitLayer` caps every request, `DefaultBodyLimit` caps only extractors that opt in |
| A bare `StatusCode` returned for a failure | Return `AppError` with `?`; `Err` becomes a response, never a crash | unconfirmed on 2026-12-12 | the reason is lost. Log the full error inside `into_response`; send the client a message without internal details |
| A fallible `tower` layer such as a timeout added alone | `HandleErrorLayer` before it, or `tower_http::timeout::TimeoutLayer`, which needs no error handler | tower-http 0.7.1 | compile error, or the error type changes to `BoxError` |
| Routes added after `Router::layer`, or auth on `layer` | Add routes before `layer`; `layer` wraps only earlier routes. Put auth on `route_layer`, which runs only when the path matches | unconfirmed on 2026-12-12 | routes skip auth, or unknown paths answer 401 |
| Reading repeated `layer` calls and `ServiceBuilder` alike | Repeated `layer` calls run bottom to top; `ServiceBuilder` layers run top to bottom | unconfirmed on 2026-12-12 | the wrong order runs |
| `middleware::from_fn` with `State` | `from_fn_with_state`. `from_fn` takes `FromRequestParts` extractors, one `FromRequest`, then `Next` | unconfirmed on 2026-12-12 | compile error |
| A `CorsLayer` with no methods set | Set `allow_origin` and `allow_methods` to the callers served | tower-http 0.7.1 | browsers block the call |
| `axum::serve(listener, app)` without a signal | `axum::serve(listener, app).with_graceful_shutdown(signal)` | unconfirmed on 2026-12-12 | `SIGTERM` drops in-flight requests instead of draining them |
| A custom server loop for a Unix socket | `serve` accepts any `Listener` | 0.8.0 | unneeded code |
| A page-long trait error on a handler | Add `#[debug_handler]` from `axum-macros` while it fails to compile; it is silent in release builds | unconfirmed on 2026-12-12 | the broken extractor bound is not named |

The `macros` feature gives `#[derive(FromRef)]` for state substates. The `Unreleased` section of the `axum` changelog on 2026-12-12 lists changes not in 0.8.9 (`tower-log` leaving the default features, `ListenerExt::limit_connections`, `Serve::with_executor`, a `header_read_timeout` default in `serve`, and a `serve` future type callers must handle). Do not write code that depends on them.

## Check the work

Run the `practice-rust` checks, each under its timeout: `cargo fmt --check`, `cargo clippy --workspace --all-targets --locked -- -D warnings`, `cargo nextest run`, and `cargo test --doc`. Axum adds no command of its own.

## Keep this skill current

These facts age. When the grounding date is more than 90 days old, or a command here fails as written, open the release pages listed in references/versions-and-sources.md, correct the facts, and update the grounding date.
