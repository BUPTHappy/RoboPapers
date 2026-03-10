from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from robopapers.pipeline import run_daily


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RoboPapers daily discovery pipeline.")
    parser.add_argument("--date", dest="run_date", default=None, help="Optional date: YYYY-MM-DD")
    args = parser.parse_args()

    parsed_date = date.fromisoformat(args.run_date) if args.run_date else None
    result = run_daily(root_dir=Path(__file__).resolve().parents[1], run_date=parsed_date)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

