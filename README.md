# aintAI Text Analysis MCP

Measure readability, sentence rhythm, lexical diversity and context usage locally.

[aintAI](https://aintai.io/) | MIT | No API key required.


## Run with Docker

Configure your MCP client for stdio. The container runs offline and reads JSON-RPC on stdin.

```json
{"mcpServers":{"aintai-mcp":{"command":"docker","args":["run","--rm","-i","--network=none","ghcr.io/blureshot/aintai-mcp:1.0.0"]}}}
```

From source use Python 3.12 and uv. Start with `uv run --locked server.py`. Run the protocol tests with `uv run --locked check.py`.

## Read-only tools

* `analyze_readability` estimates Flesch-Kincaid grade and Gunning Fog. Syllables use English vowel groups and a silent e heuristic. Fog counts all words with at least three syllables.
* `analyze_burstiness` measures sentence length variance and rhythm. The burstiness index is (standard deviation minus mean) divided by their sum.
* `analyze_lexical_diversity` reports unique word share, words used once and the fraction of repeated n-grams. Set `n` from 1 to 8. No available n-grams gives a rate of zero.
* `estimate_llm_tokens` divides character count by `chars_per_token` (default 4). Set `context_window` and `reserve` in tokens. Verify near-limit prompts with your model's tokenizer.

Pass `{"text":"Go! Go home now."}` to any tool. Text is limited to 500000 characters. Sentence boundaries use terminal punctuation and blank lines. Abbreviations can skew results. These metrics cannot establish authorship.
