# BrandAudit — test_report.py
# Test Module 4: Brand Scoring & Report Generator
# Author: Shaislamova
#
# HOW TO RUN:
#   Open terminal in the root BRANDAUDIT folder and run:
#   python tests/test_report.py

import sys
import os

# This line lets Python find the brandaudit package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from brandaudit import visual, voice, report


def test_report(url: str):
    print("\n" + "="*60)
    print(f"  [BrandAudit] Full Brand Audit")
    print(f"  URL: {url}")
    print("="*60)

    # Step 1 — Run visual analysis
    print("\n[1/3] Running visual analysis...")
    visual_result = visual.analyze(url)

    # Step 2 — Run voice analysis
    print("[2/3] Running voice analysis...")
    voice_result = voice.analyze(url)

    # Step 3 — Generate report
    print("[3/3] Generating report...")
    full_report = report.generate(visual_result, voice_result)

    # Print summary to terminal
    print("\n" + "="*60)
    print("  BRAND AUDIT RESULTS")
    print("="*60)

    scores = full_report["scores"]
    print(f"\n  Visual Score  : {scores['visual']} / 100")
    print(f"  Voice Score   : {scores['voice']} / 100")
    print(f"  Overall Score : {scores['overall']} / 100")
    print(f"  Grade         : {full_report['grade']}")

    print("\n  RECOMMENDATIONS:")
    for i, rec in enumerate(full_report["recommendations"], 1):
        print(f"  {i}. {rec}")

    # Export reports
    print("\n" + "="*60)
    report.export_json(full_report, "brandaudit_report.json")
    report.export_html(full_report, "brandaudit_report.html")

    print("\n  [DONE] Open brandaudit_report.html in your browser!")
    print("="*60 + "\n")


if __name__ == "__main__":
    # Change this URL to any website you want to audit!
    test_report("https://stripe.com")