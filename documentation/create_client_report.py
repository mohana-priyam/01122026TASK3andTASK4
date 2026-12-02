
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
DOCUMENTATION = ROOT / "documentation"

RESULTS_FILE = REPORTS / "task1_comparison.csv"
TASK2_FILE = REPORTS / "task2_summary.txt"

CHART_FILE = REPORTS / "variant_comparison.png"
OUTPUT_FILE = DOCUMENTATION / "RAG_Client_Report.docx"


def load_results():
    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def create_chart(results):
    variants = [row["variant"] for row in results]

    precision = [
        float(row["context_precision"]) * 100 for row in results
    ]
    recall = [
        float(row["context_recall"]) * 100 for row in results
    ]
    relevancy = [
        float(row["answer_relevancy"]) * 100 for row in results
    ]

    positions = list(range(len(variants)))
    width = 0.24

    plt.figure(figsize=(8, 3.5))

    plt.bar(
        [p - width for p in positions],
        precision,
        width,
        label="Context Precision"
    )
    plt.bar(
        positions,
        recall,
        width,
        label="Context Recall"
    )
    plt.bar(
        [p + width for p in positions],
        relevancy,
        width,
        label="Answer Relevancy"
    )

    plt.xticks(positions, [f"Variant {v}" for v in variants])
    plt.ylabel("Score (%)")
    plt.title("RAG Configuration Comparison")
    plt.ylim(0, 110)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(CHART_FILE, dpi=180)
    plt.close()


def add_bullet(document, text):
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.add_run(text)


def add_heading(document, text, level=1):
    heading = document.add_heading(text, level=level)
    heading.paragraph_format.space_before = Pt(5)
    heading.paragraph_format.space_after = Pt(3)
    return heading


