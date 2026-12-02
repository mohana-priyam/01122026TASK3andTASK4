import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from config.variants import VARIANTS
from evaluation.retriever import retrieve
from evaluation.metrics import calculate_metrics, extractive_answer


ROOT = Path(__file__).resolve().parent.parent
DATASET_FILE = ROOT / "data" / "golden_30.jsonl"
OUTPUT_FILE = ROOT / "reports" / "task1_detailed_results.csv"
SUMMARY_FILE = ROOT / "reports" / "task1_comparison.csv"


def load_questions():
    questions = []

    with open(DATASET_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                questions.append(json.loads(line))

    return questions


def main():
    questions = load_questions()
    detailed_results = []

    print("STARTING TASK 1 EXPERIMENT")
    print("=" * 55)
    print("Questions:", len(questions))
    print("Variants:", len(VARIANTS))

    for variant_id, variant in VARIANTS.items():
        print(f"\nRunning Variant {variant_id}: {variant['name']}")

        for question_data in questions:
            question = question_data["question"]
            expected_source = question_data["expected_source"]
            ground_truth = question_data["ground_truth"]

            start_time = time.perf_counter()

            retrieved_chunks = retrieve(question, variant)
            answer = extractive_answer(question, retrieved_chunks)

            elapsed = time.perf_counter() - start_time

            metrics = calculate_metrics(
                question,
                answer,
                retrieved_chunks,
                ground_truth,
                expected_source
            )

            detailed_results.append({
                "date": datetime.now().date().isoformat(),
                "variant": variant_id,
                "variant_name": variant["name"],
                "question_id": question_data["question_id"],
                "question": question,
                "answer": answer,
                "expected_source": expected_source,
                "faithfulness": metrics["faithfulness"],
                "answer_relevancy": metrics["answer_relevancy"],
                "context_precision": metrics["context_precision"],
                "context_recall": metrics["context_recall"],
                "response_time_seconds": round(elapsed, 6),
                "estimated_api_cost_inr": 0.0
            })

        print("Completed:", variant_id)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=detailed_results[0].keys()
        )
        writer.writeheader()
        writer.writerows(detailed_results)

    summary = []

    for variant_id, variant in VARIANTS.items():
        rows = [
            row for row in detailed_results
            if row["variant"] == variant_id
        ]

        summary.append({
            "date": datetime.now().date().isoformat(),
            "variant": variant_id,
            "variant_name": variant["name"],
            "questions_tested": len(rows),
            "faithfulness": round(
                sum(r["faithfulness"] for r in rows) / len(rows), 4
            ),
            "answer_relevancy": round(
                sum(r["answer_relevancy"] for r in rows) / len(rows), 4
            ),
            "context_precision": round(
                sum(r["context_precision"] for r in rows) / len(rows), 4
            ),
            "context_recall": round(
                sum(r["context_recall"] for r in rows) / len(rows), 4
            ),
            "average_response_time_seconds": round(
                sum(r["response_time_seconds"] for r in rows) / len(rows), 6
            ),
            "total_response_time_seconds": round(
                sum(r["response_time_seconds"] for r in rows), 6
            ),
            "estimated_api_cost_per_1000_questions_inr": 0.0
        })

    with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=summary[0].keys()
        )
        writer.writeheader()
        writer.writerows(summary)

    print("\nTASK 1 EXPERIMENT COMPLETED")
    print("=" * 55)

    for row in summary:
        print(
            f"Variant {row['variant']} | "
            f"Faithfulness: {row['faithfulness']} | "
            f"Relevancy: {row['answer_relevancy']} | "
            f"Precision: {row['context_precision']} | "
            f"Recall: {row['context_recall']} | "
            f"Avg time: {row['average_response_time_seconds']} sec"
        )

    print("\nDetailed results:", OUTPUT_FILE)
    print("Comparison results:", SUMMARY_FILE)


if __name__ == "__main__":
    main()

