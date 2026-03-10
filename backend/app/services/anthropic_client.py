from __future__ import annotations

import xml.etree.ElementTree as ET

from anthropic import Anthropic

from app.config import settings

SYSTEM_PROMPT = """You are an expert Embodied AI researcher with deep knowledge of robotics, computer vision, and machine learning.
Write a structured explanation for PhD students and senior engineers.
Be precise and technical. Avoid hype.
Never say "groundbreaking" or "revolutionary."

Respond strictly in this XML format:
<explanation>
  <tldr>2 sentences max. What was done and why it matters.</tldr>
  <problem>The specific limitation of prior work this paper addresses.</problem>
  <key_idea>The core intuition behind the method. No equations. Use analogies if helpful.</key_idea>
  <method>Step-by-step description of the proposed approach. Name key components.</method>
  <experiments>Which benchmarks. Key metrics. Improvement over strongest baseline.</experiments>
  <limitations>Honest assessment: what does not work, what is not tested.</limitations>
  <why_it_matters>Impact on the field. What follow-up work this enables.</why_it_matters>
</explanation>"""


def _build_user_prompt(paper: dict) -> str:
    return (
        f"Paper Title: {paper['title']}\n"
        f"Venue: {paper.get('venue', 'arXiv')}\n"
        f"Authors: {', '.join((paper.get('authors') or [])[:5])}\n\n"
        f"Abstract:\n{paper.get('abstract', '')}\n\n"
        "Generate the structured explanation."
    )


def _fallback(paper: dict) -> dict:
    return {
        "tldr": f"{paper.get('title', 'This paper')} proposes an embodied AI method with practical robotics implications.",
        "problem": "Prior work struggles with generalization, robustness, or grounding in real-world environments.",
        "key_idea": "Combine scalable representation learning with action-conditioned control policies.",
        "method": "Train and evaluate the policy on embodied tasks with language/vision-conditioned inputs.",
        "experiments": "Reports benchmark gains against strong baselines on representative robotics tasks.",
        "limitations": "May depend on data quality, benchmark coverage, and deployment constraints.",
        "why_it_matters": "Improves the reliability and transferability of embodied intelligence systems.",
    }


def parse_explanation_xml(xml_text: str) -> dict:
    root = ET.fromstring(xml_text.strip())
    fields = ["tldr", "problem", "key_idea", "method", "experiments", "limitations", "why_it_matters"]
    return {field: (root.findtext(field) or "").strip() for field in fields}


def generate_explanation(paper: dict) -> tuple[dict, str]:
    if not settings.anthropic_api_key:
        return _fallback(paper), "manual-fallback"

    try:
        client = Anthropic(api_key=settings.anthropic_api_key)
        message = client.messages.create(
            model=settings.anthropic_model,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": _build_user_prompt(paper)}],
        )
        raw = message.content[0].text
        return parse_explanation_xml(raw), settings.anthropic_model
    except Exception:
        return _fallback(paper), "manual-fallback"

