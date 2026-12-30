# Deploy

Always start n8n from the repo root `docker-compose.yml`. Running `deploy/docker-compose.yml` directly uses the project name `deploy` and an empty `deploy_n8n_data` volume.

From the repo root:

```bash
cp .env.example .env
docker compose up -d
```

The root Compose file includes [docker-compose.yml](docker-compose.yml) and reads the root `.env` from `cp .env.example .env`. The image, ports, env names, and mounts are unchanged. Receipt JSON still lands in `data/receipts/`. Sample PDFs still mount from `samples/receipts/`.
