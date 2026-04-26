# BrandAudit — test_visual.py
# Test Module 1: Color Extractor + Font Detector
# Author: Shaislamova
#
# HOW TO RUN:
#   Open terminal in the root BRANDAUDIT folder and run:
#   python tests/test_visual.py

import sys
import os

# This line lets Python find the brandaudit package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from brandaudit import visual


def test_website(url: str):
    print("\n" + "="*60)
    print(f"  🔍 BRANDAUDIT — Visual Analysis")
    print(f"  🌐 URL: {url}")
    print("="*60)

    result = visual.analyze(url)

    if "error" in result:
        print(f"\n❌ Error: {result['error']}")
        return

    # ── COLORS ──────────────────────────────────────────
    print("\n🎨 COLORS FROM CSS:")
    css_colors = result["colors"]["from_css"]
    if css_colors:
        for color in css_colors[:10]:
            print(f"   {color}")
    else:
        print("   No CSS colors found")

    print("\n🖼️  COLORS FROM IMAGES:")
    img_colors = result["colors"]["from_images"]
    if img_colors:
        for color in img_colors:
            print(f"   {color}")
    else:
        print("   No image colors found")

    # ── FONTS ───────────────────────────────────────────
    print("\n🔤 FONTS FROM CSS:")
    css_fonts = result["fonts"]["from_css"]
    if css_fonts:
        for font in css_fonts:
            print(f"   {font}")
    else:
        print("   No CSS fonts found")

    print("\n✨ GOOGLE FONTS:")
    google_fonts = result["fonts"]["from_google_fonts"]
    if google_fonts:
        for font in google_fonts:
            print(f"   {font}")
    else:
        print("   No Google Fonts detected")

    print("\n" + "="*60)
    print("  ✅ Analysis Complete!")
    print("="*60 + "\n")


if __name__ == "__main__":
    # 🔧 Change this URL to any website you want to audit!
    test_website("https://stripe.com")