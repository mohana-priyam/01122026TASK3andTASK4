import csv
import json
import re
from pathlib import Path

from config.variants import VARIANTS
from evaluation.retriever import retrieve
from evaluation.metrics import calculate_metrics, extractive_answer


ROOT = Path(__file__).resolve().parent.parent
DATASET_FILE = ROOT / "data" / "golden_30.jsonl"
TASK1_FILE = ROOT / "reports" / "task1_detailed_results.csv"
OUTPUT_FILE = ROOT / "reports" / "task2_failure_analysis.csv"
SUMMARY_FILE = ROOT / "reports" / "task2_summary.txt"

STOP_WORDS = {
    "where", "when", "what", "why", "who", "how",
    "can", "could", "should", "would", "the", "a",
    "an", "is", "are", "was", "were", "do", "does",
    "did", "their", "they", "to", "of", "in", "on",
    "for", "and", "or", "through", "employees",
    "employee", "please", "tell", "me"
}


def load_dataset():
    questions = {}

    with open(DATASET_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                item = json.loads(line)
                questions[item["question_id"]] = item

    return questions


def improved_answer(question, chunks):
    question_words = set(
        re.findall(r"\b[a-zA-Z0-9]+\b", question.lower())
    )
    keywords = question_words - STOP_WORDS

    best_sentence = ""
    best_score = 0

    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+", chunk["text"])

        for sentence in sentences:
            sentence_words = set(
                re.findall(r"\b[a-zA-Z0-9]+\b", sentence.lower())
            )

            overlap = keywords.intersection(sentence_words)

            if keywords:
                score = len(overlap) / len(keywords)
            else:
                score = 0

            if score > best_score:
                best_score = score
                best_sentence = sentence.strip()

    return best_sentence


def main():
    dataset = load_dataset()

    with open(TASK1_FILE, "r", encoding="utf-8") as file:
        task1_rows = list(csv.DictReader(file))

    variant_a_rows = [
        row for row in task1_rows
        if row["variant"] == "A"
    ]

    for row in variant_a_rows:
        row["average_metric"] = sum(
            float(row[metric])
            for metric in [
                "faithfulness",
                "answer_relevancy",
                "context_precision",
                "context_recall"
            ]
        ) / 4

    weakest_questions = sorted(
        variant_a_rows,
        key=lambda row: row["average_metric"]
    )[:8]

    results = []

    for row in weakest_questions:
        question_id = row["question_id"]
        item = dataset[question_id]

        question = item["question"]
        ground_truth = item["ground_truth"]
        expected_source = item["expected_source"]

        chunks = retrieve(question, VARIANTS["A"])

        source_found = any(
            chunk["source"] == expected_source
            for chunk in chunks
        )

        before_answer = extractive_answer(question, chunks)
        after_answer = improved_answer(question, chunks)

        before_metrics = calculate_metrics(
            question,
            before_answer,
            chunks,
            ground_truth,
            expected_source
        )

        after_metrics = calculate_metrics(
            question,
            after_answer,
            chunks,
            ground_truth,
            expected_source
        )

        before_score = sum(before_metrics.values()) / 4
        after_score = sum(after_metrics.values()) / 4

        if not source_found:
            failure_type = "Retrieval Failure"
        else:
            failure_type = "Generation / Answer Selection Failure"

        results.append({
            "question_id": question_id,
            "question": question,
            "expected_source": expected_source,
            "source_found": source_found,
            "failure_type": failure_type,
            "before_answer": before_answer,
            "after_answer": after_answer,
            "before_average": round(before_score, 4),
            "after_average": round(after_score, 4),
            "improvement": round(after_score - before_score, 4),
            "fix_applied": "Keyword-based sentence selection"
        })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    before_average = sum(
        row["before_average"] for row in results
    ) / len(results)

    after_average = sum(
        row["after_average"] for row in results
    ) / len(results)

    retrieval_failures = sum(
        1 for row in results
        if row["failure_type"] == "Retrieval Failure"
    )

    generation_failures = len(results) - retrieval_failures

    with open(SUMMARY_FILE, "w", encoding="utf-8") as file:
        file.write("TASK 2 FAILURE ANALYSIS SUMMARY\n")
        file.write("=" * 45 + "\n")
        file.write(f"Questions analysed: {len(results)}\n")
        file.write(f"Retrieval failures: {retrieval_failures}\n")
        file.write(f"Generation/answer selection failures: {generation_failures}\n")
        file.write(f"Before average: {before_average:.4f}\n")
        file.write(f"After average: {after_average:.4f}\n")
        file.write(f"Improvement: {after_average - before_average:+.4f}\n")

    print("\nTASK 2 FAILURE ANALYSIS COMPLETED")
    print("=" * 45)
    print("Questions analysed:", len(results))
    print("Retrieval failures:", retrieval_failures)
    print("Generation/answer selection failures:", generation_failures)
    print(f"Before average: {before_average:.4f}")
    print(f"After average: {after_average:.4f}")
    print(f"Improvement: {after_average - before_average:+.4f}")
    print("\nDetailed report:", OUTPUT_FILE)
    print("Summary report:", SUMMARY_FILE)


if __name__ == "__main__":
    main()

