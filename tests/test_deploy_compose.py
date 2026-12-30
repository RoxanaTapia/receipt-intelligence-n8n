"""Local n8n start files live in deploy, and the root Compose file still starts them."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOT_COMPOSE = ROOT / "docker-compose.yml"
DEPLOY_COMPOSE = ROOT / "deploy" / "docker-compose.yml"


class DeployComposeTest(unittest.TestCase):
    def test_root_compose_includes_the_deploy_file(self) -> None:
        text = ROOT_COMPOSE.read_text(encoding="utf-8")
        self.assertIn("deploy/docker-compose.yml", text)
        self.assertIn("env_file: .env", text)

    def test_deploy_compose_keeps_the_same_start_contract(self) -> None:
        text = DEPLOY_COMPOSE.read_text(encoding="utf-8")
        self.assertIn("docker.n8n.io/n8nio/n8n:latest", text)
        self.assertIn("HOSTED_AI_API_KEY", text)
        self.assertIn("N8N_BASIC_AUTH_PASSWORD", text)
        self.assertIn("../data/receipts:/home/node/.n8n-files/receipts", text)
        self.assertIn("../samples/receipts:/home/node/.n8n-files/samples:ro", text)
        self.assertIn("${N8N_PORT:-5678}:5678", text)


if __name__ == "__main__":
    unittest.main()
