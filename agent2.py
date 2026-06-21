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
    text = re.sub(r"```(?:json)?", "", text).strip()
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

    result = {**payload, "weather": weather}
    return result


if __name__ == "__main__":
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