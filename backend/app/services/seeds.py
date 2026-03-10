from datetime import date

from app.pipeline.scorer import compute_phase1_score
from app.pipeline.tagger import assign_tags


def manual_seed_papers() -> list[dict]:
    seeds = [
        {
            "arxiv_id": "2212.06817",
            "title": "RT-1: Robotics Transformer for Real-World Control at Scale",
            "authors": ["Anthony Brohan", "Noah Brown", "et al."],
            "abstract": (
                "RT-1 introduces a transformer policy trained on large-scale real-world robot data "
                "to perform many language-conditioned manipulation tasks."
            ),
            "venue": "arXiv",
            "published_date": date(2022, 12, 14),
            "url_arxiv": "https://arxiv.org/abs/2212.06817",
            "url_pdf": "https://arxiv.org/pdf/2212.06817.pdf",
            "project_url": "https://robotics-transformer1.github.io/",
            "citations": 0,
            "featured_date": date.today(),
        },
        {
            "arxiv_id": "2307.15818",
            "title": "RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control",
            "authors": ["Anthony Brohan", "Noah Brown", "et al."],
            "abstract": (
                "RT-2 scales vision-language-action models and transfers semantic reasoning from web data "
                "to improve robotic control generalization."
            ),
            "venue": "arXiv",
            "published_date": date(2023, 7, 29),
            "url_arxiv": "https://arxiv.org/abs/2307.15818",
            "url_pdf": "https://arxiv.org/pdf/2307.15818.pdf",
            "project_url": "https://robotics-transformer2.github.io/",
            "citations": 0,
            "featured_date": None,
        },
        {
            "arxiv_id": "2204.01691",
            "title": "Do As I Can, Not As I Say: Grounding Language in Robotic Affordances",
            "authors": ["Michael Ahn", "Anthony Brohan", "et al."],
            "abstract": (
                "SayCan combines large language model planning with affordance value functions to make "
                "language-guided robot execution reliable."
            ),
            "venue": "arXiv",
            "published_date": date(2022, 4, 4),
            "url_arxiv": "https://arxiv.org/abs/2204.01691",
            "url_pdf": "https://arxiv.org/pdf/2204.01691.pdf",
            "project_url": "https://say-can.github.io/",
            "citations": 0,
            "featured_date": None,
        },
    ]
    for seed in seeds:
        seed["tags"] = assign_tags(seed["title"], seed["abstract"])
        seed["score"] = compute_phase1_score(seed["venue"], seed["published_date"])
    return seeds


def manual_explanation_map() -> dict[str, dict]:
    return {
        "2212.06817": {
            "tldr": "RT-1 shows that a single transformer can control a real robot across many tasks from language.",
            "problem": "Prior robot policies were narrow and task-specific, requiring separate models and heavy tuning.",
            "key_idea": "Use tokenized robot observations/actions as a sequence modeling problem, similar to language.",
            "method": "Train a transformer on large real-world teleoperation data with language-conditioned trajectories.",
            "experiments": "Demonstrates stronger multi-task success across household manipulation compared with baselines.",
            "limitations": "Mostly validated on one robot platform and constrained task families.",
            "why_it_matters": "Established the practical foundation for scalable VLA-style robot policy learning.",
        },
        "2307.15818": {
            "tldr": "RT-2 transfers web-scale semantic knowledge into robot control via vision-language-action models.",
            "problem": "Robot datasets alone lack broad semantic coverage needed for general instructions.",
            "key_idea": "Co-train language-vision priors with robot control tokens to bridge understanding and action.",
            "method": "Use a VLM backbone and adapt outputs into robot action tokens for closed-loop execution.",
            "experiments": "Shows better generalization on novel instructions and object/task combinations than RT-1.",
            "limitations": "Still sensitive to long-horizon failures and real-world distribution shift.",
            "why_it_matters": "Moves robotics toward foundation-model-like generality and compositional behavior.",
        },
        "2204.01691": {
            "tldr": "SayCan grounds high-level language plans in robot affordance signals to execute feasible actions.",
            "problem": "LLM plans may be linguistically plausible but physically infeasible for robots.",
            "key_idea": "Rank candidate skills by combining language likelihood and learned value-based affordance scores.",
            "method": "At each step, choose skills with best joint score and execute iteratively until completion.",
            "experiments": "Improves long-horizon instruction following success in real-world tabletop tasks.",
            "limitations": "Requires a predefined skill library and quality affordance estimators.",
            "why_it_matters": "A practical path to combine symbolic planning power with grounded robotic execution.",
        },
    }

