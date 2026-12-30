# Deploy

Local n8n starts from this folder.

From the repo root:

```bash
cp .env.example .env
docker compose up -d
```

The root Compose file includes [docker-compose.yml](docker-compose.yml). The image, ports, env names, and mounts are unchanged. Receipt JSON still lands in `data/receipts/`. Sample PDFs still mount from `samples/receipts/`.
