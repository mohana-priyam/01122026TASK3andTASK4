# RAG Experiment Log

**Log generation date:** 2026-12-02

Note: This log records the experiments executed in this project. The date is the current execution/log generation date.

## 1. Experiment Results

| Experiment | Configuration change | Faithfulness | Relevancy | Precision | Recall | Avg time (s) | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| Variant A | Chunk 256, overlap 40, vector search, reranker=False | 1.0 | 0.7365 | 0.22 | 0.9633 | 0.005659 | Best precision and recall; recommend for accuracy-focused baseline. |
| Variant B | Chunk 512, overlap 80, hybrid search, reranker=False | 1.0 | 0.7365 | 0.2133 | 0.955 | 0.004545 | Fastest variant; consider when response speed is important. |
| Variant C | Chunk 512, overlap 80, hybrid search, reranker=True | 1.0 | 0.7365 | 0.2133 | 0.955 | 0.004825 | No measured improvement over B; reranker complexity not justified. |

## 2. Failure Analysis and Fix

| Experiment | What changed | Before | After | Improvement | Decision |
|---|---|---:|---:|---:|---|
| Failure-fix re-run | Keyword-based sentence selection | 0.5769 | 0.6681 | +0.0911 | Improved average score; validate answers manually |

## 3. One-line Learning from Each Experiment

- Variant A: Smaller chunks with vector search gave the best measured context precision and recall.
- Variant B: Hybrid search with larger chunks gave the fastest average response time in this run.
- Variant C: Adding the lightweight reranker did not improve the measured scores compared with Variant B.
- Failure-fix re-run: Better sentence selection improved the average score when the correct source was already retrieved.

## 4. Reproducibility and Software Versions

- Python: 3.15.0
- scikit-learn: 1.9.1
- NumPy: 2.5.4
- SciPy: 1.18.1
- pandas: 3.0.6
- Matplotlib: 3.11.2

### Retrieval and model details

- Retrieval method: TF-IDF vector similarity.
- Hybrid method: 60% vector score + 40% keyword score.
- Reranker: Lightweight keyword-score blending.
- Pretrained embedding model: None.
- LLM generation model/API: None.
- Answer selection: Extractive sentence selection.
- Evaluation: Custom lexical proxy metrics, not official RAGAS.

## 5. Cost Estimate

Estimated paid API cost: ₹0 per 1,000 questions for all three variants because this experiment does not call a paid LLM or embedding API. Local electricity and hardware costs are not included.

## 6. Limitations

- Lexical overlap does not guarantee semantic correctness.
- A faithfulness score of 1.0 is not proof that every answer is factually correct.
- The lightweight reranker is not a trained cross-encoder.
- Response time depends on the local machine and execution conditions.
- Manual review is required before production use.
