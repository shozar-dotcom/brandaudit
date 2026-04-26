# BrandAudit — report.py
# Module 4: Brand Scoring & Report Generator
# Author: Shaislamova

import json
import os
from datetime import datetime


# ─────────────────────────────────────────────
# MAIN FUNCTION — call this from outside
# ─────────────────────────────────────────────

def generate(visual_result: dict, voice_result: dict) -> dict:
    """
    Generate a full brand audit report from visual and voice results.

    Args:
        visual_result (dict): Output from visual.analyze()
        voice_result  (dict): Output from voice.analyze()

    Returns:
        dict: Full brand report with scores and recommendations.

    Usage:
        from brandaudit import visual, voice, report
        v = visual.analyze("https://stripe.com")
        t = voice.analyze("https://stripe.com")
        r = report.generate(v, t)
        print(r["overall_score"])
        report.export_json(r)
        report.export_html(r)
    """
    url = visual_result.get("url", "unknown")
    print(f"[BrandAudit] Generating report for: {url}")

    visual_score  = _score_visual(visual_result)
    voice_score   = _score_voice(voice_result)
    overall_score = round((visual_score + voice_score) / 2)

    recommendations = _generate_recommendations(
        visual_result, voice_result, visual_score, voice_score
    )

    report = {
        "url"           : url,
        "generated_at"  : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scores"        : {
            "visual"  : visual_score,
            "voice"   : voice_score,
            "overall" : overall_score,
        },
        "grade"             : _get_grade(overall_score),
        "visual_data"       : visual_result,
        "voice_data"        : voice_result,
        "recommendations"   : recommendations,
    }

    return report


# ─────────────────────────────────────────────
# SCORING — Visual
# ─────────────────────────────────────────────

def _score_visual(result: dict) -> int:
    """
    Score the visual brand identity out of 100.

    Breakdown:
        - Has CSS colors found      : 30 pts
        - Has image colors found    : 20 pts
        - Has CSS fonts found       : 30 pts
        - Has Google Fonts found    : 20 pts
    """
    if "error" in result:
        return 0

    score = 0

    # Colors from CSS
    css_colors = result.get("colors", {}).get("from_css", [])
    if len(css_colors) >= 5:
        score += 30
    elif len(css_colors) >= 1:
        score += 15

    # Colors from images
    img_colors = result.get("colors", {}).get("from_images", [])
    if len(img_colors) >= 3:
        score += 20
    elif len(img_colors) >= 1:
        score += 10

    # Fonts from CSS
    css_fonts = result.get("fonts", {}).get("from_css", [])
    if len(css_fonts) >= 3:
        score += 30
    elif len(css_fonts) >= 1:
        score += 15

    # Google Fonts
    google_fonts = result.get("fonts", {}).get("from_google_fonts", [])
    if len(google_fonts) >= 1:
        score += 20

    return min(score, 100)


# ─────────────────────────────────────────────
# SCORING — Voice
# ─────────────────────────────────────────────

def _score_voice(result: dict) -> int:
    """
    Score the brand voice out of 100.

    Breakdown:
        - Has a clear dominant tone     : 30 pts
        - Sentiment is positive/neutral : 25 pts
        - Reading level is accessible   : 25 pts
        - Has meaningful keywords       : 20 pts
    """
    if "error" in result:
        return 0

    score = 0

    # Dominant tone exists and is strong
    tone = result.get("tone", {})
    dominant = tone.get("dominant", "")
    scores   = tone.get("scores", {})
    if dominant and scores.get(dominant, 0) > 0.5:
        score += 30
    elif dominant:
        score += 15

    # Sentiment
    sentiment = result.get("sentiment", {})
    polarity  = sentiment.get("polarity", 0)
    if polarity >= 0:       # positive or neutral
        score += 25
    else:                   # negative tone
        score += 10

    # Reading level (Easy or Medium = best for brands)
    reading = result.get("reading_level", {})
    label   = reading.get("label", "")
    if label in ["Very Easy", "Easy"]:
        score += 25
    elif label == "Medium":
        score += 20
    elif label == "Difficult":
        score += 10
    else:
        score += 5

    # Keywords found
    keywords = result.get("keywords", [])
    if len(keywords) >= 8:
        score += 20
    elif len(keywords) >= 4:
        score += 10

    return min(score, 100)


# ─────────────────────────────────────────────
# GRADE
# ─────────────────────────────────────────────

def _get_grade(score: int) -> str:
    """Convert numeric score to a letter grade."""
    if score >= 90:
        return "A — Excellent"
    elif score >= 75:
        return "B — Good"
    elif score >= 60:
        return "C — Average"
    elif score >= 40:
        return "D — Needs Work"
    else:
        return "F — Poor"


