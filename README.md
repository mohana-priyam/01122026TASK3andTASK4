
# RAG Experiment and Client Evaluation

## Project Overview

This project evaluates three Retrieval-Augmented Generation (RAG) retrieval configurations using a sample HR document dataset.

The objective is to compare retrieval quality, answer-quality indicators, execution time, and failure-handling improvements.

## Dataset

- 10 sample HR policy documents
- 30 golden evaluation questions
- 3 retrieval configurations
- 8 questions selected for failure analysis

## Experiment Configurations

| Variant | Configuration |
|---|---|
| A | Small Chunk + Vector Only |
| B | Large Chunk + Hybrid Search |
| C | Large Chunk + Hybrid Search + Lightweight Reranker |

## Key Results

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Faithfulness | 1.0000 | 1.0000 | 1.0000 |
| Answer Relevancy | 0.7365 | 0.7365 | 0.7365 |
| Context Precision | 0.2200 | 0.2133 | 0.2133 |
| Context Recall | 0.9633 | 0.9550 | 0.9550 |

Variant A achieved the highest measured retrieval precision and recall. Variant B had the lowest average execution time.

## Failure Analysis

Eight low-scoring questions were investigated.

- Correct expected source retrieved: 8 out of 8.
- Identified issue: answer selection.
- Average custom score before fix: 0.5769.
- Average custom score after fix: 0.6681.
- Improvement: 0.0911.

## Recommended Configuration

Variant A — Small Chunk + Vector Only.

It achieved the best measured retrieval precision and recall among the tested configurations.

## Evaluation Limitations

The evaluation metrics are custom lexical-overlap proxies, not official RAGAS metrics.

- Faithfulness measures answer-word overlap with retrieved context; it does not prove semantic correctness.
- Answer relevancy measures vocabulary overlap with the expected answer.
- Context precision and recall are based on expected-source and expected-answer vocabulary checks.
- The reranker is a lightweight keyword-based scoring adjustment, not a trained cross-encoder.
- Retrieval uses TF-IDF rather than pretrained embedding models.
- No paid LLM or embedding API was used.

These results are experimental and require human validation before production use.

## Cost Estimate

Estimated paid API cost: INR 0 per 1,000 questions for all three variants because no paid API is used.

This excludes electricity, hardware, hosting, maintenance, and operational costs.

## How to Run

Run these commands from the project root:

```powershell
python -m data.create_dataset
python -m evaluation.task1_experiments
python -m evaluation.task2_failure_fix
python -m documentation.create_experiment_log
python -m documentation.create_client_report
python -m documentation.create_presentation
```

Generated outputs are saved in the `reports/` and `documentation/` folders.

## Project Structure

```text
RAG_Experiment_Client_Report/
│
├── config/
│   └── variants.py
│
├── data/
│   ├── create_dataset.py
│   ├── documents.json
│   └── golden_30.jsonl
│
├── evaluation/
│   ├── metrics.py
│   ├── retriever.py
│   ├── task1_experiments.py
│   └── task2_failure_fix.py
│
├── reports/
│   ├── task1_comparison.csv
│   ├── task1_detailed_results.csv
│   ├── task2_failure_analysis.csv
│   ├── task2_summary.txt
│   └── variant_comparison.png
│
├── documentation/
│   ├── experiments.md
│   ├── RAG_Client_Report.docx
│   ├── RAG_Client_Presentation.html
│   └── create scripts
│
└── README.md
```

## Technology

- Python 3.15.0
- scikit-learn
- TF-IDF
- NumPy
- SciPy
- Matplotlib
- python-docx

Exact library versions used are recorded in `documentation/experiments.md`.

## Final Recommendation

The project demonstrates a reproducible comparison of three retrieval approaches and a basic failure-analysis workflow. Variant A is recommended as the experimental baseline. Further semantic evaluation, broader testing, and human review are required before production deployment.