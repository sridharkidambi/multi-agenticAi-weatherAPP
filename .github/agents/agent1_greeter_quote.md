# Agent 1 — Greeter & Quote

Takes a username and location, prints a motivational quote of the day, then passes the location to Agent 2.

---

## Dependencies

```bash
pip install anthropic python-dotenv
```

---

## Environment Setup

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=your_api_key_here
```

---

## File: `agent1.py`

```python
import os
import json
from datetime import date
from dotenv import load_dotenv

load_dotenv()

QUOTES = [
    {"text": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
    {"text": "Life is what happens when you're busy making other plans.", "author": "John Lennon"},
    {"text": "In the middle of every difficulty lies opportunity.", "author": "Albert Einstein"},
    {"text": "It does not matter how slowly you go as long as you do not stop.", "author": "Confucius"},
    {"text": "Strive not to be a success, but rather to be of value.", "author": "Albert Einstein"},
    {"text": "The journey of a thousand miles begins with one step.", "author": "Lao Tzu"},
    {"text": "You miss 100% of the shots you don't take.", "author": "Wayne Gretzky"},
    {"text": "Whether you think you can or you think you can't, you're right.", "author": "Henry Ford"},
]


def run(username: str, location: str) -> dict:
    """
    Agent 1: Greet the user, show a quote of the day,
    and return the location payload for Agent 2.

    Args:
        username: The user's name (e.g. "Arjun")
        location: The user's city (e.g. "Chennai")

    Returns:
        dict with keys: username, location, quote
    """
    today = date.today()
    quote = QUOTES[today.day % len(QUOTES)]

    print("=" * 50)
    print(f"  👋  Hello, {username}!")
    print("=" * 50)
    print(f"\n📅  Quote of the Day ({today.strftime('%B %d, %Y')}):\n")
    print(f'  "{quote["text"]}"')
    print(f'      — {quote["author"]}')
    print(f"\n📍  Location detected: {location}")
    print("  → Passing to Agent 2 for weather lookup...\n")

    payload = {
        "username": username,
        "location": location,
        "quote": quote,
    }

    return payload


if __name__ == "__main__":
    # Standalone test
    result = run(username="Arjun", location="Chennai")
    print("\n[Agent 1 Output Payload]")
    print(json.dumps(result, indent=2))
```

---

## How It Works

1. Accepts `username` and `location` as inputs.
2. Picks today's quote deterministically using `date.today().day % len(QUOTES)` — same quote all day, different each day.
3. Prints a formatted greeting and quote to stdout.
4. Returns a `dict` payload passed directly to Agent 2.

---

## Output Example

```
==================================================
  👋  Hello, Arjun!
==================================================

📅  Quote of the Day (June 20, 2025):

  "The journey of a thousand miles begins with one step."
      — Lao Tzu

📍  Location detected: Chennai
  → Passing to Agent 2 for weather lookup...
```

---

## Payload Passed to Agent 2 agent2_weather_fetcher.md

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
