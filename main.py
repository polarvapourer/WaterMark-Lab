# @Author: Ibrahim Bashir
# @Date: 22 December 2026
# @Version: 1.0.0
# The screen part of the program: it shows a menu and prints the results.

from pathlib import Path

import watermark

# Files bigger than this are refused, so the program never seems to freeze.
MAX_BYTES = 100_000
TRIALS = 200_000


# Print one line per rule, with the rate shown as a percentage.
def show_rates(title, rates):
    print("\n" + title)
    for rule, rate in rates.items():
        print(f"  {rule:<32}{rate:8.2%}")


# Menu choice 1: confirm the numbers by calculation and by experiment.
def run_experiment():
    print("\n20 different items, each a hit with chance 0.25 when nobody cheated.")
    show_rates("Honest samples flagged, by calculation:", watermark.calculate(0.25))
    show_rates(f"Honest samples flagged, {TRIALS:,} random trials:", watermark.simulate(0.25, TRIALS))
    # 0.5 is a made-up strength for a watermark, chosen only to show the trade-off.
    show_rates("Watermarked samples caught (made-up hit chance 0.5):", watermark.simulate(0.5, TRIALS))


# Menu choice 2: run the toy detector on a file of your own.
def run_file_check():
    typed = input("\nDrag a text or code file here, then press Enter: ")
    path = Path(typed.strip().strip("\"'"))
    if not path.is_file():
        print("I could not find that file. Check the path and try again.")
        return
    if path.stat().st_size > MAX_BYTES:
        print("That file is over 100 KB. Try a smaller one.")
        return

    print("Checking with 1000 different keys, this takes a few seconds...")
    result = watermark.check_text(path.read_text(encoding="utf-8", errors="replace"))
    print(f"\nWord pairs: {result['pairs']}, different pairs: {result['different_pairs']}")
    print(f"Repeated share: {result['repetition']:.1%}")
    show_rates("Share of keys that flag this file:", result["rates"])


# Keep showing the menu until the user chooses to quit.
def main():
    actions = {"1": run_experiment, "2": run_file_check}
    while True:
        print("\nWatermark false alarm lab")
        print("  1. Run the 20-item experiment")
        print("  2. Check a text or code file")
        print("  3. Quit")
        choice = input("Choose 1, 2 or 3: ").strip()
        if choice == "3":
            return
        if choice not in actions:
            print("Please type 1, 2 or 3.")
            continue
        # A problem with one action is explained, and the menu stays open.
        try:
            actions[choice]()
        except (OSError, ValueError) as problem:
            print(f"That did not work: {problem}")


if __name__ == "__main__":
    try:
        main()
    finally:
        # Without this, a double-clicked .exe would close before you could read it.
        input("\nPress Enter to close")