# ─────────────────────────────────────────────
# RECOMMENDATIONS
# ─────────────────────────────────────────────

def _generate_recommendations(
    visual: dict, voice: dict,
    visual_score: int, voice_score: int
) -> list:
    """Generate actionable recommendations based on scores."""
    recs = []

    # Visual recommendations
    css_colors = visual.get("colors", {}).get("from_css", [])
    img_colors = visual.get("colors", {}).get("from_images", [])
    css_fonts  = visual.get("fonts", {}).get("from_css", [])
    gfonts     = visual.get("fonts", {}).get("from_google_fonts", [])

    if len(css_colors) < 3:
        recs.append("Define a clear color palette in your CSS with at least 3 brand colors.")
    if len(img_colors) < 2:
        recs.append("Ensure your images reflect your brand color palette consistently.")
    if len(css_fonts) < 2:
        recs.append("Establish a clear font system with a primary and secondary typeface.")
    if not gfonts and len(css_fonts) < 2:
        recs.append("Consider using Google Fonts for consistent cross-platform typography.")

    # Voice recommendations
    sentiment = voice.get("sentiment", {})
    polarity  = sentiment.get("polarity", 0)
    reading   = voice.get("reading_level", {})
    label     = reading.get("label", "")
    tone      = voice.get("tone", {})
    dominant  = tone.get("dominant", "")

    if polarity < 0:
        recs.append("Your website copy has a negative tone. Consider more positive, solution-focused language.")
    if label in ["Difficult", "Very Difficult"]:
        recs.append("Your copy is hard to read. Simplify sentences and use shorter words for broader appeal.")
    if not dominant:
        recs.append("Your brand voice lacks a clear tone. Define whether you want to sound friendly, bold, or inspirational.")

    # Overall
    if visual_score < 60:
        recs.append("Your visual identity needs strengthening. Focus on consistent colors and typography.")
    if voice_score < 60:
        recs.append("Your brand voice needs work. Ensure consistent tone across all pages.")
    if not recs:
        recs.append("Your brand is strong! Keep maintaining consistency across all channels.")

    return recs


# ─────────────────────────────────────────────
# EXPORT — JSON
# ─────────────────────────────────────────────

def export_json(report: dict, filename: str = "brandaudit_report.json") -> str:
    """
    Export the report as a JSON file.

    Args:
        report   (dict): The report from generate()
        filename (str):  Output filename

    Returns:
        str: Path to the saved file
    """
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[BrandAudit] JSON report saved: {filename}")
    return filename


# ─────────────────────────────────────────────
# EXPORT — HTML
# ─────────────────────────────────────────────

