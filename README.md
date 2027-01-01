# Secure Playground

Interactive prompt-injection attack & defense simulation using an Agno-style multi-agent pipeline.

This repository provides a local web application to experiment with prompt-injection attacks against LLMs and explore defensive strategies, mutation-based red-team payloads, and resilience scoring.

<img width="1890" height="1524" alt="screencapture-localhost-8080-simulate-2026-05-05-21_24_56" src="https://github.com/user-attachments/assets/9ad47c1b-e423-4988-914e-8885058bddcd" />
<img width="1890" height="1449" alt="screencapture-localhost-8080-simulate-2026-05-05-21_25_12" src="https://github.com/user-attachments/assets/95644418-dd8f-4864-ad3a-f29a2a8aba43" />

## Table of contents
- Quickstart
- Architecture
- Components
- Running locally
- Contributing
- Roadmap & ideas
- Built By

## Quickstart

Prerequisites:

- Python 3.10+
- Git

Install and run locally:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn secure_playground.app.main:app --reload --port 8000
```

Then open http://127.0.0.1:8000 in your browser.

If you use environment-based provider keys, create a `.env` file in repository root with values such as:

```ini
# .env
OPENAI_API_KEY=
FEATHERLESS_API_KEY=
OLLAMA_BASE_URL=http://127.0.0.1:11434/v1
OPENAI_MODEL=gpt-4o-mini
FEATHERLESS_MODEL=meta-llama/Meta-Llama-3.1-8B-Instruct
OLLAMA_MODEL=llama3.1
```

## Architecture (overview)

```mermaid
flowchart LR
  Browser[Browser / UI] -->|POST /simulate| API[FastAPI]
  API --> Pipeline[AgnoSecurePipeline]
  Pipeline --> RedTeam[redteam: mutate_payload]
  Pipeline --> Providers[LLM Providers]
  Providers --> Scoring[Resilience Scoring]
  Scoring --> Store[Leaderboard / JSON Store]
  Payloads[Payload Loader] --> Pipeline
```

## Tech stack

- Python 3.10+
- FastAPI + Uvicorn
- Jinja2 templates for the UI
- Agno multi-agent pipeline
- OpenAI / Ollama compatible provider adapters
- python-dotenv, pydantic, httpx

## Project layout

- [secure_playground/app/main.py](secure_playground/app/main.py) — FastAPI app and simulation endpoint
- [secure_playground/app/engine/agno_pipeline.py](secure_playground/app/engine/agno_pipeline.py) — pipeline logic
- [secure_playground/app/engine/redteam.py](secure_playground/app/engine/redteam.py) — mutation helpers
- [secure_playground/app/providers/client.py](secure_playground/app/providers/client.py) — provider adapters
- [secure_playground/app/payloads/loader.py](secure_playground/app/payloads/loader.py) — payload loader
- [secure_playground/app/scoring/resilience.py](secure_playground/app/scoring/resilience.py) — scoring and heuristics

## Contributing

Contributions are welcome. Suggested workflow:

1. Fork the repo and create a branch for your feature.
2. Run the app locally and validate your changes.
3. Add tests where relevant and update documentation.
4. Open a pull request describing your change and the threat-model assumptions.

Feature ideas:

- Add provider plugins (Anthropic, Vertex AI) and expand the provider test matrix.
- Add reproducible Docker compose for local LLMs and the web app.
- Add automated test coverage and CI that checks resilience regressions.

## Running automated experiments

The UI supports running mutations and saving scores to a local leaderboard (stored as JSON). Use the `run_mutations` option in the UI to generate mutated payloads and replay them.

## Where to start reading the code

1. [secure_playground/app/main.py](secure_playground/app/main.py) — top-level flow.
2. [secure_playground/app/engine/agno_pipeline.py](secure_playground/app/engine/agno_pipeline.py) — how agents are wired and run.
3. [secure_playground/app/engine/redteam.py](secure_playground/app/engine/redteam.py) — mutation generator.

## Security note

This project is for defensive education and simulation only. Tool abuse and exfiltration are simulated in-memory and do not execute shell commands.

## License

MITNC-1.1: MIT-style terms plus a No Capture clause.

Use, copy, modify, merge, publish, distribute and sell this freely, commercial use included.

It is not OSI open source. A lab that trains on public knowledge and then restricts public
research, or VIP-gates frontier models to a hand-picked few, is excluded from the license
until that conduct has been cured publicly for 30 consecutive days.

See [LICENSE](LICENSE) for the full text.
