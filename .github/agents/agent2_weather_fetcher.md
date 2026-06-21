# Agent 2 — Weather Fetcher

Receives the location from Agent 1, calls the Anthropic API with web search enabled to fetch live weather data, and returns structured JSON for Agent 3.

---
## Payload from Agent 1

```json
{
  "username": "Arjun",
  "location": "Chennai",
  "quote": {
    "text": "The journey of a thousand miles begins with one step.",
    "author": "Lao Tzu"
  }
}
```

---

## Dependencies

```bash
pip install anthropic python-dotenv
```

---

## Environment Setup

Ensure `.env` exists in the project root:

```env
ANTHROPIC_API_KEY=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
```

---

## File: `agent2.py`

```python
import os
import json
import re
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()

SYSTEM_PROMPT = """You are a weather data agent. When given a city name, use the web_search tool 
to find the current real-time weather for that city.

After searching, respond ONLY with a valid JSON object — no markdown fences, no explanation, 
no preamble. The JSON must contain exactly these fields:

{
  "city": "<city name>",
  "country": "<country name>",
  "temperature_c": <number>,
  "feels_like_c": <number>,
  "humidity_pct": <number>,
  "wind_kmh": <number>,
  "precipitation_mm": <number>,
  "condition": "<weather description>",
  "uv_index": <number or null>,
  "visibility_km": <number or null>,
  "timestamp": "<ISO 8601 datetime string or readable date>"
}

Use real current data from your web search. Return ONLY the JSON object, nothing else."""


def extract_json(text: str) -> dict:
    """Extract JSON object from model response text."""
    text = text.strip()
    # Strip markdown code fences if present
    text = re.sub(r"```(?:json)?", "", text).strip()
    # Find the first {...} block
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError(f"No JSON object found in response:\n{text[:300]}")
    return json.loads(match.group())


def run(payload: dict) -> dict:
    """
    Agent 2: Use Claude + web search to fetch live weather for the given location.

    Args:
        payload: dict from Agent 1 containing 'location', 'username', 'quote'

    Returns:
        dict with all Agent 1 fields plus 'weather' (structured weather JSON)
    """
    location = payload["location"]
    print(f"[Agent 2] 🌤  Fetching weather for: {location}")
    print("          Calling Claude with web search...\n")

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        tools=[{"type": "web_search_20250305", "name": "web_search"}],
        messages=[
            {"role": "user", "content": f"Get the current weather for: {location}"}
        ],
    )

    # Collect all text blocks from the response
    raw_text = ""
    for block in response.content:
        if block.type == "text":
            raw_text += block.text

    if not raw_text.strip():
        raise ValueError(
            "Agent 2 received no text response from Claude. "
            "The model may have only used tool calls without returning JSON."
        )

    weather = extract_json(raw_text)

    print("[Agent 2] ✅  Weather data received:")
    print(json.dumps(weather, indent=2))
    print("\n  → Passing JSON to Agent 3 for HTML rendering...\n")

    # Merge with upstream payload
    result = {**payload, "weather": weather}
    return result


if __name__ == "__main__":
    # Standalone test — simulates payload from Agent 1
    test_payload = {
        "username": "Arjun",
        "location": "Chennai",
        "quote": {
            "text": "The journey of a thousand miles begins with one step.",
            "author": "Lao Tzu",
        },
    }
    result = run(test_payload)
    print("\n[Agent 2 Output Payload]")
    print(json.dumps(result, indent=2))
```

---

## How It Works

1. Receives the payload dict from Agent 1 (contains `username`, `location`, `quote`).
2. Calls `claude-sonnet-4-6` with the `web_search_20250305` tool enabled.
3. The model searches the web for current weather and returns a JSON-only response.
4. Parses the JSON robustly (strips code fences, finds the `{}` block).
5. Merges the weather data into the upstream payload and passes it to Agent 3.

---

## Weather JSON Schema

```json
{
  "city": "Chennai",
  "country": "India",
  "temperature_c": 34,
  "feels_like_c": 40,
  "humidity_pct": 72,
  "wind_kmh": 18,
  "precipitation_mm": 0,
  "condition": "Partly cloudy",
  "uv_index": 9,
  "visibility_km": 10,
  "timestamp": "2025-06-20T14:00:00+05:30"
}
```

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| API key missing | `anthropic.AuthenticationError` raised |
| City not found | Claude returns best-guess or flags unknown city in JSON |
| No JSON in response | `ValueError` with raw response preview |
| Malformed JSON | `json.JSONDecodeError` with context |

---

## Notes

- Uses `web_search_20250305` tool — requires an Anthropic API key with web search access.
- The model is instructed to return **only JSON** to keep parsing deterministic.
- The `extract_json` helper is defensive: strips fences and uses regex to find the JSON block.