def export_html(report: dict, filename: str = "brandaudit_report.html") -> str:
    """
    Export the report as a clean HTML file.

    Args:
        report   (dict): The report from generate()
        filename (str):  Output filename

    Returns:
        str: Path to the saved file
    """
    url           = report["url"]
    generated_at  = report["generated_at"]
    overall       = report["scores"]["overall"]
    visual_score  = report["scores"]["visual"]
    voice_score   = report["scores"]["voice"]
    grade         = report["grade"]
    recs          = report["recommendations"]
    keywords      = report["voice_data"].get("keywords", [])
    tone          = report["voice_data"].get("tone", {}).get("dominant", "N/A")
    sentiment     = report["voice_data"].get("sentiment", {}).get("label", "N/A")
    reading       = report["voice_data"].get("reading_level", {}).get("label", "N/A")
    css_colors    = report["visual_data"].get("colors", {}).get("from_css", [])
    img_colors    = report["visual_data"].get("colors", {}).get("from_images", [])
    fonts         = report["visual_data"].get("fonts", {}).get("from_css", [])

    # Color score bar color
    if overall >= 75:
        bar_color = "#22c55e"   # green
    elif overall >= 50:
        bar_color = "#f59e0b"   # amber
    else:
        bar_color = "#ef4444"   # red

    # Build color swatches
    color_swatches = ""
    for c in (css_colors[:8] + img_colors[:5]):
        color_swatches += f'<div class="swatch" style="background:{c}" title="{c}"></div>'

    # Build recommendations list
    rec_items = "".join(f"<li>{r}</li>" for r in recs)

    # Build keywords list
    kw_items = "".join(
        f'<span class="keyword">{k["word"]} ({k["count"]}x)</span>'
        for k in keywords
    )

    # Build fonts list
    font_items = "".join(f'<span class="keyword">{f}</span>' for f in fonts[:8])

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BrandAudit Report — {url}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #f8fafc;
            color: #1e293b;
            padding: 40px 20px;
        }}
        .container {{ max-width: 860px; margin: 0 auto; }}
        .header {{
            background: #0f172a;
            color: white;
            padding: 40px;
            border-radius: 16px;
            margin-bottom: 24px;
        }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; }}
        .header p  {{ color: #94a3b8; font-size: 14px; }}
        .score-big {{
            font-size: 72px;
            font-weight: 800;
            color: {bar_color};
            line-height: 1;
        }}
        .grade {{ font-size: 18px; color: #94a3b8; margin-top: 8px; }}
        .grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 24px;
        }}
        .card {{
            background: white;
            border-radius: 12px;
            padding: 28px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }}
        .card h2 {{
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #64748b;
            margin-bottom: 16px;
        }}
        .score-bar-wrap {{
            background: #f1f5f9;
            border-radius: 99px;
            height: 10px;
            margin-bottom: 8px;
        }}
        .score-bar {{
            height: 10px;
            border-radius: 99px;
            background: {bar_color};
        }}
        .score-label {{
            font-size: 32px;
            font-weight: 700;
            color: #0f172a;
        }}
        .swatches {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
        .swatch {{
            width: 36px; height: 36px;
            border-radius: 8px;
            border: 1px solid rgba(0,0,0,0.08);
        }}
        .keyword {{
            display: inline-block;
            background: #f1f5f9;
            border-radius: 6px;
            padding: 4px 10px;
            font-size: 13px;
            margin: 4px 4px 0 0;
        }}
        .rec-card {{
            background: white;
            border-radius: 12px;
            padding: 28px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
            margin-bottom: 24px;
        }}
        .rec-card h2 {{
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #64748b;
            margin-bottom: 16px;
        }}
        .rec-card ul {{ padding-left: 20px; }}
        .rec-card li {{ margin-bottom: 10px; line-height: 1.6; }}
        .footer {{
            text-align: center;
            color: #94a3b8;
            font-size: 13px;
            margin-top: 24px;
        }}
        .stat {{ margin-bottom: 12px; }}
        .stat-label {{ font-size: 13px; color: #64748b; }}
        .stat-value {{ font-size: 18px; font-weight: 600; }}
    </style>
</head>
<body>
<div class="container">

    <!-- Header -->
    <div class="header">
        <p>BrandAudit Report</p>
        <h1>{url}</h1>
        <p>Generated: {generated_at}</p>
        <br>
        <div class="score-big">{overall}</div>
        <div class="grade">{grade}</div>
    </div>

    <!-- Score Cards -->
    <div class="grid">
        <div class="card">
            <h2>Visual Score</h2>
            <div class="score-label">{visual_score} / 100</div>
            <div class="score-bar-wrap" style="margin-top:12px">
                <div class="score-bar" style="width:{visual_score}%"></div>
            </div>
        </div>
        <div class="card">
            <h2>Voice Score</h2>
            <div class="score-label">{voice_score} / 100</div>
            <div class="score-bar-wrap" style="margin-top:12px">
                <div class="score-bar" style="width:{voice_score}%"></div>
            </div>
        </div>
    </div>

    <!-- Visual Data -->
    <div class="grid">
        <div class="card">
            <h2>Brand Colors</h2>
            <div class="swatches">{color_swatches}</div>
        </div>
        <div class="card">
            <h2>Typography</h2>
            <div style="margin-top:4px">{font_items}</div>
        </div>
    </div>

    <!-- Voice Data -->
    <div class="grid">
        <div class="card">
            <h2>Brand Voice</h2>
            <div class="stat">
                <div class="stat-label">Dominant Tone</div>
                <div class="stat-value">{tone.capitalize()}</div>
            </div>
            <div class="stat">
                <div class="stat-label">Sentiment</div>
                <div class="stat-value">{sentiment}</div>
            </div>
            <div class="stat">
                <div class="stat-label">Reading Level</div>
                <div class="stat-value">{reading}</div>
            </div>
        </div>
        <div class="card">
            <h2>Top Keywords</h2>
            <div style="margin-top:4px">{kw_items}</div>
        </div>
    </div>

    <!-- Recommendations -->
    <div class="rec-card">
        <h2>Recommendations</h2>
        <ul>{rec_items}</ul>
    </div>

    <div class="footer">
        Generated by BrandAudit — open source Python library
    </div>

</div>
</body>
</html>"""

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[BrandAudit] HTML report saved: {filename}")
    return filename