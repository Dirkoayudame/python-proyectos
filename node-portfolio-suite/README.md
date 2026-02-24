# Node Portfolio Suite

Colección profesional de proyectos Node.js orientados a backend, tiempo real y arquitectura moderna.

## Proyectos

1. `01_express_crud_api` - CRUD REST con Express y validaciones.
2. `02_realtime_chat_socketio` - chat en tiempo real con Socket.IO.
3. `03_auth_jwt_api` - registro/login con JWT y roles.
4. `04_ecommerce_api_sqlite` - API e-commerce con SQLite.
5. `05_file_upload_service` - carga de archivos con Multer.
6. `06_realtime_notifications` - notificaciones en vivo con SSE.
7. `07_job_queue_bullmq` - jobs en cola con BullMQ + Redis.
8. `08_graphql_api` - API GraphQL con Apollo Server.

## Modo profesional (Docker + Nginx)

### Levantar todo

```bash
cd node-portfolio-suite
./scripts/run-all.sh
```

### URLs vía Nginx

- `http://localhost:8080/01/health`
- `http://localhost:8080/04/products`
- `http://localhost:8080/08/`

### Operación

```bash
./scripts/logs.sh
./scripts/stop-all.sh
```

## Modo individual (sin Docker)

```bash
cd node-portfolio-suite/01_express_crud_api
npm install
npm run dev
```

## Landing pro

```bash
cd node-portfolio-suite
open portfolio_node_pro.html
```

## Operación con Makefile

```bash
cd node-portfolio-suite
make up
make status
make logs
make down
```

## Smoke tests

Con la suite arriba (`make up`), valida rutas clave:

```bash
make test
```

También puedes probar otra URL base:

```bash
./scripts/smoke-test.sh http://localhost:8080
```

## Modo local (sin Docker)

```bash
cd node-portfolio-suite
make local-up
make local-status
```

Puertos esperados:
- `3001` CRUD API
- `3002` Socket.IO chat
- `3003` Auth JWT
- `3004` Ecommerce API
- `3005` Upload service
- `3006` SSE notifications
- `3007` BullMQ worker
- `3008` GraphQL

Logs:

```bash
make local-logs
```

Detener:

```bash
make local-down
```
