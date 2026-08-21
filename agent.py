"""Multi-tool agentic loop driven by stop_reason, per the Messages API lifecycle."""

import logging
import os

from anthropic import Anthropic

from tools import TOOLS, TOOL_FUNCTIONS

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("agent")

MODEL = "claude-sonnet-4-5"
MAX_ITERATIONS = 20  # Safety cap only — stop_reason drives normal termination.


def run_agent(user_prompt: str) -> str:
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    messages = [{"role": "user", "content": user_prompt}]

    for iteration in range(1, MAX_ITERATIONS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                log.info("iteration %d: calling %s(%s)", iteration, block.name, block.input)
                fn = TOOL_FUNCTIONS[block.name]
                result = fn(**block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

            messages.append({"role": "user", "content": tool_results})
            continue

        if response.stop_reason == "end_turn":
            final_text = "".join(
                block.text for block in response.content if block.type == "text"
            )
            log.info("done after %d iteration(s)", iteration)
            return final_text

        # Any other stop_reason (max_tokens, stop_sequence, etc.) — surface as-is.
        log.warning("unhandled stop_reason=%s, returning partial content", response.stop_reason)
        return "".join(block.text for block in response.content if block.type == "text")

    log.warning("hit MAX_ITERATIONS=%d safety cap without end_turn — aborting", MAX_ITERATIONS)
    return "Agent stopped: exceeded safety iteration cap without completing the task."


if __name__ == "__main__":
    prompt = "Search for the population of India, then divide that number by 1000. What's the result?"
    print(run_agent(prompt))
