from __future__ import annotations

from .models import Paper

TAXONOMY = {
    "navigation": ["navigation", "mapping", "slam", "path planning", "locomotion"],
    "manipulation": ["manipulation", "grasp", "pick-and-place", "dexterous", "affordance"],
    "vision-language-action": ["vision-language-action", "vla", "multimodal", "instruction following"],
    "sim2real": ["sim2real", "domain randomization", "sim-to-real", "transfer"],
    "world-model-and-planning": ["world model", "planning", "reasoning", "model-based"],
    "foundation-policy-learning": ["imitation learning", "rl", "reinforcement learning", "policy"],
}


def classify_subfield(paper: Paper) -> str:
    text = f"{paper.title} {paper.abstract}".lower()
    best_field = "general-embodied-ai"
    best_hits = 0
    for field, keywords in TAXONOMY.items():
        hits = sum(1 for kw in keywords if kw in text)
        if hits > best_hits:
            best_field = field
            best_hits = hits
    return best_field

