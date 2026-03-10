from sqlalchemy.orm import Session

from app.models.paper import Explanation, Paper
from app.services.seeds import manual_explanation_map, manual_seed_papers


def seed_if_empty(db: Session) -> None:
    if db.query(Paper).count() > 0:
        return

    explanations = manual_explanation_map()
    for data in manual_seed_papers():
        paper = Paper(**data)
        db.add(paper)
        db.flush()

        exp = explanations.get(paper.arxiv_id, {})
        db.add(
            Explanation(
                paper_id=paper.id,
                tldr=exp.get("tldr"),
                problem=exp.get("problem"),
                key_idea=exp.get("key_idea"),
                method=exp.get("method"),
                experiments=exp.get("experiments"),
                limitations=exp.get("limitations"),
                why_it_matters=exp.get("why_it_matters"),
                model_used="manual-phase1",
                reviewed=True,
            )
        )
    db.commit()

