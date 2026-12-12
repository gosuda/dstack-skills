# Axum testing
Grounded on 2026-12-12.

Axum adds no test runner of its own. Test routers in process with tower, drive end to end cases with `axum-test`, and isolate database tests with `sqlx::test`. Rust test discipline stays in `practice-rust`.

| What | How | Confirm |
|---|---|---|
| One request without binding a port | Build the router with an `app()` factory and drive it with `tower::ServiceExt::oneshot`; build a fresh router per test because `oneshot` consumes it | `cargo test` runs the test with no listener |
| Several requests against one router | Convert with `into_service`, then loop `ServiceExt::ready(&mut app).await?.call(request).await?` | Each response carries the expected status in order |
| Routes needing `ConnectInfo` | Add the `MockConnectInfo` layer in tests instead of a real listener | The `ConnectInfo` handler returns `200` in process |
| Full server behavior including connection handling | Bind `TcpListener` on `127.0.0.1:0`, serve with `tokio::spawn`, and talk to the assigned port | The OS-assigned port accepts real TCP requests |
| End to end tests with cookies and JSON bodies | Add `axum-test` as a dev-dependency, create `TestServer::new(app)`, and assert on `TestResponse` | `cargo test` exercises the whole stack without a manual client |
| One database per test | Mark the test `#[sqlx::test]` and take `PgPool` (or another pool) as the argument; migrations in `migrations/` apply automatically (needs sqlx's `migrate` feature, and `DATABASE_URL` for Postgres and MySQL) | Each test sees a fresh database, so parallel tests do not share rows |
| Connection exhaustion under parallel database tests | Take `PoolOptions` plus connect options in `#[sqlx::test]` and set `max_connections(1)`, or lower the runner with `cargo test -- --test-threads N` | `PoolTimedOut` failures disappear |

Keep an `app()` factory with no listener inside it so every test builds the same router the binary serves. The example needs sqlx's `macros`, `migrate`, `postgres`, and `runtime-tokio` features and a `DATABASE_URL`.

```rust
use axum::{Router, routing::get, body::Body, http::{Request, StatusCode}};
use sqlx::PgPool;
use tower::ServiceExt;

fn app(pool: PgPool) -> Router {
    Router::new()
        .route("/", get(|| async { "Hello, World!" }))
        .with_state(pool)
}

#[sqlx::test]
async fn hello_world(pool: PgPool) {
    let response = app(pool)
        .oneshot(Request::get("/").body(Body::empty()).unwrap())
        .await
        .unwrap();
    assert_eq!(response.status(), StatusCode::OK);
}
```

Test smells specific to this stack: asserting on rejection wording instead of the status, sharing one `PgPool` across tests that write (use `#[sqlx::test]` pools), and testing through a real port when `oneshot` would do.

## Sources

- `app()` factory, `oneshot`, `ready` plus `call`, `MockConnectInfo`, and real-listener tests: <https://raw.githubusercontent.com/tokio-rs/axum/main/examples/testing/src/main.rs>
- `TestServer`, `TestRequest`, and `TestResponse`; requests go directly to the handler or to a random IP and port: <https://docs.rs/axum-test/latest/axum_test/>
- `#[sqlx::test]` per-test databases, `DATABASE_URL`, `PoolOptions` connection limits, and fixtures: <https://docs.rs/sqlx/latest/sqlx/attr.test.html>
