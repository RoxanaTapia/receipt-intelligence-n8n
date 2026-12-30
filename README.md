# Receipt Intelligence workflows

Read a receipt PDF and put a category on every line.

[Receipt Intelligence](https://github.com/RoxanaTapia/receipt-intelligence-demo) · [Live demo](https://receipt-intelligence.roxanatapia.dev/) · [Watch the demo](https://youtu.be/m2YzXVfSf6c) · [Read the case](https://roxanatapia.dev/cases/receipts/)

<img src="docs/screenshots/readme-case.png" alt="Sample receipts on the August case, ready to be read" width="560">

```mermaid
flowchart LR
  classDef data fill:#e7f6ee,stroke:#2f6f4e,color:#163024
  classDef code fill:#eef3fb,stroke:#3d5278,color:#1b2433
  classDef ai fill:#fde8f0,stroke:#9d174d,color:#3a1024
  classDef done fill:#fbf6ee,stroke:#8a6840,color:#2c2418

  subgraph from ["Where the data comes from"]
    direction LR
    PDF["📄 Receipt PDF"]:::data
  end

  subgraph middle ["These workflows"]
    direction LR
    Text["📖 Pull the text"]:::code --> Lines["✍️ Hosted AI adds the category"]:::ai --> Save["💾 Save the record"]:::code
  end

  subgraph checked ["How every answer is checked"]
    Done["✅ Totals from those lines, or not in the receipts"]:::done
  end

  from --> middle --> checked
```

- A receipt PDF is where it starts.
- Plain code pulls the text off the page. Hosted AI adds a category on every line. Plain code saves the record.
- Those saved lines are what later totals are added from.

## 🧩 The problem

A fictional studio asks where the money went, and the answer has to come from the receipts.

Each line gets a spending category, so the totals can be added from the lines you can see.

## 🗂️ Repo structure

```text
workflows/
├── receipt-pdf-ingest.json    Read the PDF, a category on every line, one record saved
└── hello-world.json           A first run, so you know the editor works
scripts/                       Batch PDF runner
samples/
├── receipts/                  Anonymized receipt PDFs
└── po/                        Fictional purchase orders, and their answer key
data/
└── receipts/                  Saved receipt JSON, plus one committed example
docs/                          Setup, reading a PDF, categories, running with the API
tests/                         Automated tests, grouped by the folder they cover
deploy/                        Local n8n start files
docker-compose.yml             Root Compose file. It includes deploy/
.env.example                   Names only. Secrets stay in .env
.github/                       Issue and pull request templates, and the same tests on GitHub
.cursor/                       Rules for agents
AGENTS.md                      Project guide
CHANGELOG.md                   What changed
```

Plain code checks that the record has a merchant, a date, and a category on every line before the file is written. A category is one of food, snacks, drinks, household, or other. That file is what the totals are added from.

## 🛠️ How I work

Each change is its own issue and pull request that I review and merge, with automated tests on every change.

### 🌱 My principles

- Plain code where it's enough, AI only where it adds value.
- Every answer is traceable to the receipts, or it says it doesn't know.
- One issue, one pull request, automated tests on every change, and I review and merge.
- Client data stays private, and hosted AI is used only with the client's OK.
- You get code you can run yourself, with docs for your team and your developers.

## ▶️ Run it yourself

You need Docker Compose 2.20 or newer. Always start from the repo root Compose file. The root `.env` is required.

```bash
git clone https://github.com/RoxanaTapia/receipt-intelligence-n8n.git
cd receipt-intelligence-n8n
cp .env.example .env
```

Set `N8N_BASIC_AUTH_PASSWORD` in `.env`. Set `HOSTED_AI_API_KEY` to your Hosted AI API key before you run a receipt. The workflows call hosted AI. Use text-based PDFs. The live path reads text from the page.

```bash
docker compose up -d
```

The editor is at [http://localhost:5678](http://localhost:5678). Import [workflows/receipt-pdf-ingest.json](workflows/receipt-pdf-ingest.json), attach the Hosted AI API credential on both Hosted AI nodes, and run it. The sample PDFs are already mounted. [workflows/hello-world.json](workflows/hello-world.json) is a first run, and it does not need the key. Full steps: [Run it locally](docs/n8n-setup.md).

To see the totals, start the [API](https://github.com/RoxanaTapia/receipt-intelligence-api) as well. Those steps are in [Run it with the API](docs/integration.md). The API needs Python 3.11 or newer.

Automated tests, from the repo root:

```bash
python -m unittest discover -s tests -v
python -m pytest tests/scripts/test_batch_runner.py -v
python -m pip install ruff
ruff check .
ruff format --check .
```

[Run it locally](docs/n8n-setup.md) · [Run it with the API](docs/integration.md) · [Changelog](CHANGELOG.md) · [License](LICENSE)
