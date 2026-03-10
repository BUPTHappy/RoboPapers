from __future__ import annotations

import base64

import httpx


def render_readme_template(paper: dict, explanation: dict) -> str:
    tags = ", ".join(paper.get("tags", []))
    return (
        "# RoboPapers\n\n"
        "## Today's Featured Paper\n\n"
        f"**{paper.get('title', 'N/A')}**\n\n"
        f"- arXiv: {paper.get('url_arxiv', 'N/A')}\n"
        f"- Tags: {tags or 'N/A'}\n"
        f"- Score: {paper.get('score', 0):.3f}\n\n"
        "### TL;DR\n\n"
        f"{explanation.get('tldr', '')}\n\n"
        "### Why It Matters\n\n"
        f"{explanation.get('why_it_matters', '')}\n"
    )


async def update_readme(paper: dict, explanation: dict, token: str, repo: str) -> None:
    api = f"https://api.github.com/repos/{repo}/contents/README.md"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    async with httpx.AsyncClient() as client:
        current = await client.get(api, headers=headers, timeout=15)
        current.raise_for_status()
        sha = current.json()["sha"]

        new_content = render_readme_template(paper, explanation)
        encoded = base64.b64encode(new_content.encode()).decode()
        update = await client.put(
            api,
            headers=headers,
            json={
                "message": "chore: daily paper update",
                "content": encoded,
                "sha": sha,
            },
            timeout=15,
        )
        update.raise_for_status()

