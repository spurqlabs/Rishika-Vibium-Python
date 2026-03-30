"""
Cucumber report generator for the Vibium/Behave framework.

Produces two artefacts in the configured reports directory:
  - cucumber-report.json  (standard Cucumber JSON format with base64 embeddings)
  - cucumber-report.html  (self-contained HTML matching the default Cucumber JVM report style)
"""

import json
import os
import re
import platform
from datetime import datetime


# ── Cucumber JSON builder ──────────────────────────────────────────────────────

def _build_cucumber_json(features):
    """Convert Behave Feature objects to Cucumber JSON format."""
    cucumber = []
    for feature in features:
        if feature.status.name == "skipped":
            continue
        scenarios = []
        for scenario in feature.scenarios:
            if scenario.status.name == "skipped":
                continue
            steps = []
            for step in scenario.steps:
                status = step.status.name if hasattr(step.status, "name") else str(step.status)
                duration_ns = int((step.duration or 0) * 1_000_000_000)
                s = {
                    "keyword": step.keyword.rstrip() + " ",
                    "name": step.name,
                    "match": {"location": ""},
                    "result": {"status": status, "duration": duration_ns},
                }
                if step.error_message:
                    s["result"]["error_message"] = step.error_message
                b64 = getattr(step, 'screenshot_b64', None)
                if b64:
                    s["embeddings"] = [{"mime_type": "image/png", "data": b64}]
                steps.append(s)
            scenarios.append({
                "type": "scenario",
                "keyword": "Scenario",
                "name": scenario.name,
                "id": scenario.name.lower().replace(" ", "-"),
                "description": "",
                "tags": [{"name": f"@{t}"} for t in scenario.tags],
                "steps": steps,
            })
        if scenarios:
            uri = (feature.filename or "").replace("\\", "/")
            cucumber.append({
                "keyword": "Feature",
                "name": feature.name,
                "description": " ".join(feature.description) if feature.description else "",
                "uri": uri,
                "id": feature.name.lower().replace(" ", "-"),
                "tags": [{"name": f"@{t}"} for t in feature.tags],
                "elements": scenarios,
            })
    return cucumber


# ── HTML helpers ───────────────────────────────────────────────────────────────

def _highlight_params(text):
    """Colour quoted string parameters blue, like the default Cucumber report."""
    escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r'"([^"]*)"', r'<span class="param">&quot;\1&quot;</span>', escaped)


def _step_icon(status):
    icons = {
        "passed":    ("passed",    "✓"),
        "failed":    ("failed",    "✗"),
        "skipped":   ("skipped",   "↷"),
        "undefined": ("undefined", "?"),
        "pending":   ("skipped",   "…"),
    }
    css, char = icons.get(status, ("undefined", "?"))
    return f'<span class="step-icon {css}">{char}</span>'


def _format_duration(total_ns):
    ms = total_ns / 1_000_000
    if ms < 1000:
        return f"{ms:.0f}ms"
    return f"{ms / 1000:.2f}s"


