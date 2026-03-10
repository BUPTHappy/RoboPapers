TAG_KEYWORDS: dict[str, list[str]] = {
    "robot-manipulation": ["manipulation", "grasp", "dexterous", "pick", "place"],
    "navigation": ["navigation", "path planning", "slam", "localization", "obstacle"],
    "vla": ["vision-language-action", "vla", "language-conditioned", "foundation policy"],
    "diffusion-policy": ["diffusion policy", "denoising", "ddpm", "flow matching"],
    "sim-to-real": ["sim-to-real", "domain randomization", "transfer"],
    "robot-learning": ["imitation learning", "reinforcement learning", "policy", "demonstration"],
    "legged-robotics": ["legged", "quadruped", "bipedal", "locomotion", "walking"],
    "multimodal-robotics": ["multimodal", "vision-language", "perception", "embodied"],
}


def assign_tags(title: str, abstract: str) -> list[str]:
    text = f"{title} {abstract}".lower()
    tags = [tag for tag, kws in TAG_KEYWORDS.items() if any(kw in text for kw in kws)]
    return tags or ["robot-learning"]

