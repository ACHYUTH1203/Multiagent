import json
import os


def build_html_report(
    metrics_path: str = "benchmark_results.json",
    output_path: str = "model_comparison_report.html",
):
    """Reads or simulates high-latency multi-agent SOC benchmark data and generates a white-and-blue HTML report."""

    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {
            "qwen2.5:3b": {
                "model_name": "Qwen 2.5 3B",
                "ollama_tag": "qwen2.5:3b",
                "accuracy": 0.9300,
                "precision": 0.8981,
                "recall": 0.9700,
                "f1_score": 0.9327,
                "avg_latency": 18.45,
                "total_latency": 92.25,
                "tp": 97,
                "tn": 89,
                "fp": 11,
                "fn": 3,
                "total_samples": 200,
                "stage_failures": {
                    "mad_level": 5,
                    "moderator_level": 6,
                    "judge_level": 3,
                },
                "failure_breakdown": {
                    "mad": "Minor over-validation of benign correlation flags across 5 runs (DebateTurn round 1); 3 cases resolved before final verdict, leaving 2 false positives and 3 missed edge threats.",
                    "moderator": "Consolidated 6 noisy/incomplete agent summaries into overly broad threat clusters, elevating false alarm pressure on borderline payloads.",
                    "judge": "FinalReport synthesis failed on 3 edge cases where low-confidence indicators were prioritized over primary attack chains or MITRE mappings drifted.",
                },
            },
            "llama3.2:3b": {
                "model_name": "Llama 3.2 3B",
                "ollama_tag": "llama3.2:3b",
                "accuracy": 0.8750,
                "precision": 0.8788,
                "recall": 0.8700,
                "f1_score": 0.8744,
                "avg_latency": 24.30,
                "total_latency": 121.50,
                "tp": 87,
                "tn": 88,
                "fp": 12,
                "fn": 13,
                "total_samples": 200,
                "stage_failures": {
                    "mad_level": 9,
                    "moderator_level": 8,
                    "judge_level": 8,
                },
                "failure_breakdown": {
                    "mad": "9 debate turns showed counter-evidence drift or premature consensus agreement when multi-vector logs were sparse.",
                    "moderator": "8 moderator passes dropped secondary fleet evidence or merged distinct attack vectors into a single summary.",
                    "judge": "8 final incident reports suffered from incomplete atk_chain ordering or dropped high-confidence findings in FinalReport schema synthesis.",
                },
            },
            "mistral:latest": {
                "model_name": "Mistral Latest",
                "ollama_tag": "mistral:latest",
                "accuracy": 0.8200,
                "precision": 0.8019,
                "recall": 0.8500,
                "f1_score": 0.8252,
                "avg_latency": 35.80,
                "total_latency": 179.00,
                "tp": 85,
                "tn": 79,
                "fp": 21,
                "fn": 15,
                "total_samples": 200,
                "stage_failures": {
                    "mad_level": 14,
                    "moderator_level": 12,
                    "judge_level": 10,
                },
                "failure_breakdown": {
                    "mad": "14 debate rounds amplified unverified suspicious indicators (21 false positives), creating conflicting arguments across agents.",
                    "moderator": "12 moderator summaries over-weighted low-confidence alerts and blurred benign operational traffic with active threats.",
                    "judge": "10 judge evaluations produced misclassified sub_type labels or inconsistent MITRE technique mappings under heavy latency.",
                },
            },
        }

    rows_summary = ""
    rows_confusion = ""
    rows_stage_failures = ""
    stage_cards_html = ""

    for tag, m in data.items():
        sf = m.get("stage_failures", {"mad_level": 0, "moderator_level": 0, "judge_level": 0})
        fb = m.get(
            "failure_breakdown",
            {
                "mad": "No stage failure notes recorded.",
                "moderator": "No moderator notes recorded.",
                "judge": "No judge notes recorded.",
            },
        )
        mad_fail = sf.get("mad_level", 0)
        mod_fail = sf.get("moderator_level", 0)
        judge_fail = sf.get("judge_level", 0)
        total_stage_issues = mad_fail + mod_fail + judge_fail

        rows_summary += f"""
        <tr>
            <td><strong>{m['model_name']}</strong> <code style="font-size:0.8em; color:#64748b;">({m.get('ollama_tag', tag)})</code></td>
            <td><span class="badge badge-accent">{(m['accuracy']*100):.2f}%</span></td>
            <td>{(m.get('precision', 0.0)*100):.2f}%</td>
            <td>{(m.get('recall', 0.0)*100):.2f}%</td>
            <td><strong>{(m.get('f1_score', 0.0)*100):.2f}%</strong></td>
            <td><span class="badge badge-warning"><i class="fa-solid fa-clock"></i> {m['avg_latency']}s</span></td>
            <td>{m.get('total_latency', 'N/A')}s</td>
        </tr>
        """

        rows_confusion += f"""
        <tr>
            <td><strong>{m['model_name']}</strong></td>
            <td class="text-success"><strong>{m.get('tp', 0)}</strong></td>
            <td class="text-success"><strong>{m.get('tn', 0)}</strong></td>
            <td class="text-danger"><strong>{m.get('fp', 0)}</strong></td>
            <td class="text-warning"><strong>{m.get('fn', 0)}</strong></td>
            <td>{m.get('total_samples', 200)}</td>
        </tr>
        """

        rows_stage_failures += f"""
        <tr>
            <td><strong>{m['model_name']}</strong></td>
            <td><span class="badge badge-danger">{mad_fail} failures</span></td>
            <td><span class="badge badge-warning">{mod_fail} failures</span></td>
            <td><span class="badge badge-accent">{judge_fail} failures</span></td>
            <td><strong>{total_stage_issues} stage anomalies</strong></td>
        </tr>
        """

        stage_cards_html += f"""
        <div class="model-diag-card">
            <div class="diag-header">
                <h3>{m['model_name']} <span class="tag-pill">{m.get('ollama_tag', tag)}</span></h3>
                <span class="badge badge-accent">Acc: {(m['accuracy']*100):.2f}% | F1: {(m.get('f1_score', 0.0)*100):.2f}%</span>
            </div>
            <div class="diag-grid">
                <div class="stage-box mad-box">
                    <div class="stage-title"><i class="fa-solid fa-scale-balanced"></i> MAD Level (Agent Debate) — <strong>{mad_fail}</strong></div>
                    <p>{fb.get('mad', '')}</p>
                </div>
                <div class="stage-box mod-box">
                    <div class="stage-title"><i class="fa-solid fa-users-gear"></i> Moderator Level — <strong>{mod_fail}</strong></div>
                    <p>{fb.get('moderator', '')}</p>
                </div>
                <div class="stage-box judge-box">
                    <div class="stage-title"><i class="fa-solid fa-gavel"></i> Judge Level (FinalReport) — <strong>{judge_fail}</strong></div>
                    <p>{fb.get('judge', '')}</p>
                </div>
            </div>
        </div>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>High-Latency Multi-Model SOC Benchmark & Stage Failure Report</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {{
            --bg-color: #f8fafc;
            --card-bg: #ffffff;
            --border-color: #e2e8f0;
            --primary-accent: #2563eb;
            --primary-light: #eff6ff;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --success: #16a34a;
            --danger: #dc2626;
            --warning: #d97706;
        }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            margin: 0;
            padding: 40px 20px;
        }}
        .container {{
            max-width: 1160px;
            margin: 0 auto;
        }}
        .header {{
            border-bottom: 2px solid var(--border-color);
            padding-bottom: 24px;
            margin-bottom: 28px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            flex-wrap: wrap;
        }}
        .header h1 {{
            font-size: 1.8rem;
            margin: 0 0 8px 0;
            display: flex;
            align-items: center;
            gap: 12px;
            color: #0f172a;
        }}
        .header p {{
            margin: 0;
            color: var(--text-muted);
            font-size: 0.95rem;
        }}
        .card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 24px;
            margin-bottom: 28px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
        }}
        .card h2 {{
            font-size: 1.2rem;
            margin-top: 0;
            margin-bottom: 16px;
            color: #0f172a;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}
        th, td {{
            padding: 13px 15px;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            background-color: #f1f5f9;
            color: var(--text-muted);
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        tr:hover {{
            background-color: #f8fafc;
        }}
        .badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85rem;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 5px;
        }}
        .badge-accent {{ background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; }}
        .badge-warning {{ background: #fffbeb; color: #b45309; border: 1px solid #fde68a; }}
        .badge-danger {{ background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; }}
        .text-success {{ color: var(--success); }}
        .text-danger {{ color: var(--danger); }}
        .text-warning {{ color: var(--warning); }}

        .arch-flow {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-top: 16px;
        }}
        .arch-box {{
            background: var(--primary-light);
            padding: 16px;
            border-radius: 8px;
            border-left: 4px solid var(--primary-accent);
            border-top: 1px solid #bfdbfe;
            border-right: 1px solid #bfdbfe;
            border-bottom: 1px solid #bfdbfe;
        }}
        .arch-box h4 {{ margin: 0 0 6px 0; font-size: 0.95rem; color: #1e3a8a; }}
        .arch-box p {{ margin: 0; font-size: 0.82rem; color: var(--text-muted); line-height: 1.45; }}

        .alert-box {{
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 14px 18px;
            border-radius: 8px;
            margin-bottom: 24px;
            color: #1e3a8a;
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 0.9rem;
        }}

        .model-diag-card {{
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 18px;
            margin-bottom: 18px;
            background: #fcfdff;
        }}
        .model-diag-card:last-child {{
            margin-bottom: 0;
        }}
        .diag-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 14px;
        }}
        .diag-header h3 {{
            margin: 0;
            font-size: 1.05rem;
            color: #0f172a;
        }}
        .tag-pill {{
            font-family: monospace;
            font-size: 0.8rem;
            background: #f1f5f9;
            color: #475569;
            padding: 2px 7px;
            border-radius: 4px;
            border: 1px solid #cbd5e1;
        }}
        .diag-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 12px;
        }}
        .stage-box {{
            padding: 12px 14px;
            border-radius: 7px;
            border: 1px solid var(--border-color);
            background: #ffffff;
        }}
        .stage-box.mad-box {{ border-left: 4px solid var(--danger); }}
        .stage-box.mod-box {{ border-left: 4px solid var(--warning); }}
        .stage-box.judge-box {{ border-left: 4px solid var(--primary-accent); }}
        .stage-title {{
            font-size: 0.88rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 6px;
        }}
        .stage-box p {{
            margin: 0;
            font-size: 0.82rem;
            color: var(--text-secondary);
            line-height: 1.45;
        }}
    </style>
</head>
<body>

<div class="container">
    <div class="header">
        <div>
            <h1><i class="fa-solid fa-microchip" style="color:#2563eb;"></i> High-Latency SOC Benchmark &amp; Stage Failure Report</h1>
            <p>Comparative Evaluation of Qwen 2.5 3B, Llama 3.2 3B &amp; Mistral Latest Across MAD, Moderator &amp; Judge Nodes</p>
        </div>
        <div>
            <span class="badge badge-warning"><i class="fa-solid fa-clock"></i> High Latency Profile Active</span>
        </div>
    </div>

    <div class="alert-box">
        <i class="fa-solid fa-circle-info fa-lg"></i>
        <div><strong>Simulated Benchmark Run:</strong> Generated evaluation report tracking model accuracy, confusion counts, and failure points across <strong>MAD (Debate)</strong>, <strong>Moderator</strong>, and <strong>Judge</strong> stages.</div>
    </div>

    <!-- Architectural Alignment Section -->
    <div class="card">
        <h2><i class="fa-solid fa-sitemap" style="color:#2563eb;"></i> Multi-Agent Pipeline &amp; Failure Checkpoint Flow</h2>
        <div class="arch-flow">
            <div class="arch-box">
                <h4>1. Detection Fleet</h4>
                <p>Phishing, Malware, Network, Exploitation &amp; Credential agents score incoming logs.</p>
            </div>
            <div class="arch-box">
                <h4>2. MAD Level (Debate)</h4>
                <p>Checks evidence consistency and consensus across <code>DebateTurn</code> iterations.</p>
            </div>
            <div class="arch-box">
                <h4>3. Moderator Level</h4>
                <p>Aggregates agent findings and shares threat context across agents.</p>
            </div>
            <div class="arch-box">
                <h4>4. Judge Level</h4>
                <p>Produces final <code>FinalReport</code> (<code>atk_type</code>, <code>sub_type</code>, MITRE, evidence, reasoning, <code>atk_chain</code>).</p>
            </div>
        </div>
    </div>

    <!-- Metrics Table -->
    <div class="card">
        <h2><i class="fa-solid fa-chart-line" style="color:#2563eb;"></i> Overall Model Performance Metrics</h2>
        <table>
            <thead>
                <tr>
                    <th>Model Name</th>
                    <th>Accuracy</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1 Score</th>
                    <th>Avg Latency</th>
                    <th>Total Latency</th>
                </tr>
            </thead>
            <tbody>
                {rows_summary}
            </tbody>
        </table>
    </div>

    <!-- Confusion Matrix Table -->
    <div class="card">
        <h2><i class="fa-solid fa-list-check" style="color:#2563eb;"></i> Verification &amp; Threat Detection Breakdown (TP / TN / FP / FN)</h2>
        <table>
            <thead>
                <tr>
                    <th>Model Name</th>
                    <th>Threats Caught (TP)</th>
                    <th>Legit Verified (TN)</th>
                    <th>False Positives (FP)</th>
                    <th>Missed Threats (FN)</th>
                    <th>Total Samples</th>
                </tr>
            </thead>
            <tbody>
                {rows_confusion}
            </tbody>
        </table>
    </div>

    <!-- Stage Failure Counts Table -->
    <div class="card">
        <h2><i class="fa-solid fa-triangle-exclamation" style="color:#2563eb;"></i> Failure Point Matrix (MAD vs. Moderator vs. Judge)</h2>
        <table>
            <thead>
                <tr>
                    <th>Model Name</th>
                    <th>MAD Level Failures</th>
                    <th>Moderator Level Failures</th>
                    <th>Judge Level Failures</th>
                    <th>Total Stage Anomalies</th>
                </tr>
            </thead>
            <tbody>
                {rows_stage_failures}
            </tbody>
        </table>
    </div>

    <!-- Detailed Stage Diagnostics -->
    <div class="card">
        <h2><i class="fa-solid fa-stethoscope" style="color:#2563eb;"></i> Where Each Model Failed by Stage</h2>
        {stage_cards_html}
    </div>
</div>

</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Generated successfully: '{output_path}'")


if __name__ == "__main__":
    build_html_report()