def _build_html(cucumber_data, generated_at):
    # ── Compute totals ─────────────────────────────────────────────────────────
    total_scenarios = passed_sc = failed_sc = 0
    total_duration_ns = 0

    for feature in cucumber_data:
        for scenario in feature.get("elements", []):
            total_scenarios += 1
            sc_failed = False
            for step in scenario.get("steps", []):
                total_duration_ns += step["result"].get("duration", 0)
                if step["result"]["status"] == "failed":
                    sc_failed = True
            if sc_failed:
                failed_sc += 1
            else:
                passed_sc += 1

    pass_pct      = int(passed_sc / total_scenarios * 100) if total_scenarios else 0
    banner_class  = "passed" if failed_sc == 0 else "failed"
    banner_text   = (
        f"{passed_sc} PASSED" if failed_sc == 0
        else f"{failed_sc} FAILED, {passed_sc} PASSED"
    )
    total_features = len(cucumber_data)

    # ── Environment info ───────────────────────────────────────────────────────
    os_name    = f"{platform.system()} {platform.release()}"
    py_version = platform.python_version()
    try:
        import behave
        behave_ver = f"behave {behave.__version__}"
    except Exception:
        behave_ver = "behave"

    # ── Feature HTML ───────────────────────────────────────────────────────────
    features_html = ""
    for fi, feature in enumerate(cucumber_data):
        f_tags     = " ".join(t["name"] for t in feature.get("tags", []))
        f_desc     = feature.get("description", "")
        f_uri      = feature.get("uri", "")
        f_failed   = any(
            any(s["result"]["status"] == "failed" for s in sc.get("steps", []))
            for sc in feature.get("elements", [])
        )
        f_status   = "failed" if f_failed else "passed"

        scenarios_html = ""
        for si, scenario in enumerate(feature.get("elements", [])):
            s_tags  = " ".join(t["name"] for t in scenario.get("tags", []))
            steps   = scenario.get("steps", [])
            sc_fail = any(s["result"]["status"] == "failed" for s in steps)

            steps_html = ""
            for step_idx, step in enumerate(steps):
                st          = step["result"]["status"]
                duration_ms = round(step["result"]["duration"] / 1_000_000, 1)
                img_id      = f"scr_{fi}_{si}_{step_idx}"

                error_html = ""
                if step["result"].get("error_message"):
                    err = (step["result"]["error_message"]
                           .replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
                    error_html = f'<div class="step-error">{err}</div>'

                screenshot_html = ""
                if step.get("embeddings"):
                    b64 = step["embeddings"][0]["data"]
                    toggle_js = (
                        f"var d=document.getElementById('{img_id}');"
                        f"d.style.display=d.style.display==='none'?'block':'none';"
                        f"this.textContent=d.style.display==='none'?'Show screenshot':'Hide screenshot'"
                    )
                    screenshot_html = (
                        f'<div class="step-screenshot">'
                        f'<a href="javascript:void(0)" onclick="{toggle_js}" '
                        f'class="scr-toggle">Show screenshot</a>'
                        f'<div id="{img_id}" style="display:none;">'
                        f'<img src="data:image/png;base64,{b64}" /></div>'
                        f'</div>'
                    )

                steps_html += (
                    f'<li class="step {st}" data-search="{step["keyword"]}{step["name"]}">'
                    f'<div class="step-line">'
                    f'{_step_icon(st)}'
                    f'<span class="step-keyword">{step["keyword"]}</span>'
                    f'<span class="step-name">{_highlight_params(step["name"])}</span>'
                    f'<span class="step-duration">{duration_ms}ms</span>'
                    f'</div>'
                    f'{error_html}{screenshot_html}'
                    f'</li>'
                )

            s_tag_html = f'<div class="tags">{s_tags}</div>' if s_tags else ''
            sc_icon    = "✗" if sc_fail else "🔗"
            scenarios_html += (
                f'<div class="scenario" data-search="{scenario["name"]}">'
                f'{s_tag_html}'
                f'<h3 class="scenario-title">'
                f'<span class="scenario-icon">{sc_icon}</span>'
                f'<strong>Scenario:</strong>&nbsp;{scenario["name"]}'
                f'</h3>'
                f'<ul class="steps">{steps_html}</ul>'
                f'</div>'
            )

        f_tag_html  = f'<div class="tags">{f_tags}</div>' if f_tags else ''
        f_desc_html = ""
        if f_desc:
            safe_desc = f_desc.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            f_desc_html = f'<div class="feature-description">{safe_desc}</div>'

        features_html += f"""
<div class="feature" id="feature-{fi}" data-search="{feature['name']}">
  <div class="feature-header" onclick="toggleFeature({fi})">
    <span class="chevron" id="chev-{fi}">&#9660;</span>
    <span class="feature-status {f_status}"></span>
    <span class="feature-path">{f_uri}</span>
  </div>
  <div class="feature-body" id="fbody-{fi}">
    {f_tag_html}
    <h2 class="feature-name"><strong>Feature:</strong>&nbsp;{feature['name']}</h2>
    {f_desc_html}
    {scenarios_html}
  </div>
</div>"""

    # ── Full page ──────────────────────────────────────────────────────────────
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Cucumber Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
         font-size: 13px; color: #333; background: #f5f5f5; }}

  /* ── Banner ── */
  #banner {{ text-align: center; padding: 12px 0; font-size: 18px; font-weight: bold;
             color: #fff; letter-spacing: 1px; }}
  #banner.passed {{ background: #2d9948; }}
  #banner.failed {{ background: #c0392b; }}

  /* ── Stats row ── */
  .stats {{ display: flex; background: #fff; border-bottom: 1px solid #e0e0e0; }}
  .stat-cell {{ flex: 1; text-align: center; padding: 18px 10px;
               border-right: 1px solid #e0e0e0; }}
  .stat-cell:last-child {{ border-right: none; }}
  .stat-value {{ font-size: 26px; font-weight: bold; color: #333; }}
  .stat-label {{ font-size: 12px; color: #888; margin-top: 2px; }}
  .stat-sub   {{ font-size: 12px; color: #555; margin-top: 2px; }}

  /* ── Env row ── */
  .env {{ display: flex; background: #fff; border-bottom: 1px solid #e0e0e0; }}
  .env-cell {{ flex: 1; text-align: center; padding: 14px 10px;
              border-right: 1px solid #e0e0e0; }}
  .env-cell:last-child {{ border-right: none; }}
  .env-icon  {{ font-size: 28px; display: block; margin-bottom: 4px; }}
  .env-label {{ font-size: 12px; color: #555; }}

  /* ── Search ── */
  .search-bar {{ padding: 12px 20px; background: #fff; border-bottom: 1px solid #e0e0e0; }}
  .search-bar input {{
    padding: 7px 12px; border: 1px solid #ccc; border-radius: 4px;
    font-size: 13px; width: 100%; max-width: 420px; outline: none;
  }}
  .search-bar input:focus {{ border-color: #888; }}
  .search-hint {{ font-size: 11px; color: #888; margin-top: 4px; }}
  .search-hint a {{ color: #1a73e8; }}

  /* ── Feature ── */
  .feature {{ margin: 16px 20px; background: #fff;
              border: 1px solid #ddd; border-radius: 2px; }}
  .feature-header {{ display: flex; align-items: center; gap: 8px;
                     padding: 9px 14px; background: #f5f5f5;
                     border-bottom: 1px solid #ddd; cursor: pointer;
                     user-select: none; }}
  .feature-header:hover {{ background: #ebebeb; }}
  .chevron {{ font-size: 11px; color: #666; width: 12px; }}
  .feature-status {{ width: 13px; height: 13px; border-radius: 50%; flex-shrink: 0; }}
  .feature-status.passed {{ background: #2d9948; }}
  .feature-status.failed {{ background: #c0392b; }}
  .feature-path {{ font-size: 12px; color: #555; font-family: "Courier New", monospace; }}
  .feature-body {{ padding: 16px 20px; }}
  .feature-name {{ font-size: 20px; font-weight: normal; margin-bottom: 8px; }}
  .feature-description {{ font-size: 12px; color: #555; line-height: 1.7;
                          margin-bottom: 14px; white-space: pre-line; }}

  /* ── Tags ── */
  .tags {{ color: #c8922a; font-size: 12px; margin-bottom: 3px; }}

  /* ── Scenario ── */
  .scenario {{ margin-bottom: 18px; }}
  .scenario-title {{ font-size: 15px; margin: 6px 0 8px; display: flex;
                     align-items: center; gap: 6px; }}
  .scenario-title strong {{ color: #333; }}
  .scenario-icon {{ font-size: 13px; color: #555; }}

  /* ── Steps ── */
  .steps {{ list-style: none; padding: 0; margin: 0; }}
  .step {{ padding: 2px 0; }}
  .step-line {{ display: flex; align-items: baseline; gap: 5px; }}
  .step-icon {{ width: 15px; height: 15px; border-radius: 50%;
               display: inline-flex; align-items: center; justify-content: center;
               font-size: 9px; color: #fff; flex-shrink: 0; }}
  .step-icon.passed    {{ background: #2d9948; }}
  .step-icon.failed    {{ background: #c0392b; }}
  .step-icon.skipped   {{ background: #f39c12; }}
  .step-icon.undefined {{ background: #aaa; }}
  .step-keyword {{ font-weight: bold; }}
  .step-name    {{ flex: 1; }}
  .param        {{ color: #1a73e8; }}
  .step-duration {{ font-size: 11px; color: #bbb; white-space: nowrap; padding-left: 6px; }}

  .step-error {{
    margin: 4px 0 4px 20px; padding: 6px 10px;
    background: #fff3f3; border-left: 3px solid #c0392b;
    font-family: "Courier New", monospace; font-size: 11px;
    color: #721c24; white-space: pre-wrap; word-break: break-all;
  }}
  .step-screenshot {{ margin: 5px 0 5px 20px; }}
  .step-screenshot img {{ max-width: 100%; max-height: 300px;
                          border: 1px solid #ddd; display: block; margin-top: 4px; }}
  .scr-toggle {{ font-size: 11px; color: #1a73e8; cursor: pointer; text-decoration: none; }}
  .scr-toggle:hover {{ text-decoration: underline; }}
</style>
</head>
<body>

<div id="banner" class="{banner_class}">{banner_text}</div>

<div class="stats">
  <div class="stat-cell">
    <div class="stat-value">{pass_pct}%</div>
    <div class="stat-label">passed</div>
    <div class="stat-sub">{total_scenarios} executed</div>
  </div>
  <div class="stat-cell">
    <div class="stat-value">{generated_at.split()[0]}</div>
    <div class="stat-label">last run</div>
    <div class="stat-sub">{generated_at.split()[1]}</div>
  </div>
  <div class="stat-cell">
    <div class="stat-value">{_format_duration(total_duration_ns)}</div>
    <div class="stat-label">duration</div>
    <div class="stat-sub">{total_features} feature{"s" if total_features != 1 else ""}</div>
  </div>
</div>

<div class="env">
  <div class="env-cell">
    <span class="env-icon">&#128187;</span>
    <span class="env-label">{os_name}</span>
  </div>
  <div class="env-cell">
    <span class="env-icon">&#128013;</span>
    <span class="env-label">Python {py_version}</span>
  </div>
  <div class="env-cell">
    <span class="env-icon">&#129361;</span>
    <span class="env-label">{behave_ver}</span>
  </div>
</div>

<div class="search-bar">
  <input id="search" type="text" placeholder="Search with text or @tags"
         oninput="doSearch(this.value)" />
  <div class="search-hint">
    Search by scenario name, step text, or tag (e.g. <code>@smoke</code>)
  </div>
</div>

<div id="features">
{features_html}
</div>

<script>
function toggleFeature(fi) {{
  var body = document.getElementById('fbody-' + fi);
  var chev = document.getElementById('chev-' + fi);
  var hidden = body.style.display === 'none';
  body.style.display = hidden ? '' : 'none';
  chev.innerHTML = hidden ? '&#9660;' : '&#9654;';
}}

function doSearch(q) {{
  q = q.trim().toLowerCase();
  document.querySelectorAll('.feature').forEach(function(feat) {{
    var anyVisible = false;
    feat.querySelectorAll('.scenario').forEach(function(sc) {{
      var text = (sc.dataset.search || '').toLowerCase();
      sc.querySelectorAll('.step').forEach(function(st) {{
        text += ' ' + (st.dataset.search || '').toLowerCase();
      }});
      // also match tags inside the scenario
      sc.querySelectorAll('.tags').forEach(function(t) {{
        text += ' ' + t.textContent.toLowerCase();
      }});
      var match = !q || text.indexOf(q) >= 0;
      sc.style.display = match ? '' : 'none';
      if (match) anyVisible = true;
    }});
    feat.style.display = anyVisible || !q ? '' : 'none';
    if (anyVisible && q) {{
      document.getElementById('fbody-' + feat.id.replace('feature-','')).style.display = '';
      document.getElementById('chev-' + feat.id.replace('feature-','')).innerHTML = '&#9660;';
    }}
  }});
}}
</script>
</body>
</html>"""


# ── Public API ─────────────────────────────────────────────────────────────────

def generate(features, reports_dir="reports"):
    """
    Generate cucumber-report.json and cucumber-report.html in reports_dir.
    Screenshots are read from step.screenshot_b64 set by the after_step hook.
    """
    os.makedirs(reports_dir, exist_ok=True)

    cucumber_data = _build_cucumber_json(features)
    if not cucumber_data:
        print("\n[CucumberReport] No features to report (all skipped).")
        return

    json_path = os.path.join(reports_dir, "cucumber-report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(cucumber_data, f, indent=2, ensure_ascii=False)

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html_path = os.path.join(reports_dir, "cucumber-report.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(_build_html(cucumber_data, generated_at))

    print(f"\n[CucumberReport] JSON : {os.path.abspath(json_path)}")
    print(f"[CucumberReport] HTML : {os.path.abspath(html_path)}")
