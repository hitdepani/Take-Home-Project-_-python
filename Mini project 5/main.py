"""main.py - LogicVault text-based escape game.

Handles the main menu, Player class, timer, game flow across all four rooms,
and leaderboard file management.
"""

from datetime import datetime
import time
import rooms

LEADERBOARD_FILE = "leaderboard.txt"
CLUE_FILE = "clue.txt"
TOP_PLAYERS_COUNT = 5


class Player:
    """Tracks a player's name, accumulated penalties, and final escape time."""

    def __init__(self, name: str):
        self.name = name
        self.penalties = 0
        self.escape_time = 0

    def add_penalty(self, seconds: int = 10) -> None:
        """Add penalty seconds for a wrong or invalid answer."""
        self.penalties += seconds

    def calculate_escape_time(self, elapsed_seconds: int) -> int:
        """Calculate and store total escape time (elapsed + penalties)."""
        self.escape_time = elapsed_seconds + self.penalties
        return self.escape_time


def load_leaderboard(filename: str = LEADERBOARD_FILE) -> list:
    """Load and return leaderboard records sorted by fastest escape time."""
    records = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                parts = line.rsplit(",", 2)
                if len(parts) != 3:
                    continue
                name, escape_time_str, date_str = parts
                try:
                    records.append((name.strip(), int(escape_time_str.strip()), date_str.strip()))
                except ValueError:
                    continue
    except FileNotFoundError:
        return []
    except OSError as error:
        print(f"Could not read leaderboard file: {error}")
        return []

    records.sort(key=lambda record: record[1])
    return records


def save_score(player: Player, filename: str = LEADERBOARD_FILE) -> None:
    """Append the player's escape time and today's date to the leaderboard file."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_name = player.name.replace(",", " ")
    try:
        with open(filename, "a", encoding="utf-8") as file:
            file.write(f"{safe_name},{player.escape_time},{date_str}\n")
    except OSError as error:
        print(f"Could not save score: {error}")


def display_leaderboard(filename: str = LEADERBOARD_FILE) -> None:
    """Display the five fastest players along with their dates."""
    records = load_leaderboard(filename)
    print("\n===== TOP 5 LEADERBOARD =====")
    if not records:
        print("No scores recorded yet. Be the first to escape!")
        return

    print(f"{'Rank':<6}{'Player':<18}{'Escape Time':<15}{'Date'}")
    print("-" * 50)
    for rank, (name, escape_time, date_str) in enumerate(records[:TOP_PLAYERS_COUNT], start=1):
        print(f"{rank:<6}{name:<18}{str(escape_time) + ' s':<15}{date_str}")


def start_game() -> None:
    """Run a complete LogicVault escape session."""
    while True:
        print("Enter your name:")
        name = input(">> ").strip()
        if name.lower() == "quit":
            print("Returning to menu.")
            return
        if name:
            break
        print("Name cannot be empty. Please try again.")

    player = Player(name)
    print("\nTimer started! Type 'quit' at any time to exit without saving.")
    start_time = time.time()

    room_sequence = [
        rooms.room_1_prime_door,
        rooms.room_2_fibonacci_lock,
        rooms.room_3_triangle_gate,
        lambda current_player: rooms.room_4_secret_file(current_player, CLUE_FILE),
    ]

    for room_func in room_sequence:
        if not room_func(player):
            print("\nYou left LogicVault. No score was saved.")
            return

    elapsed_seconds = int(round(time.time() - start_time))
    escape_time = player.calculate_escape_time(elapsed_seconds)

    print("\nYou escaped!")
    print(f"Time: {elapsed_seconds} s  Penalty: {player.penalties} s  Escape time: {escape_time} s")
    save_score(player)


def main() -> None:
    """Display the main menu and process user selections."""
    while True:
        print("\n===== LOGICVAULT =====")
        print("1. Start game")
        print("2. View leaderboard")
        print("3. Exit")

        choice = input(">> ").strip()
        if choice == "1":
            start_game()
        elif choice == "2":
            display_leaderboard()
        elif choice == "3":
            print("Goodbye! Thanks for playing LogicVault.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGame exited.")
