"""Project-wide settings. Everything tunable lives here, not scattered through the code."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPTS_DIR = ROOT / "prompts"
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
KB_DIR = ROOT / "kb"
CACHE_DIR = ROOT / ".cache"  # model downloads and embeddings (gitignored)

# Day-to-day model under test, the comparison model, and the fixed judge.
DEFAULT_MODEL = "claude-haiku-5-5"
COMPARISON_MODEL = "claude-opus-5-5"
JUDGE_MODEL = "claude-sonnet-5-5"

DEFAULT_TRIAGE_PROMPT = "v3"
DEFAULT_JUDGE_PROMPT = "v3"  # validated against hand labels: results/agreement-judge-v3.md
# Retrieval configuration for phase 2, chosen on the golden set before looking at holdout
# (SPEC-retrieval.md, results). Scores: results/retrieval/.
DEFAULT_RETRIEVER = "fixed/hybrid-multi/rerank"

# USD per million tokens (input, output). Used for the cost numbers in traces and reports.
# Source: Anthropic pricing, November 2026. Haiku's price is for prompts under 100K tokens,
# which is always true here.
PRICES_PER_MTOK: dict[str, tuple[float, float]] = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}


# Prompt caching (phase 2's whole-KB arm). A cache write costs 1.25x the input price (5-minute
# TTL); a cache read costs this much per million tokens: 0.1x for Haiku, 0.05x for Sonnet 5.5
# and Opus 5.5. Source: Anthropic prompt caching docs, November 2026.
CACHE_WRITE_FACTOR = 1.25
CACHE_READ_PER_MTOK: dict[str, float] = {
    "claude-haiku-5-5": 0.01,
    "claude-sonnet-5-5": 0.10,
    "claude-opus-5-5": 0.20,
}


def cost_usd(
    model: str,
    input_tokens: int,
    output_tokens: int,
    cache_write_tokens: int = 0,
    cache_read_tokens: int = 0,
) -> float | None:
    """Cost of one request, or None if the model isn't in the price table.

    `input_tokens` is the uncached input only, as the API reports it: cached tokens are
    counted separately and priced as cache writes or reads.
    """
    prices = PRICES_PER_MTOK.get(model)
    if prices is None:
        return None
    return (
        input_tokens * prices[0]
        + cache_write_tokens * prices[0] * CACHE_WRITE_FACTOR
        + cache_read_tokens * CACHE_READ_PER_MTOK.get(model, prices[0])
        + output_tokens * prices[1]
    ) / 1_000_000
