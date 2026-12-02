import csv
import sys
from datetime import datetime
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError

from config.variants import VARIANTS


ROOT = Path(__file__).resolve().parent.parent

TASK1_FILE = ROOT / "reports" / "task1_comparison.csv"
TASK2_FILE = ROOT / "reports" / "task2_summary.txt"
OUTPUT_FILE = ROOT / "documentation" / "experiments.md"


def read_csv(path):
    with open(path, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def package_version(package):
    try:
        return version(package)
    except PackageNotFoundError:
        return "Not installed"


def main():
    task1_results = read_csv(TASK1_FILE)
    task2_summary = TASK2_FILE.read_text(encoding="utf-8")

    today = datetime.now().strftime("%Y-%m-%d")

    lines = []

    lines.append("# RAG Experiment Log")
    lines.append("")
    lines.append(f"**Log generation date:** {today}")
    lines.append("")
    lines.append(
        "Note: This log records the experiments executed in this "
        "project. The date is the current execution/log generation date."
    )
    lines.append("")
    lines.append("## 1. Experiment Results")
    lines.append("")
    lines.append(
        "| Experiment | Configuration change | Faithfulness | "
        "Relevancy | Precision | Recall | Avg time (s) | Decision |"
    )
    lines.append(
        "|---|---|---:|---:|---:|---:|---:|---|"
    )

    decisions = {
        "A": "Best precision and recall; recommend for accuracy-focused baseline.",
        "B": "Fastest variant; consider when response speed is important.",
        "C": "No measured improvement over B; reranker complexity not justified."
    }

    for row in task1_results:
        variant_id = row["variant"]
        config = VARIANTS[variant_id]

        change = (
            f"Chunk {config['chunk_size']}, overlap "
            f"{config['chunk_overlap']}, {config['retrieval_type']} search, "
            f"reranker={config['reranker']}"
        )

        lines.append(
            f"| Variant {variant_id} | {change} | "
            f"{row['faithfulness']} | {row['answer_relevancy']} | "
            f"{row['context_precision']} | {row['context_recall']} | "
            f"{row['average_response_time_seconds']} | "
            f"{decisions[variant_id]} |"
        )

    lines.append("")
    lines.append("## 2. Failure Analysis and Fix")
    lines.append("")
    lines.append(
        "| Experiment | What changed | Before | After | Improvement | Decision |"
    )
    lines.append("|---|---|---:|---:|---:|---|")

    summary_values = {}
    for line in task2_summary.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            summary_values[key.strip()] = value.strip()

    lines.append(
        "| Failure-fix re-run | Keyword-based sentence selection | "
        f"{summary_values.get('Before average', 'N/A')} | "
        f"{summary_values.get('After average', 'N/A')} | "
        f"{summary_values.get('Improvement', 'N/A')} | "
        "Improved average score; validate answers manually |"
    )

    lines.append("")
    lines.append("## 3. One-line Learning from Each Experiment")
    lines.append("")
    lines.append(
        "- Variant A: Smaller chunks with vector search gave the best "
        "measured context precision and recall."
    )
    lines.append(
        "- Variant B: Hybrid search with larger chunks gave the fastest "
        "average response time in this run."
    )
    lines.append(
        "- Variant C: Adding the lightweight reranker did not improve "
        "the measured scores compared with Variant B."
    )
    lines.append(
        "- Failure-fix re-run: Better sentence selection improved the "
        "average score when the correct source was already retrieved."
    )

    lines.append("")
    lines.append("## 4. Reproducibility and Software Versions")
    lines.append("")
    lines.append(f"- Python: {sys.version.split()[0]}")
    lines.append(f"- scikit-learn: {package_version('scikit-learn')}")
    lines.append(f"- NumPy: {package_version('numpy')}")
    lines.append(f"- SciPy: {package_version('scipy')}")
    lines.append(f"- pandas: {package_version('pandas')}")
    lines.append(f"- Matplotlib: {package_version('matplotlib')}")
    lines.append("")
    lines.append("### Retrieval and model details")
    lines.append("")
    lines.append("- Retrieval method: TF-IDF vector similarity.")
    lines.append("- Hybrid method: 60% vector score + 40% keyword score.")
    lines.append("- Reranker: Lightweight keyword-score blending.")
    lines.append("- Pretrained embedding model: None.")
    lines.append("- LLM generation model/API: None.")
    lines.append("- Answer selection: Extractive sentence selection.")
    lines.append("- Evaluation: Custom lexical proxy metrics, not official RAGAS.")
    lines.append("")
    lines.append("## 5. Cost Estimate")
    lines.append("")
    lines.append(
        "Estimated paid API cost: ₹0 per 1,000 questions for all "
        "three variants because this experiment does not call a paid "
        "LLM or embedding API. Local electricity and hardware costs "
        "are not included."
    )
    lines.append("")
    lines.append("## 6. Limitations")
    lines.append("")
    lines.append(
        "- Lexical overlap does not guarantee semantic correctness."
    )
    lines.append(
        "- A faithfulness score of 1.0 is not proof that every answer "
        "is factually correct."
    )
    lines.append(
        "- The lightweight reranker is not a trained cross-encoder."
    )
    lines.append(
        "- Response time depends on the local machine and execution conditions."
    )
    lines.append(
        "- Manual review is required before production use."
    )
    lines.append("")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text("\n".join(lines), encoding="utf-8")

    print("EXPERIMENT LOG CREATED SUCCESSFULLY!")
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

