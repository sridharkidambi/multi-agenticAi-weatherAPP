# Multi-Agent Weather Pipeline

A three-agent pipeline built with Python and the Anthropic API.

```
Agent 1 (Greeter & Quote)
    ↓ username + location + quote
Agent 2 (Weather Fetcher — Claude + web search)
    ↓ + weather JSON
Agent 3 (HTML Updater)
    ↓
weather_output.html
```

---

## Project Structure

```
weather-pipeline/
├── .env                    # ANTHROPIC_API_KEY=...
├── README.md               # this file
├── main.py                 # orchestrator — runs all 3 agents in sequence
├── agent1.py               # Greeter & Quote
├── agent2.py               # Weather Fetcher (Claude + web search)
└── agent3.py               # HTML Updater (writes static HTML file)
```

---

## Setup

### 1. Clone / create the project folder

```bash
mkdir weather-pipeline && cd weather-pipeline
```

### 2. Install dependencies

```bash
pip install anthropic python-dotenv
```

### 3. Create `.env`

```bash
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

Get your API key from: https://console.anthropic.com/settings/keys

### 4. Copy agent files

Copy `agent1.py`, `agent2.py`, `agent3.py` (from their respective `.md` files above) into the project folder.

---

## Orchestrator: `main.py`

```python
import sys
import webbrowser
from agent1 import run as agent1
from agent2 import run as agent2
from agent3 import run as agent3


def main():
    # --- Collect inputs ---
    if len(sys.argv) == 3:
        username = sys.argv[1]
        location = sys.argv[2]
    else:
        print("Multi-Agent Weather Pipeline")
        print("=" * 40)
        username = input("Enter your name:  ").strip()
        location = input("Enter your city:  ").strip()
        if not username or not location:
            print("Name and city are required.")
            sys.exit(1)

    print()

    # --- Agent 1: Greet + Quote ---
    payload = agent1(username=username, location=location)

    # --- Agent 2: Fetch live weather via Claude ---
    payload = agent2(payload)

    # --- Agent 3: Render static HTML ---
    html_path = agent3(payload, output_path="weather_output.html")

    # --- Done ---
    print("=" * 50)
    print("  ✅  Pipeline complete!")
    print(f"  📄  Output: {html_path}")
    print("=" * 50)

    # Auto-open in default browser
    open_browser = input("\nOpen weather page in browser? [Y/n]: ").strip().lower()
    if open_browser != "n":
        webbrowser.open(f"file://{html_path}")


if __name__ == "__main__":
    main()
```

---

## Run the Pipeline

### Interactive mode

```bash
python main.py
```

### Command-line mode

```bash
python main.py "Arjun" "Chennai"
python main.py "Sara" "Mumbai"
python main.py "Ravi" "Bangalore"
```

---

## Run Individual Agents

Each agent file can also be run standalone for testing:

```bash
python agent1.py    # tests Agent 1 with hardcoded inputs
python agent2.py    # tests Agent 2 with a dummy payload
python agent3.py    # tests Agent 3 with a dummy weather payload
```

---

## Example Terminal Output

```
Multi-Agent Weather Pipeline
========================================
Enter your name:  Arjun
Enter your city:  Chennai

==================================================
  👋  Hello, Arjun!
==================================================

📅  Quote of the Day (June 20, 2025) :

  "The journey of a thousand miles begins with one step."
      — Lao Tzu

📍  Location detected: Chennai
  → Passing to Agent 2 for weather lookup...

[Agent 2] 🌤  Fetching weather for: Chennai
          Calling Claude with web search...

[Agent 2] ✅  Weather data received:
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

  → Passing JSON to Agent 3 for HTML rendering...

[Agent 3] 🖥  Building HTML page...
[Agent 3] ✅  HTML page written to: /path/to/weather_output.html
           Open in browser: file:///path/to/weather_output.html

==================================================
  ✅  Pipeline complete!
  📄  Output: /path/to/weather_output.html
==================================================

Open weather page in browser? [Y/n]:
```

---

## Requirements

| Package | Purpose |
|---|---|
| `anthropic` | Claude API + web search (Agent 2) |
| `python-dotenv` | Load `ANTHROPIC_API_KEY` from `.env` |

Python 3.8+ required.

---

## Notes

- **Web search** in Agent 2 requires an Anthropic API key with web search access (`web_search_20250305` tool).
- The HTML output file is fully self-contained — no internet connection needed to view it.
- Quotes rotate daily based on `date.today().day` — consistent within a day, different each day.
- Agent 3 writes to `weather_output.html` by default; pass a custom path if needed.
