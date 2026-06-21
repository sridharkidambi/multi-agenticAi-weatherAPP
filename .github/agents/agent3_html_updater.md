# Agent 3 — HTML Updater

Receives the combined payload from Agent 2 (user info + quote + weather JSON) and writes a fully styled static HTML weather page to disk.

---

## Dependencies

```bash
pip install python-dotenv
```

No additional packages required — Agent 3 uses only the Python standard library.

---

## File: `agent3.py`

```python
import os
import json
from datetime import datetime
from pathlib import Path


def get_temp_color(temp_c: float) -> str:
    """Return a hex color based on temperature."""
    if temp_c > 35:
        return "#D85A30"   # hot — coral/orange
    elif temp_c > 25:
        return "#BA7517"   # warm — amber
    elif temp_c > 15:
        return "#185FA5"   # mild — blue
    else:
        return "#0F6E56"   # cool — teal


def build_html(payload: dict) -> str:
    """
    Build a fully self-contained static HTML weather page.

    Args:
        payload: dict containing 'username', 'quote', 'weather', 'location'

    Returns:
        HTML string
    """
    username = payload.get("username", "Friend")
    quote = payload.get("quote", {})
    wx = payload.get("weather", {})

    city = wx.get("city", payload.get("location", "Unknown"))
    country = wx.get("country", "")
    temp = round(float(wx.get("temperature_c", 0)))
    feels = round(float(wx.get("feels_like_c", 0)))
    humidity = wx.get("humidity_pct", "—")
    wind = round(float(wx.get("wind_kmh", 0)))
    precip = wx.get("precipitation_mm", 0)
    condition = wx.get("condition", "Unknown")
    uv = wx.get("uv_index")
    visibility = wx.get("visibility_km")
    timestamp = wx.get("timestamp", "")

    temp_color = get_temp_color(temp)
    now = datetime.now().strftime("%B %d, %Y · %H:%M")

    uv_html = f'<div class="cell"><div class="lbl">UV Index</div><div class="val">{uv}</div></div>' if uv is not None else ""
    vis_html = f'<div class="cell"><div class="lbl">Visibility</div><div class="val">{visibility} km</div></div>' if visibility is not None else ""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Weather — {city}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: system-ui, -apple-system, sans-serif;
      background: #f5f5f3;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px 16px;
    }}
    .card {{
      background: #ffffff;
      border-radius: 20px;
      padding: 28px;
      max-width: 420px;
      width: 100%;
      border: 1px solid #e5e5e3;
    }}
    .greeting {{
      background: #E6F1FB;
      border-radius: 10px;
      padding: 10px 14px;
      font-size: 13px;
      color: #0C447C;
      margin-bottom: 20px;
    }}
    .quote-block {{
      background: #f7f7f5;
      border-left: 3px solid #378ADD;
      border-radius: 0 8px 8px 0;
      padding: 10px 14px;
      margin-bottom: 20px;
      font-style: italic;
      font-size: 13px;
      color: #444;
    }}
    .quote-block .author {{
      font-style: normal;
      font-size: 12px;
      color: #888;
      margin-top: 4px;
    }}
    .badge {{
      display: inline-block;
      background: #E1F5EE;
      color: #0F6E56;
      font-size: 11px;
      padding: 3px 10px;
      border-radius: 99px;
      margin-bottom: 14px;
    }}
    .top {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      margin-bottom: 12px;
    }}
    .city-name {{ font-size: 22px; font-weight: 500; color: #1a1a1a; }}
    .country {{ font-size: 13px; color: #888; margin-top: 3px; }}
    .temp-big {{
      font-size: 56px;
      font-weight: 200;
      color: {temp_color};
      line-height: 1;
    }}
    .temp-unit {{ font-size: 22px; font-weight: 400; vertical-align: super; }}
    .condition {{ font-size: 15px; color: #555; margin: 8px 0 4px; }}
    .feels {{ font-size: 13px; color: #999; margin-bottom: 20px; }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }}
    .cell {{
      background: #f7f7f5;
      border-radius: 12px;
      padding: 12px 14px;
    }}
    .lbl {{ font-size: 11px; color: #aaa; text-transform: uppercase; letter-spacing: 0.05em; }}
    .val {{ font-size: 18px; font-weight: 500; margin-top: 4px; color: #1a1a1a; }}
    .footer {{
      margin-top: 18px;
      font-size: 11px;
      color: #bbb;
      text-align: right;
      border-top: 1px solid #f0f0ee;
      padding-top: 10px;
    }}
    .agent-tag {{
      font-size: 10px;
      color: #ccc;
      margin-top: 3px;
    }}
  </style>
</head>
<body>
  <div class="card">
    <div class="greeting">👋 Hello, <strong>{username}</strong>! Here's your weather update.</div>

    <div class="quote-block">
      "{quote.get('text', '')}"
      <div class="author">— {quote.get('author', '')}</div>
    </div>

    <span class="badge">Live Weather · Agent 3 Output</span>

    <div class="top">
      <div>
        <div class="city-name">{city}</div>
        <div class="country">{country}</div>
      </div>
      <div>
        <div class="temp-big">{temp}<span class="temp-unit">°C</span></div>
      </div>
    </div>

    <div class="condition">{condition}</div>
    <div class="feels">Feels like {feels}°C</div>

    <div class="grid">
      <div class="cell"><div class="lbl">Humidity</div><div class="val">{humidity}%</div></div>
      <div class="cell"><div class="lbl">Wind</div><div class="val">{wind} km/h</div></div>
      <div class="cell"><div class="lbl">Precipitation</div><div class="val">{precip} mm</div></div>
      {uv_html}
      {vis_html}
    </div>

    <div class="footer">
      Generated on {now}
      <div class="agent-tag">By Agent 3 — HTML Updater · Multi-Agent Weather Pipeline</div>
    </div>
  </div>
</body>
</html>"""

    return html


def run(payload: dict, output_path: str = "weather_output.html") -> str:
    """
    Agent 3: Generate a static HTML weather page and write it to disk.

    Args:
        payload: Combined dict from Agent 2 (username + quote + weather)
        output_path: File path to write the HTML file (default: weather_output.html)

    Returns:
        Absolute path to the written HTML file
    """
    print(f"[Agent 3] 🖥  Building HTML page...")

    html = build_html(payload)

    out = Path(output_path).resolve()
    out.write_text(html, encoding="utf-8")

    print(f"[Agent 3] ✅  HTML page written to: {out}")
    print(f"           Open in browser: file://{out}\n")

    return str(out)


if __name__ == "__main__":
    # Standalone test — simulates payload from Agent 2
    test_payload = {
        "username": "Arjun",
        "location": "Chennai",
        "quote": {
            "text": "The journey of a thousand miles begins with one step.",
            "author": "Lao Tzu",
        },
        "weather": {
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
            "timestamp": "2025-06-20T14:00:00+05:30",
        },
    }
    path = run(test_payload)
    print(f"Output: {path}")
```

---

## How It Works

1. Receives the full payload dict (with `username`, `quote`, `weather`).
2. Builds a complete, self-contained HTML file — no CDN dependencies, all styles inline.
3. Writes the file to `weather_output.html` (configurable via `output_path`).
4. Returns the absolute path so the orchestrator can open it or report it.

---

## Output File

By default writes to `weather_output.html` in the current directory.  
Open it in any browser:

```bash
open weather_output.html          # macOS
xdg-open weather_output.html      # Linux
start weather_output.html         # Windows
```

---

## Customising the Output Path

```python
from agent3 import run
run(payload, output_path="/tmp/my_weather.html")
```
