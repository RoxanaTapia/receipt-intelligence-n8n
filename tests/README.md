# Tests

Each folder covers the matching source folder.

| Folder | What it checks |
| --- | --- |
| [scripts/](scripts/) | Batch PDF runner |
| [samples/](samples/) | Purchase-order samples and the answer key |
| [workflows/](workflows/) | Workflow JSON parses and holds no embedded credential |
| [docs/](docs/) | Public docs stay linked and free of provider names |
| [deploy/](deploy/) | Local n8n start files |

From the repo root:

```bash
python -m unittest discover -s tests -v
python -m pytest tests/scripts/test_batch_runner.py -v
python -m pip install ruff
ruff check .
ruff format --check .
```
