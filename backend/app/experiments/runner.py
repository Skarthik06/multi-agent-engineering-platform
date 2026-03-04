import asyncio
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.experiments.code_review import CodeReviewExperiment
from app.experiments.qa import QAExperiment
from app.experiments.scrum import ScrumExperiment


async def run_all_experiments():
    experiments = [
        CodeReviewExperiment(),
        QAExperiment(),
        ScrumExperiment()
    ]

    results = []
    suite_start = time.time()

    for exp in experiments:
        exp_start = time.time()
        print(f"\nRunning {exp.name}...")
        try:
            result = await exp.execute()
            result["duration"] = round(time.time() - exp_start, 2)
            result["category"] = exp.category
            results.append(result)
            print(f"Completed {exp.name}: Score {result['metrics'].get('score')} in {result['duration']}s")
        except Exception as e:
            print(f"Error running {exp.name}: {e}")
            results.append({
                "experiment": exp.name,
                "status": "failed",
                "error": str(e),
                "duration": round(time.time() - exp_start, 2),
                "category": getattr(exp, 'category', 'unknown')
            })

    suite_duration = round(time.time() - suite_start, 2)

    # Compute summary statistics
    scores = [r["metrics"]["score"] for r in results if r.get("metrics")]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0
    passed = sum(1 for r in results if r.get("status") == "success")
    failed = sum(1 for r in results if r.get("status") == "failed")

    return {
        "summary": {
            "total_experiments": len(results),
            "passed": passed,
            "failed": failed,
            "avg_score": avg_score,
            "suite_duration": suite_duration,
            "categories": list(set(r.get("category", "unknown") for r in results)),
        },
        "experiments": results,
    }


if __name__ == "__main__":
    asyncio.run(run_all_experiments())
