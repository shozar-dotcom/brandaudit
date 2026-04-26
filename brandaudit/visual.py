# BrandAudit — visual.py
# Module 1: Color Extractor + Font Detector
# Author: Shaislamova

import requests
from bs4 import BeautifulSoup
from PIL import Image
from colorthief import ColorThief
import io
import re


# ─────────────────────────────────────────────
# MAIN FUNCTION — call this from outside
# ─────────────────────────────────────────────

def analyze(url: str) -> dict:
    """
    Analyze the visual brand identity of a website.

    Args:
        url (str): The website URL to audit.

    Returns:
        dict: Contains 'colors' and 'fonts' found on the page.

    Usage:
        from brandaudit import visual
        result = visual.analyze("https://nike.com")
        print(result["colors"])
        print(result["fonts"])
    """
    print(f"🔍 Analyzing: {url}")

    html = _fetch_page(url)
    if not html:
        return {"error": "Could not fetch page", "url": url}

    soup = BeautifulSoup(html, "html.parser")

    colors = _extract_colors(soup, url)
    fonts  = _extract_fonts(soup, url)

    return {
        "url"    : url,
        "colors" : colors,
        "fonts"  : fonts,
    }


# ─────────────────────────────────────────────
# STEP 1 — Fetch the webpage
# ─────────────────────────────────────────────

