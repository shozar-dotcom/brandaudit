# BrandAudit — test_voice.py
# Test Module 2: Tone of Voice Analyzer
# Author: Shaislamova
#
# HOW TO RUN:
#   Open terminal in the root BRANDAUDIT folder and run:
#   python tests/test_voice.py

import sys
import os

# This line lets Python find the brandaudit package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from brandaudit import voice


def test_website(url: str):
    print("\n" + "="*60)
    print(f"    BRANDAUDIT — Tone of Voice Analysis")
    print(f"   URL: {url}")
    print("="*60)

    result = voice.analyze(url)

    if "error" in result:
        print(f"\n Error: {result['error']}")
        return

    # ── TONE ────────────────────────────────────────────
    print(f"\n DOMINANT TONE:  {result['tone']['dominant'].upper()}")
    print("\n   Tone Scores:")
    for tone, score in result["tone"]["scores"].items():
        bar = "█" * int(score * 10)  # visual bar
        print(f"   {tone:<15} {score:>5}%  {bar}")

    # ── SENTIMENT ───────────────────────────────────────
    print(f"\n SENTIMENT:      {result['sentiment']['label']}")
    print(f"   Polarity:      {result['sentiment']['polarity']}  (-1 negative → +1 positive)")
    print(f"   Subjectivity:  {result['sentiment']['subjectivity']}  (0 factual → 1 opinionated)")

    # ── READING LEVEL ───────────────────────────────────
    print(f"\n READING LEVEL:  {result['reading_level']['label']}")
    print(f"   Score:         {result['reading_level']['score']} / 100")

    # ── KEYWORDS ────────────────────────────────────────
    print(f"\n TOP KEYWORDS:")
    for item in result["keywords"]:
        print(f"   {item['word']:<20} (used {item['count']}x)")

    print("\n" + "="*60)
    print(" ✅ Tone Analysis Complete!")
    print("="*60 + "\n")


if __name__ == "__main__":
    #  Change this URL to any website you want to audit!
    test_website("https://stripe.com")