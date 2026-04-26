# BrandAudit — voice.py
# Module 2: Tone of Voice Analyzer
# Author: Shaislamova

import requests
from bs4 import BeautifulSoup
from textblob import TextBlob
import re
from collections import Counter


# ─────────────────────────────────────────────
# MAIN FUNCTION — call this from outside
# ─────────────────────────────────────────────

def analyze(url: str) -> dict:
    """
    Analyze the tone of voice and messaging of a website.

    Args:
        url (str): The website URL to audit.

    Returns:
        dict: Tone, reading level, sentiment, and top keywords.

    Usage:
        from brandaudit import voice
        result = voice.analyze("https://nike.com")
        print(result["tone"])
        print(result["reading_level"])
    """
    print(f"🗣️  Analyzing tone: {url}")

    html = _fetch_page(url)
    if not html:
        return {"error": "Could not fetch page", "url": url}

    soup = BeautifulSoup(html, "html.parser")
    text = _extract_text(soup)

    if not text.strip():
        return {"error": "No text found on page", "url": url}

    tone          = _detect_tone(text)
    sentiment     = _detect_sentiment(text)
    reading_level = _detect_reading_level(text)
    keywords      = _extract_keywords(text)

    return {
        "url"          : url,
        "tone"         : tone,
        "sentiment"    : sentiment,
        "reading_level": reading_level,
        "keywords"     : keywords,
    }


# ─────────────────────────────────────────────
# STEP 1 — Fetch the webpage
# ─────────────────────────────────────────────

def _fetch_page(url: str) -> str | None:
    """Download the raw HTML of a webpage."""
    try:
        headers  = {"User-Agent": "Mozilla/5.0 (BrandAudit Bot)"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f" Error fetching page: {e}")
        return None


# ─────────────────────────────────────────────
# STEP 2 — Extract clean text from HTML
# ─────────────────────────────────────────────

def _extract_text(soup: BeautifulSoup) -> str:
    """Pull clean readable text from the page, removing nav/footer noise."""

    # Remove noisy tags
    for tag in soup(["script", "style", "nav", "footer",
                     "header", "aside", "form"]):
        tag.decompose()

    # Focus on content tags
    content_tags = soup.find_all(["p", "h1", "h2", "h3", "h4", "li", "span"])
    texts = [tag.get_text(separator=" ", strip=True) for tag in content_tags]

    full_text = " ".join(texts)

    # Clean extra whitespace
    full_text = re.sub(r'\s+', ' ', full_text).strip()

    return full_text


# ─────────────────────────────────────────────
# STEP 3 — Detect Tone
# ─────────────────────────────────────────────

# Tone keyword dictionary
TONE_KEYWORDS = {
    "bold"        : ["powerful", "unstoppable", "dominate", "fearless",
                     "win", "champion", "crush", "conquer", "elite", "best"],
    "playful"     : ["fun", "yay", "awesome", "cool", "amazing", "wow",
                     "love", "happy", "excited", "enjoy", "smile", "delight"],
    "formal"      : ["therefore", "hereby", "pursuant", "regarding",
                     "furthermore", "consequently", "shall", "wherein",
                     "accordance", "professional"],
    "inspirational": ["dream", "inspire", "believe", "possible", "change",
                      "impact", "future", "vision", "mission", "purpose",
                      "empower", "transform", "potential"],
    "friendly"    : ["you", "your", "we", "our", "together", "help",
                     "support", "easy", "simple", "welcome", "join", "share"],
}


def _detect_tone(text: str) -> dict:
    """
    Score the text against tone keyword lists.
    Returns the top tone and all scores.
    """
    text_lower  = text.lower()
    words       = re.findall(r'\b\w+\b', text_lower)
    word_count  = len(words)

    scores = {}
    for tone, keywords in TONE_KEYWORDS.items():
        matches      = sum(1 for word in words if word in keywords)
        # Score as percentage of total words (normalized)
        scores[tone] = round((matches / max(word_count, 1)) * 100, 2)

    # Find dominant tone
    dominant = max(scores, key=scores.get)

    return {
        "dominant": dominant,
        "scores"  : scores,
    }


# ─────────────────────────────────────────────
# STEP 4 — Detect Sentiment
# ─────────────────────────────────────────────

def _detect_sentiment(text: str) -> dict:
    """
    Use TextBlob to score overall sentiment.
    Polarity:     -1 (negative) to +1 (positive)
    Subjectivity:  0 (objective) to  1 (subjective/opinion)
    """
    blob      = TextBlob(text[:5000])  # limit to first 5000 chars for speed
    polarity  = round(blob.sentiment.polarity, 3)
    subjectivity = round(blob.sentiment.subjectivity, 3)

    # Human readable label
    if polarity > 0.2:
        label = "Positive"
    elif polarity < -0.2:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "label"      : label,
        "polarity"   : polarity,
        "subjectivity": subjectivity,
    }


# ─────────────────────────────────────────────
# STEP 5 — Detect Reading Level
# ─────────────────────────────────────────────

def _detect_reading_level(text: str) -> dict:
    """
    Estimate reading level using Flesch Reading Ease formula.

    Score:
        90-100 = Very Easy (children)
        60-90  = Easy to Medium (general public)
        30-60  = Difficult (college level)
        0-30   = Very Difficult (academic/legal)
    """
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 0]
    words     = re.findall(r'\b\w+\b', text)
    syllables = sum(_count_syllables(word) for word in words)

    num_sentences = max(len(sentences), 1)
    num_words     = max(len(words), 1)

    # Flesch Reading Ease formula
    score = 206.835 \
            - 1.015  * (num_words / num_sentences) \
            - 84.6   * (syllables / num_words)
    score = round(max(0, min(100, score)), 1)

    # Human readable label
    if score >= 90:
        label = "Very Easy"
    elif score >= 70:
        label = "Easy"
    elif score >= 50:
        label = "Medium"
    elif score >= 30:
        label = "Difficult"
    else:
        label = "Very Difficult"

    return {
        "score": score,
        "label": label,
    }


def _count_syllables(word: str) -> int:
    """Roughly count syllables in a word."""
    word    = word.lower()
    vowels  = "aeiouy"
    count   = 0
    prev_vowel = False
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    # Every word has at least 1 syllable
    return max(1, count)


# ─────────────────────────────────────────────
# STEP 6 — Extract Top Keywords
# ─────────────────────────────────────────────

# Common words to ignore (stop words)
STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "by", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "may", "might", "this",
    "that", "these", "those", "it", "its", "we", "you", "your",
    "our", "their", "from", "as", "up", "out", "if", "about",
    "into", "than", "then", "so", "no", "not", "all", "more",
}


def _extract_keywords(text: str, top_n: int = 10) -> list:
    """Extract the most frequently used meaningful words."""
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())  # 4+ letter words only
    filtered = [w for w in words if w not in STOP_WORDS]
    most_common = Counter(filtered).most_common(top_n)
    return [{"word": word, "count": count} for word, count in most_common]