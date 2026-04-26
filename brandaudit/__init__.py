# BrandAudit — Python Brand Consistency Audit Library
# Author: You!
# Version: 0.1.0

__version__ = "0.1.0"
__author__ = "Shaislamova"

from . import visual
from . import voice
# from . import social   # uncomment when ready
from . import report


def audit(url: str):
    """
    Main entry point for BrandAudit.
    Input a URL and get a full brand audit back.

    Usage:
        import brandaudit
        report = brandaudit.audit("https://nike.com")
        print(report)
    """
    results = {}
    results["visual"] = visual.analyze(url)
    results["voice"] = voice.analyze(url)
    # results["social"] = social.analyze(url)   # coming soon
    return results