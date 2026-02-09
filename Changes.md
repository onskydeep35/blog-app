# Health checks (gRPC + HTTP)

This change adds a **generic health-check flow** for the gRPC backend and exposes it through the HTTP API.

## What was added

- **gRPC server:** registers the standard `grpc.health.v1.Health` service during server startup and explicitly marks `blog.BlogService` as `SERVING`, enabling health probing by service name via the gRPC Health protocol.
- **gRPC client (`BlogClient`):** adds a `HealthStub` on the existing shared gRPC channel and introduces a `grpc_health(service)` method that calls `Health.Check`, mapping gRPC health states (`SERVING`, `NOT_SERVING`, transport failures) into a structured `GrpcHealthResponse`.
- **FastAPI API:** exposes `GET /health/grpc/{service_name}` as a generic status-report endpoint that delegates all health evaluation to the gRPC client and avoids duplicating health logic at the API layer.
- **Models:** adds a dedicated `GrpcHealthResponse` Pydantic schema to standardize health responses across HTTP.


### Generic by design

The health check is **generic**:
- It defaults to checking `blog.BlogService`.
- It can be expanded based on project needs (e.g., check overall server health via `service=""`, add more gRPC services, or enrich the response with dependency checks like DB connectivity).

## How to use

### HTTP endpoint
- `GET /health/grpc/{service_name}`

Example:
- `GET http://127.0.0.1:8000/health/grpc/blog.BlogService`

### Response model
`GrpcHealthResponse` includes:
- `grpc_up` (bool)
- `service` (string)
- `status` (`SERVING` | `NOT_SERVING` | `UNAVAILABLE`)
- `details` (optional string)

## Swagger screenshots (debug)

```md
![Swagger - gRPC Health UNAVAILABLE](docs/images/service_unavailable.png)
![Swagger - gRPC Health SERVING](docs/images/service_serving.png)
```
