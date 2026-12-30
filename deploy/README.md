# Deploy

Always start n8n from the repo root `docker-compose.yml`. Running `deploy/docker-compose.yml` directly uses the project name `deploy`, an empty `deploy_n8n_data` volume, and skips the root `.env`.

From the repo root:

```bash
cp .env.example .env
docker compose up -d
```

The root Compose file includes [docker-compose.yml](docker-compose.yml). The root `.env` from `cp .env.example .env` is required. Shell exports or `--env-file` alone are not enough. The image, ports, env names, and mounts are unchanged. Receipt JSON still lands in `data/receipts/`. Sample PDFs still mount from `samples/receipts/`.
