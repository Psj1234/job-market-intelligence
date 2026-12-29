import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.api.matching import rank_jobs  # noqa: E402

DEFAULT_EVAL_PATH = PROJECT_ROOT / "tests" / "eval_resume_jobs.json"


def evaluate_dataset(dataset_path: Path = DEFAULT_EVAL_PATH, k: int = 10) -> dict:
    data = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    user_skills = set(data["resume_skills"])
    resume_text = data["resume_text"]
    jobs = data["jobs"]
    labels = {int(j["job_id"]): int(j["relevant"]) for j in jobs}

    ranked = rank_jobs(user_skills, resume_text, jobs, limit=k)
    hits = sum(labels.get(int(item["job_id"]), 0) for item in ranked)
    precision_at_k = hits / k if k > 0 else 0.0

    return {
        "total_jobs": len(jobs),
        "k": k,
        "hits_at_k": hits,
        "precision_at_k": round(precision_at_k, 4),
        "top_job_ids": [int(item["job_id"]) for item in ranked],
    }


def main() -> None:
    result = evaluate_dataset()
    print(f"Dataset size: {result['total_jobs']} hand-labelled jobs")
    print(f"Hits@{result['k']}: {result['hits_at_k']} / {result['k']}")
    print(f"Precision@{result['k']}: {result['precision_at_k']:.2f}")
    print(f"Top {result['k']} job IDs: {result['top_job_ids']}")


if __name__ == "__main__":
    main()
