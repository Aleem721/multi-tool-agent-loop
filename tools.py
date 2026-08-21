"""Tool implementations and their JSON Schema definitions for the agent loop."""

TOOLS = [
    {
        "name": "calculator",
        "description": "Evaluate a basic arithmetic expression (+, -, *, /, parentheses) and return the numeric result.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Arithmetic expression to evaluate, e.g. '12 * (4 + 1)'",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "web_search",
        "description": "Search the web for a query and return a short list of mock results with relevant facts.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query string",
                }
            },
            "required": ["query"],
        },
    },
]

# Mock knowledge base so web_search returns deterministic, testable facts.
_MOCK_FACTS = {
    "population of india": "India's population is approximately 1,441,000,000 (1.441 billion) as of 2025.",
    "population of china": "China's population is approximately 1,411,000,000 (1.411 billion) as of 2025.",
    "speed of light": "The speed of light in a vacuum is 299,792,458 meters per second.",
    "boiling point of water": "Water boils at 100 degrees Celsius (212 Fahrenheit) at sea level.",
}


def calculator(expression: str) -> str:
    """Safely evaluate a purely arithmetic expression."""
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return f"Error: expression contains disallowed characters: {expression!r}"
    try:
        result = eval(expression, {"__builtins__": {}}, {})
    except Exception as exc:
        return f"Error evaluating expression: {exc}"
    return str(result)


def web_search(query: str) -> str:
    """Return a mock search result for the given query."""
    key = query.strip().lower()
    for fact_key, fact in _MOCK_FACTS.items():
        if fact_key in key or key in fact_key:
            return fact
    return f"No mock results found for '{query}'. (Try: population of india, speed of light, boiling point of water)"


TOOL_FUNCTIONS = {
    "calculator": calculator,
    "web_search": web_search,
}
