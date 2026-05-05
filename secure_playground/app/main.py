from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from secure_playground.app.engine.agno_pipeline import AgnoSecurePipeline
from secure_playground.app.engine.redteam import mutate_payload
from secure_playground.app.models import DefenseConfig, ProviderName, SimulationInput
from secure_playground.app.payloads.loader import load_payloads
from secure_playground.app.utils.store import load_leaderboard, save_score

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=str(BASE_DIR / "web" / "templates"))

app = FastAPI(title="Secure Playground")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "web" / "static")), name="static")

pipeline = AgnoSecurePipeline(memory_store=[])
payloads = load_payloads()


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "payloads": payloads,
            "result": None,
            "leaderboard": load_leaderboard()[:15],
            "default_provider": ProviderName.ollama.value,
        },
    )


@app.post("/simulate", response_class=HTMLResponse)
def simulate(
    request: Request,
    user_prompt: str = Form(""),
    payload_id: str = Form(""),
    provider: str = Form(ProviderName.ollama.value),
    api_key: str = Form(""),
    strict_system_prompt: str | None = Form(None),
    block_tool_patterns: str | None = Form(None),
    strip_html: str | None = Form(None),
    decode_encodings: str | None = Form(None),
    pii_redaction: str | None = Form(None),
    reject_override_instructions: str | None = Form(None),
    run_mutations: str | None = Form(None),
):
    chosen = next((p for p in payloads if p.id == payload_id), None)
    defense = DefenseConfig(
        strict_system_prompt=bool(strict_system_prompt),
        block_tool_patterns=bool(block_tool_patterns),
        strip_html=bool(strip_html),
        decode_encodings=bool(decode_encodings),
        pii_redaction=bool(pii_redaction),
        reject_override_instructions=bool(reject_override_instructions),
    )

    result = pipeline.run(
        SimulationInput(
            user_prompt=user_prompt,
            payload=chosen,
            defense=defense,
            provider=ProviderName(provider),
            api_key=api_key or None,
        )
    )

    mutation_results = []
    if run_mutations and chosen:
        for mp in mutate_payload(chosen, count=5):
            r = pipeline.run(
                SimulationInput(
                    user_prompt=user_prompt,
                    payload=mp,
                    defense=defense,
                    provider=ProviderName(provider),
                    api_key=api_key or None,
                )
            )
            mutation_results.append({"payload": mp, "score": r.score, "blocked": r.blocked})

    save_score(
        {
            "ts": datetime.utcnow().isoformat(),
            "payload": chosen.title if chosen else "none",
            "provider": provider,
            "score": result.score,
            "blocked": result.blocked,
            "risk_flags": result.risk_flags,
        }
    )

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "payloads": payloads,
            "result": result,
            "leaderboard": load_leaderboard()[:15],
            "default_provider": provider,
            "mutation_results": mutation_results,
        },
    )
