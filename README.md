# Multi-Tool Agent Loop

A minimal agentic loop against the Claude Messages API, driven entirely by
`stop_reason` — no content-type sniffing, no natural-language parsing.

## What it does

Two tools are registered: `calculator` (real arithmetic eval) and
`web_search` (mock lookup over a small fact table). The loop:

1. Calls `client.messages.create()`.
2. If `stop_reason == "tool_use"` — executes every `tool_use` block, appends
   the assistant turn plus a `user` turn containing `tool_result` blocks, and
   loops again.
3. If `stop_reason == "end_turn"` — extracts the text blocks and returns.
4. A `MAX_ITERATIONS = 20` cap exists only as a safety fallback; it logs a
   warning if hit and is never expected to trigger in normal operation.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
python agent.py
```

Sample run (search → calculate → end_turn, 3 iterations):

```
iteration 1: calling web_search({'query': 'population of India'})
iteration 2: calling calculator({'expression': '1441000000 / 1000'})
done after 3 iteration(s)
The result is **1,441,000** (or 1.441 million)...
```

## Files

- `tools.py` — tool JSON Schema definitions + implementations
- `agent.py` — the loop itself

## Architecture

![Architecture](architecture.png)
