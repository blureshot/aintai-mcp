from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from typing import Annotated
from pydantic import Field

ro = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
import re, statistics
from collections import Counter
from math import ceil

mcp = FastMCP("aintAI")
Text = Annotated[str, Field(min_length=1, max_length=500000)]


def sentences(text: str) -> list[list[str]]:
    parts = [
        re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", s.casefold())
        for s in re.split(r"[.!?。！？]+|\n\s*\n", text)
    ]
    if not any(parts):
        raise ValueError("Provide text containing words")
    return [p for p in parts if p]


def syllables(word: str) -> int:
    groups = len(re.findall("[aeiouy]+", word))
    silent = word.endswith("e") and not re.search("[^aeiouy]le$", word)
    return max(1, groups - int(silent))


@mcp.tool(annotations=ro)
def analyze_readability(text: Text) -> dict[str, float]:
    """Approximate English grade levels using vowel groups. Lengths in words and characters."""
    parts = sentences(text)
    words = [w for p in parts for w in p]
    counts = list(map(syllables, words))
    avg = len(words) / len(parts)
    return dict(
        flesch_kincaid_grade=0.39 * avg + 11.8 * statistics.mean(counts) - 15.59,
        gunning_fog=0.4 * (avg + 100 * sum(c >= 3 for c in counts) / len(words)),
        avg_sentence_length=avg,
        avg_word_length=statistics.mean(map(len, words)),
        words=len(words),
        sentences=len(parts),
    )


@mcp.tool(annotations=ro)
def analyze_burstiness(text: Text) -> dict[str, float]:
    """Population dispersion and normalized rhythm of sentence lengths in words."""
    lengths = list(map(len, sentences(text)))
    avg = statistics.mean(lengths)
    sd = statistics.pstdev(lengths)
    return dict(
        mean=avg,
        variance=statistics.pvariance(lengths),
        std_dev=sd,
        coefficient_of_variation=sd / avg,
        burstiness=(sd - avg) / (sd + avg),
        shortest=min(lengths),
        longest=max(lengths),
    )


@mcp.tool(annotations=ro)
def analyze_lexical_diversity(
    text: Text, n: Annotated[int, Field(ge=1, le=8)] = 3
) -> dict[str, float]:
    """Case folded words. Repetition counts occurrences beyond the first within a corpus of sentence-local n-grams."""
    parts = sentences(text)
    counts = Counter(w for p in parts for w in p)
    grams = Counter(tuple(p[i : i + n]) for p in parts for i in range(len(p) - n + 1))
    total = grams.total()
    return dict(
        type_token_ratio=len(counts) / counts.total(),
        hapax_legomena=sum(v == 1 for v in counts.values()),
        ngram_count=total,
        ngram_repetition_rate=(total - len(grams)) / total if total else 0,
    )


@mcp.tool(annotations=ro)
def estimate_llm_tokens(
    text: Text,
    context_window: Annotated[int, Field(gt=0)] = 8192,
    reserve: Annotated[int, Field(ge=0)] = 0,
    chars_per_token: Annotated[float, Field(ge=0.1, le=20)] = 4,
) -> dict[str, int | bool]:
    """Rough character heuristic for English. Reserve tokens for output and other messages."""
    tokens = ceil(len(text) / chars_per_token)
    remaining = context_window - reserve - tokens
    return dict(
        estimated_tokens=tokens,
        remaining=max(0, remaining),
        overflow=max(0, -remaining),
        fits=remaining >= 0,
    )


if __name__ == "__main__":
    mcp.run()
