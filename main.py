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

    open_browser = input("\nOpen weather page in browser? [Y/n]: ").strip().lower()
    if open_browser != "n":
        webbrowser.open(f"file://{html_path}")


if __name__ == "__main__":
    main()