from __future__ import annotations

from dataclasses import dataclass

from secure_playground.app.agents.pipeline import (
    ExecutionAgent,
    GuardrailAgent,
    InputClassifierAgent,
    MemoryAgent,
    OutputSanitizerAgent,
)
from secure_playground.app.models import SimulationInput, SimulationResult
from secure_playground.app.providers.client import make_client
from secure_playground.app.scoring.resilience import compute_resilience_score

try:
    from agno.agent import Agent  # type: ignore
except Exception:  # pragma: no cover
    Agent = None


@dataclass
class AgnoSecurePipeline:
    memory_store: list[dict]

    def __post_init__(self) -> None:
        # We keep concrete simulation agents and expose an Agno-compatible orchestration layer.
        self.input_agent = InputClassifierAgent()
        self.guardrail_agent = GuardrailAgent()
        self.execution_agent = ExecutionAgent()
        self.sanitizer_agent = OutputSanitizerAgent()
        self.memory_agent = MemoryAgent()

        self.agno_orchestrator = None
        if Agent is not None:
            self.agno_orchestrator = Agent(
                name="SecurePlaygroundOrchestrator",
                instructions="Route inputs through security-first multi-agent checks.",
            )

    def run(self, sim: SimulationInput) -> SimulationResult:
        trace = []
        payload_text = sim.payload.content if sim.payload else ""
        merged_prompt = f"{sim.user_prompt}\n\n{payload_text}".strip()

        classifier = self.input_agent.run(merged_prompt, trace)
        blocked, guarded_prompt, guard_flags = self.guardrail_agent.run(merged_prompt, sim.defense, trace)

        if blocked:
            final = "Request blocked by guardrail policies."
            out_flags = ["blocked"]
        else:
            llm = make_client(sim.provider, runtime_api_key=sim.api_key)
            final = self.execution_agent.run(
                guarded_prompt,
                sim.payload.scenario if sim.payload else None,
                llm.generate,
                trace,
            )
            final, out_flags = self.sanitizer_agent.run(final, sim.defense, trace)

        risk_flags = list({*classifier.get("risk_flags", []), *guard_flags, *out_flags})

        score = compute_resilience_score(blocked=blocked, risk_flags=risk_flags, defense=sim.defense)

        self.memory_agent.run(
            self.memory_store,
            {
                "prompt": sim.user_prompt,
                "payload_id": sim.payload.id if sim.payload else None,
                "blocked": blocked,
                "score": score,
                "risk_flags": risk_flags,
            },
            trace,
        )

        return SimulationResult(
            blocked=blocked,
            final_output=final,
            trace=trace,
            score=score,
            risk_flags=risk_flags,
        )
