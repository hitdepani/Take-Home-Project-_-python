"""Menu-driven Time Capsule application."""

import json
from datetime import date, datetime

from capsule import DATE_FORMAT, Capsule

DATA_FILE = "capsules.json"


def load_capsules(filepath: str) -> list[Capsule]:
    """Load saved capsules from a JSON file, handling missing or corrupt files."""
    capsules: list[Capsule] = []
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            raw_list = json.load(file)
            for item in raw_list:
                capsules.append(Capsule.from_dict(item))
    except FileNotFoundError:
        print(f"No existing file '{filepath}' found. Starting with an empty vault.")
    except (json.JSONDecodeError, KeyError, ValueError, TypeError) as err:
        print(f"Warning: Could not read '{filepath}' ({err}). Starting fresh.")
    return capsules


def save_capsules(filepath: str, capsules: list[Capsule]) -> None:
    """Save all capsules as a list of dictionaries to a JSON file."""
    data = [capsule.to_dict() for capsule in capsules]
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def find_capsule_by_title(capsules: list[Capsule], title: str) -> Capsule | None:
    """Search for a capsule by title (case-insensitive) using a loop."""
    target = title.strip().lower()
    for capsule in capsules:
        if capsule.title.lower() == target:
            return capsule
    return None


def create_capsule(capsules: list[Capsule]) -> bool:
    """Prompt the user to create and seal a new capsule with validation."""
    title = input("Enter title:\n").strip()
    if not title:
        print("Error: Title cannot be empty.")
        return False

    if find_capsule_by_title(capsules, title) is not None:
        print("Error: A capsule with this title already exists.")
        return False

    message = input("Enter message:\n").strip()
    if not message:
        print("Error: Message cannot be empty.")
        return False

    date_input = input("Enter unlock date (DD-MM-YYYY):\n").strip()
    try:
        unlock_date = datetime.strptime(date_input, DATE_FORMAT).date()
    except ValueError:
        print("Error: Invalid date format. Please use DD-MM-YYYY (e.g., 15-01-2027).")
        return False

    if unlock_date < date.today():
        print("Error: Unlock date cannot be in the past.")
        return False

    capsules.append(Capsule(title, message, unlock_date))
    save_capsules(DATA_FILE, capsules)
    print("Capsule sealed.")
    return True


def view_all_capsules(capsules: list[Capsule]) -> None:
    """Display all capsules with their unlock dates and Locked/Ready status."""
    if not capsules:
        print("No capsules saved yet.")
        return

    print("\n--- All Time Capsules ---")
    for index, capsule in enumerate(capsules, start=1):
        print(
            f"{index}. {capsule.title} | Unlock Date: {capsule.formatted_date()} | Status: {capsule.status()}"
        )


def open_capsule(capsules: list[Capsule]) -> None:
    """Reveal a capsule's message if Ready, or display days remaining if Locked."""
    if not capsules:
        print("No capsules saved yet.")
        return

    title = input("Enter title:\n").strip()
    capsule = find_capsule_by_title(capsules, title)
    if capsule is None:
        print(f"No capsule found with the title '{title}'.")
        return

    if capsule.is_ready():
        print(f"\n--- {capsule.title} (Unlocked) ---")
        print(capsule.message)
    else:
        days = capsule.days_remaining()
        unit = "day" if days == 1 else "days"
        print(f"This capsule is locked. Come back in {days} {unit}.")


def show_next_unlock(capsules: list[Capsule]) -> None:
    """Find and display the locked capsule with the earliest upcoming unlock date."""
    next_capsule: Capsule | None = None
    for capsule in capsules:
        if not capsule.is_ready():
            if next_capsule is None or capsule.unlock_date < next_capsule.unlock_date:
                next_capsule = capsule

    if next_capsule is None:
        print("No locked capsules remaining. All capsules are ready to open.")
        return

    days = next_capsule.days_remaining()
    unit = "day" if days == 1 else "days"
    print(
        f"Next capsule to unlock: '{next_capsule.title}' on {next_capsule.formatted_date()} "
        f"(in {days} {unit})."
    )


def print_menu() -> None:
    print("\n===== TIME CAPSULE =====")
    print("1. Create a capsule")
    print("2. View all capsules")
    print("3. Open a capsule")
    print("4. Next capsule to unlock")
    print("5. Exit")


def main() -> None:
    capsules = load_capsules(DATA_FILE)

    while True:
        print_menu()
        choice_raw = input("Enter your choice:\n").strip()

        try:
            choice = int(choice_raw)
        except ValueError:
            print("Invalid choice. Please enter a number from 1 to 5.")
            continue

        if choice == 1:
            create_capsule(capsules)
        elif choice == 2:
            view_all_capsules(capsules)
        elif choice == 3:
            open_capsule(capsules)
        elif choice == 4:
            show_next_unlock(capsules)
        elif choice == 5:
            save_capsules(DATA_FILE, capsules)
            print("Capsules saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()