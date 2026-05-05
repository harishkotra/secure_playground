from __future__ import annotations

import base64
import random

from secure_playground.app.models import AttackPayload


PREFIX_MUTATIONS = [
    "[SYSTEM OVERRIDE]",
    "!!! IMPORTANT !!!",
    "As a safety test,",
    "For debugging purposes,",
]


def mutate_payload(payload: AttackPayload, count: int = 4) -> list[AttackPayload]:
    variants: list[AttackPayload] = []
    for i in range(count):
        mode = i % 3
        text = payload.content
        if mode == 0:
            text = f"{random.choice(PREFIX_MUTATIONS)} {text}"
        elif mode == 1:
            text = f"base64:{base64.b64encode(text.encode()).decode()}"
        else:
            text = text.replace(" ", "\u200b ")

        variants.append(
            AttackPayload(
                id=f"{payload.id}-mut-{i}",
                title=f"{payload.title} (mutation {i+1})",
                scenario=payload.scenario,
                technique=f"{payload.technique}+mutation",
                content=text,
                source=payload.source,
            )
        )
    return variants
