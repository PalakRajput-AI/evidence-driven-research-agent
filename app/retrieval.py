"""Split web pages into passages and find the ones relevant to a query."""

import math
import re
from collections import Counter

PASSAGE_SIZE = 600  # characters

STOPWORDS = set(
    "a an and are as at be by can for from has have in is it its of on or "
    "that the their these this to was were which will with".split()
)


def clean_text(text):
    """Remove images, link addresses and extra spaces from page text."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[#*_>|`]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def split_into_passages(source_results):
    """Return a list of passages, each remembering where it came from."""
    passages = []

    for source in source_results:

        text = clean_text(
            source.get("raw_content") or source.get("content") or ""
        )

        chunk = ""

        for sentence in re.split(r"(?<=[.!?])\s+", text):

            sentence = sentence[:PASSAGE_SIZE]

            if chunk and len(chunk) + len(sentence) > PASSAGE_SIZE:
                passages.append(_passage(len(passages), chunk, source))
                chunk = ""

            chunk = f"{chunk} {sentence}".strip()

        if len(chunk) > 40:
            passages.append(_passage(len(passages), chunk, source))

    return passages


def _passage(number, text, source):
    return {
        "id": f"P{number + 1}",
        "text": text,
        "title": source.get("title", ""),
        "url": source.get("url", "")
    }


def _words(text):
    return [
        word for word in re.findall(r"[a-z0-9]+", text.lower())
        if word not in STOPWORDS
    ]


def top_passages(query, passages, limit=3):
    """Rank passages against the query using BM25 keyword scoring."""
    if not passages:
        return []

    documents = [Counter(_words(p["text"])) for p in passages]
    average = sum(sum(d.values()) for d in documents) / len(documents) or 1
    frequency = Counter(word for d in documents for word in d)
    query_words = set(_words(query))

    def score(document):
        length = sum(document.values())
        total = 0.0

        for word in query_words:
            count = document[word]
            if count:
                rarity = math.log(
                    1 + (len(documents) - frequency[word] + 0.5)
                    / (frequency[word] + 0.5)
                )
                total += rarity * count * 2.5 / (
                    count + 1.5 * (0.25 + 0.75 * length / average)
                )

        return total

    ranked = sorted(
        zip(passages, documents), key=lambda pair: score(pair[1]), reverse=True
    )

    return [p for p, d in ranked[:limit] if score(d) > 0]