def _fetch_page(url: str) -> str | None:
    """Download the raw HTML of a webpage."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (BrandAudit Bot)"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"❌ Error fetching page: {e}")
        return None


# ─────────────────────────────────────────────
# STEP 2 — Extract Colors
# ─────────────────────────────────────────────

def _extract_colors(soup: BeautifulSoup, base_url: str) -> dict:
    """
    Extract brand colors from:
    1. CSS color declarations (hex, rgb, rgba)
    2. Dominant colors from images on the page
    """
    css_colors    = _get_css_colors(soup, base_url)
    image_colors  = _get_image_colors(soup, base_url)

    return {
        "from_css"    : css_colors[:10],    # top 10 CSS colors
        "from_images" : image_colors[:5],   # top 5 image colors
    }


def _get_css_colors(soup: BeautifulSoup, base_url: str) -> list:
    """Find all color hex codes and rgb values in CSS."""
    colors = set()

    # Pattern to match hex colors (#fff, #ffffff)
    hex_pattern  = r'#(?:[0-9a-fA-F]{3}){1,2}\b'
    # Pattern to match rgb/rgba colors
    rgb_pattern  = r'rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\s*,\s*[\d.]+)?\s*\)'

    # Search inline <style> tags
    for style_tag in soup.find_all("style"):
        text = style_tag.get_text()
        colors.update(re.findall(hex_pattern, text))
        colors.update(re.findall(rgb_pattern, text))

    # Search inline style attributes on elements
    for tag in soup.find_all(style=True):
        style_val = tag["style"]
        colors.update(re.findall(hex_pattern, style_val))
        colors.update(re.findall(rgb_pattern, style_val))

    # Fetch and search external CSS files
    for link in soup.find_all("link", rel="stylesheet"):
        href = link.get("href", "")
        css_url = _resolve_url(href, base_url)
        if css_url:
            try:
                headers  = {"User-Agent": "Mozilla/5.0"}
                response = requests.get(css_url, headers=headers, timeout=5)
                css_text = response.text
                colors.update(re.findall(hex_pattern, css_text))
                colors.update(re.findall(rgb_pattern, css_text))
            except Exception:
                pass  # skip if CSS file can't be fetched

    return list(colors)


def _get_image_colors(soup: BeautifulSoup, base_url: str) -> list:
    """Download images and extract their dominant colors."""
    dominant_colors = []
    images = soup.find_all("img")[:5]  # limit to first 5 images

    for img in images:
        src = img.get("src", "")
        img_url = _resolve_url(src, base_url)
        if not img_url:
            continue
        try:
            headers  = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(img_url, headers=headers, timeout=5)
            img_data = Image.open(io.BytesIO(response.content)).convert("RGB")

            # Save to buffer for ColorThief
            buffer = io.BytesIO()
            img_data.save(buffer, format="PNG")
            buffer.seek(0)

            ct    = ColorThief(buffer)
            color = ct.get_color(quality=1)          # dominant color as (R, G, B)
            hex_color = '#{:02x}{:02x}{:02x}'.format(*color)
            dominant_colors.append(hex_color)
        except Exception:
            pass  # skip broken images

    return dominant_colors


# ─────────────────────────────────────────────
# STEP 3 — Extract Fonts
# ─────────────────────────────────────────────

def _extract_fonts(soup: BeautifulSoup, base_url: str) -> dict:
    """
    Extract fonts from:
    1. CSS font-family declarations
    2. Google Fonts import links
    """
    css_fonts    = _get_css_fonts(soup, base_url)
    google_fonts = _get_google_fonts(soup)

    return {
        "from_css"         : list(set(css_fonts))[:10],
        "from_google_fonts": google_fonts,
    }


def _get_css_fonts(soup: BeautifulSoup, base_url: str) -> list:
    """Find all font-family declarations in CSS."""
    fonts = []
    font_pattern = r'font-family\s*:\s*([^;}{]+)'

    # Check inline <style> tags
    for style_tag in soup.find_all("style"):
        matches = re.findall(font_pattern, style_tag.get_text(), re.IGNORECASE)
        for match in matches:
            cleaned = _clean_font_name(match)
            if cleaned:
                fonts.extend(cleaned)

    # Check inline style attributes
    for tag in soup.find_all(style=True):
        matches = re.findall(font_pattern, tag["style"], re.IGNORECASE)
        for match in matches:
            cleaned = _clean_font_name(match)
            if cleaned:
                fonts.extend(cleaned)

    # Check external CSS files
    for link in soup.find_all("link", rel="stylesheet"):
        href = link.get("href", "")
        if "fonts.googleapis.com" in href:
            continue  # handled separately by _get_google_fonts
        css_url = _resolve_url(href, base_url)
        if css_url:
            try:
                headers  = {"User-Agent": "Mozilla/5.0"}
                response = requests.get(css_url, headers=headers, timeout=5)
                matches  = re.findall(font_pattern, response.text, re.IGNORECASE)
                for match in matches:
                    cleaned = _clean_font_name(match)
                    if cleaned:
                        fonts.extend(cleaned)
            except Exception:
                pass

    return fonts


def _get_google_fonts(soup: BeautifulSoup) -> list:
    """Detect Google Fonts loaded via <link> tags."""
    google_fonts = []

    for link in soup.find_all("link"):
        href = link.get("href", "")
        if "fonts.googleapis.com" in href:
            # Extract font names from URL like ?family=Roboto|Open+Sans
            families = re.findall(r'family=([^&"]+)', href)
            for family in families:
                # Clean up URL encoding and separators
                names = re.split(r'[|,]', family)
                for name in names:
                    clean = name.split(":")[0].replace("+", " ").strip()
                    if clean:
                        google_fonts.append(clean)

    return list(set(google_fonts))


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _resolve_url(href: str, base_url: str) -> str | None:
    """Turn a relative URL into an absolute URL."""
    if not href:
        return None
    if href.startswith("http"):
        return href
    if href.startswith("//"):
        return "https:" + href
    if href.startswith("/"):
        # Get base domain
        from urllib.parse import urlparse
        parsed = urlparse(base_url)
        return f"{parsed.scheme}://{parsed.netloc}{href}"
    return None


def _clean_font_name(raw: str) -> list:
    """Clean raw font-family CSS value into a list of font names."""
    # Split by comma (CSS allows multiple fallback fonts)
    parts = raw.split(",")
    cleaned = []
    for part in parts:
        # Remove quotes and extra whitespace
        name = part.strip().strip("'\"")
        # Skip generic names
        if name.lower() not in ["serif", "sans-serif", "monospace",
                                 "cursive", "fantasy", "inherit",
                                 "initial", "unset", ""]:
            cleaned.append(name)
    return cleaned