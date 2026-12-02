
from pathlib import Path
import csv
import html

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
OUTPUT = ROOT / "documentation" / "RAG_Client_Presentation.html"

with open(REPORTS / "task1_comparison.csv", newline="", encoding="utf-8-sig") as f:
    results = list(csv.DictReader(f))

def get_value(row, *keys, default="N/A"):
    for key in keys:
        if key in row and row[key] != "":
            return row[key]
    return default

def slide(title, subtitle, content):
    return f"""
    <section class="slide">
      <h1>{title}</h1>
      <p class="subtitle">{subtitle}</p>
      <div class="content">{content}</div>
    </section>
    """

rows = ""
for r in results:
    rows += f"""
    <tr>
      <td>{html.escape(get_value(r, 'variant', 'Variant'))}</td>
      <td>{html.escape(get_value(r, 'context_precision'))}</td>
      <td>{html.escape(get_value(r, 'context_recall'))}</td>
      <td>{html.escape(get_value(r, 'avg_response_time', 'average_time'))}</td>
    </tr>
    """

slides = ""

slides += slide(
    "RAG System Evaluation",
    "Client presentation | 02 December 2026",
    """
    <ul>
      <li>Objective: evaluate an HR knowledge assistant.</li>
      <li>Test dataset: 10 HR documents and 30 prepared questions.</li>
      <li>Compared three configurations: vector search, hybrid search, and hybrid search with reranking.</li>
      <li>Measured retrieval quality, answer-quality proxies, and response time.</li>
    </ul>
    <h2 class="highlight">Goal: balance answer quality, speed, and simplicity.</h2>
    """
)

slides += slide(
    "What did the experiments show?",
    "Average results across 30 questions",
    f"""
    <table>
      <tr><th>Variant</th><th>Precision</th><th>Recall</th><th>Average time (s)</th></tr>
      {rows}
    </table>
    <ul>
      <li>Variant A achieved the highest precision (0.2200) and recall (0.9633).</li>
      <li>Variant B was fastest (0.004545 seconds).</li>
      <li>Variant C did not improve retrieval scores over Variant B.</li>
    </ul>
    <p><img src="../reports/variant_comparison.png" alt="Variant comparison chart"></p>
    """
)

slides += slide(
    "What happened when answers were weak?",
    "Failure analysis of the eight lowest-scoring questions",
    """
    <ul>
      <li>The expected source document was retrieved for all 8 questions.</li>
      <li>The issue was answer selection, not document retrieval.</li>
      <li>After improving sentence selection, the average custom score increased from 0.5769 to 0.6681.</li>
      <li>Improvement: +0.0911, approximately 9.1 percentage points.</li>
      <li>Selected answers still need human validation.</li>
    </ul>
    """
)

slides += slide(
    "Can we trust it?",
    "Evidence, checks, and safe fallback",
    """
    <ul>
      <li>These are custom word-overlap metrics, not official RAGAS scores.</li>
      <li>A faithfulness score of 1.0 means answer words were found in retrieved context; it does not prove semantic correctness.</li>
      <li>The prototype uses TF-IDF retrieval and rule-based answer selection.</li>
      <li>If an answer is unclear or unsupported, it should say it cannot confirm and route the question for human review.</li>
      <li>Sensitive HR decisions must be checked against approved policy or an authorised HR representative.</li>
    </ul>
    """
)

slides += slide(
    "Recommendation and next steps",
    "A practical path toward a controlled pilot",
    """
    <ul>
      <li><b>Recommended baseline:</b> Variant A — Small Chunk + Vector Only.</li>
      <li>It achieved the highest measured precision and recall with the simplest retrieval setup.</li>
      <li><b>Estimated API cost:</b> INR 0 per 1,000 questions because this prototype uses no paid LLM or embedding API. Local infrastructure costs are excluded.</li>
      <li>Expand test questions, review incorrect answers, validate with HR users, and monitor performance.</li>
      <li><b>Decision:</b> suitable for further controlled testing, not yet ready for unsupervised HR use.</li>
    </ul>
    """
)

document = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>RAG Client Presentation</title>
<style>
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: Arial, sans-serif;
  background: #17263b;
  color: #263445;
}}
.slide {{
  display: none;
  width: 100vw;
  height: 100vh;
  padding: 6vh 8vw;
  background: #f1f5f9;
}}
.slide.active {{ display: block; }}
h1 {{
  color: #193b63;
  font-size: 38px;
  margin-bottom: 8px;
}}
.subtitle {{
  color: #54708b;
  font-size: 18px;
  border-bottom: 2px solid #aac2d8;
  padding-bottom: 18px;
}}
.content {{
  font-size: 23px;
  line-height: 1.5;
  margin-top: 35px;
}}
li {{ margin: 18px 0; }}
.highlight {{ color: #287a58; margin-top: 35px; }}
table {{
  border-collapse: collapse;
  width: 100%;
  font-size: 17px;
  margin: 20px 0;
}}
th, td {{
  border: 1px solid #aab8c5;
  padding: 12px;
  text-align: center;
}}
th {{ background: #dce8f2; }}
img {{ max-width: 65%; max-height: 190px; }}
.controls {{
  position: fixed;
  bottom: 15px;
  right: 25px;
  color: white;
}}
button {{
  padding: 10px 18px;
  margin-left: 8px;
  font-size: 16px;
  cursor: pointer;
}}
.counter {{ margin-right: 15px; }}
@media print {{
  body {{ background: white; }}
  .slide {{
    display: block !important;
    width: 100%;
    height: 100vh;
    page-break-after: always;
  }}
  .controls {{ display: none; }}
}}
</style>
</head>
<body>
{slides}
<div class="controls">
  <span class="counter" id="counter">1 / 5</span>
  <button onclick="changeSlide(-1)">Previous</button>
  <button onclick="changeSlide(1)">Next</button>
</div>
<script>
let current = 0;
const allSlides = document.querySelectorAll('.slide');
function showSlide() {{
  allSlides.forEach((s, i) => s.classList.toggle('active', i === current));
  document.getElementById('counter').textContent =
    (current + 1) + ' / ' + allSlides.length;
}}
function changeSlide(direction) {{
  current = Math.max(0, Math.min(allSlides.length - 1, current + direction));
  showSlide();
}}
document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowRight' || e.key === ' ') changeSlide(1);
  if (e.key === 'ArrowLeft') changeSlide(-1);
}});
showSlide();
</script>
</body>
</html>
"""

OUTPUT.write_text(document, encoding="utf-8")

print("CLIENT PRESENTATION CREATED SUCCESSFULLY!")
print("Presentation:", OUTPUT)
print("Slides: 5")