def main():
    results = load_results()
    task2_text = TASK2_FILE.read_text(encoding="utf-8")

    values = {}
    for line in task2_text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip()

    create_chart(results)

    best_precision = max(
        results,
        key=lambda row: float(row["context_precision"])
    )

    fastest = min(
        results,
        key=lambda row: float(row["average_response_time_seconds"])
    )

    document = Document()

    section = document.sections[0]
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    styles = document.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(9)
    styles["Normal"].paragraph_format.space_after = Pt(3)

    for style_name in ["Heading 1", "Heading 2"]:
        styles[style_name].font.name = "Arial"
        styles[style_name].font.color.rgb = RGBColor(31, 78, 121)

    # PAGE 1
    title = document.add_heading("RAG SYSTEM EVALUATION", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = document.add_paragraph(
        "Client Report | Experiment Results and Recommendation"
    )
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    date_paragraph = document.add_paragraph(
        "Evaluation date: 02 December 2026 | "
        "30 test questions | 3 configurations"
    )
    date_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading(document, "1. Executive Summary")

    document.add_paragraph(
        "We evaluated three configurations of an employee-policy question "
        "answering system using 30 test questions. The goal was to identify "
        "a configuration that retrieves relevant policy information "
        "accurately while keeping response time low."
    )

    document.add_paragraph(
        "Variant A delivered the strongest measured context precision and "
        "recall. Variant B was the fastest. Variant C did not produce a "
        "measurable improvement over Variant B."
    )

    add_heading(document, "2. Configuration Comparison")

    table = document.add_table(rows=1, cols=5)
    table.style = "Light Shading Accent 1"

    headers = [
        "Variant", "Faithfulness", "Relevancy", "Precision", "Recall"
    ]

    for cell, header in zip(table.rows[0].cells, headers):
        cell.text = header

    for row in results:
        cells = table.add_row().cells
        cells[0].text = row["variant"]
        cells[1].text = f"{float(row['faithfulness']):.4f}"
        cells[2].text = f"{float(row['answer_relevancy']):.4f}"
        cells[3].text = f"{float(row['context_precision']):.4f}"
        cells[4].text = f"{float(row['context_recall']):.4f}"

    document.add_paragraph(
        "Metric guide: Context precision measures the share of retrieved "
        "chunks that matched the expected source. Context recall measures "
        "how much of the expected answer's vocabulary appeared in the "
        "retrieved context. Answer relevancy measures vocabulary overlap "
        "between the extractive answer and the expected answer."
    )

    document.add_paragraph(
        "For example, Variant A's context precision of 0.22 means that "
        "an average of 22% of its five retrieved chunks matched the "
        "expected source under our custom measurement."
    )

    chart_paragraph = document.add_paragraph()
    chart_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    chart_paragraph.add_run().add_picture(
        str(CHART_FILE),
        width=Inches(6.5)
    )

    add_heading(document, "3. Recommended Configuration")

    document.add_paragraph(
        f"Recommended baseline: Variant {best_precision['variant']} "
        "for accuracy-focused use. It achieved the highest measured "
        "context precision and recall in this test. Variant "
        f"{fastest['variant']} is the alternative when minimizing "
        "response time is the priority."
    )

    # PAGE 2
    document.add_page_break()

    add_heading(document, "4. Failure Analysis and Improvement")

    document.add_paragraph(
        "We investigated the eight lowest-scoring questions. The correct "
        "source document was retrieved for all eight, indicating that "
        "the main issue was answer selection rather than document retrieval."
    )

    document.add_paragraph(
        f"The keyword-based sentence-selection fix improved the average "
        f"custom score from {values.get('Before average', 'N/A')} to "
        f"{values.get('After average', 'N/A')}, an improvement of "
        f"{values.get('Improvement', 'N/A')}."
    )

    add_heading(document, "5. Can We Trust It?")

    document.add_paragraph(
        "The results are encouraging, but the system should currently "
        "be treated as an information-assistance tool, not an independent "
        "decision-maker. The faithfulness score of 1.0 is a lexical "
        "overlap measurement. It does not prove that every answer is "
        "factually correct or fully supported in meaning."
    )

    document.add_paragraph(
        "Our evaluation uses custom lexical proxy metrics, not official "
        "RAGAS evaluation or human-reviewed semantic scoring. Before "
        "production use, answers should be checked against source documents "
        "and reviewed by employees or policy owners."
    )

    add_heading(document, "6. What If the Answer Is Wrong?")

    add_bullet(document,
        "Show the source document and relevant passage alongside each answer."
    )
    add_bullet(document,
        "Allow users to report incorrect, incomplete or outdated answers."
    )
    add_bullet(document,
        "Route uncertain or sensitive questions to HR or a human reviewer."
    )
    add_bullet(document,
        "Record incorrect answers and add them to the evaluation test set."
    )
    add_bullet(document,
        "Update policy documents and rerun evaluation after changes."
    )

    add_heading(document, "7. Known Limitations")

    add_bullet(document,
        "Lexical matching may miss correct answers expressed using different words."
    )
    add_bullet(document,
        "The reranker is a lightweight keyword method, not a trained model."
    )
    add_bullet(document,
        "Response times are local test measurements and may vary by hardware."
    )
    add_bullet(document,
        "The experiment does not use a paid LLM or embedding API."
    )

    add_heading(document, "8. Business Cost and Next Steps")

    document.add_paragraph(
        "Estimated paid API cost is INR 0 per 1,000 questions for the "
        "current implementation because it uses local TF-IDF retrieval "
        "and extractive sentence selection. Electricity, hardware and "
        "operational costs are not included."
    )

    add_bullet(document,
        "Validate answers with HR subject-matter experts."
    )
    add_bullet(document,
        "Test more questions, including ambiguous and unanswerable questions."
    )
    add_bullet(document,
        "Add source citations and a safe fallback when evidence is insufficient."
    )
    add_bullet(document,
        "Repeat evaluation whenever documents or retrieval settings change."
    )

    closing = document.add_paragraph()
    closing.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = closing.add_run(
        "Conclusion: The experiment identifies a promising baseline, "
        "with human validation required before production deployment."
    )
    run.bold = True

    DOCUMENTATION.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT_FILE)

    print("CLIENT REPORT CREATED SUCCESSFULLY!")
    print("Word report:", OUTPUT_FILE)
    print("Comparison chart:", CHART_FILE)


if __name__ == "__main__":
    main()