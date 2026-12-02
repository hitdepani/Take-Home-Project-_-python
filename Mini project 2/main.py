"""Menu-driven Text File Analyzer application."""

import os
from datetime import datetime

import text_utils


class EmptyFileError(Exception):
    """Raised when the input file exists but contains no text."""


class TextFileAnalyzer:
    """Reads, backs up, analyzes, and generates timestamped reports for a text file."""

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self.content = self._load_file()
        self.words = text_utils.extract_clean_words(self.content)

    def _load_file(self) -> str:
        if not os.path.isfile(self.filepath):
            raise FileNotFoundError(f"File not found: '{self.filepath}'")

        with open(self.filepath, "r", encoding="utf-8") as file:
            data = file.read()

        if not data.strip():
            raise EmptyFileError(f"File '{self.filepath}' is empty.")

        return data

    def _ensure_not_original(self, target_path: str) -> None:
        if not target_path.strip():
            raise ValueError("File name cannot be empty.")
        if os.path.abspath(target_path) == os.path.abspath(self.filepath):
            raise ValueError("Operation blocked: cannot overwrite the original file.")

    def display_content(self) -> str:
        return self.content

    def backup_file(self, backup_path: str) -> None:
        self._ensure_not_original(backup_path)
        with open(backup_path, "w", encoding="utf-8") as dest:
            dest.write(self.content)

    def get_statistics(self) -> dict[str, int]:
        return text_utils.count_statistics(self.content)

    def get_unique_words(self) -> list[str]:
        return text_utils.get_unique_words(self.words)

    def get_word_frequency(self) -> dict[str, int]:
        return text_utils.count_word_frequency(self.words)

    def get_top_five_words(self) -> list[tuple[str, int]]:
        return text_utils.get_top_words(self.get_word_frequency(), top_n=5)

    def search_word(self, query: str) -> tuple[str, int]:
        cleaned = text_utils.clean_single_word(query)
        if not cleaned:
            raise ValueError("Please enter a valid word to search.")
        freq = self.get_word_frequency()
        return cleaned, freq.get(cleaned, 0)

    def extract_emails(self) -> list[str]:
        return text_utils.extract_emails(self.content)

    def save_report(self, report_path: str) -> str:
        self._ensure_not_original(report_path)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        stats = self.get_statistics()
        unique_words = self.get_unique_words()
        freq = self.get_word_frequency()
        top_five = self.get_top_five_words()
        emails = self.extract_emails()

        lines = [
            "===== TEXT FILE ANALYZER REPORT =====",
            f"Generated On : {timestamp}",
            f"Source File  : {self.filepath}",
            "",
            "--- File Statistics ---",
            f"Lines      : {stats['lines']}",
            f"Words      : {stats['words']}",
            f"Characters : {stats['characters']}",
            "",
            f"--- Unique Words ({len(unique_words)}) ---",
            ", ".join(unique_words) if unique_words else "None",
            "",
            "--- Top 5 Most Frequent Words ---",
        ]

        for word, count in top_five:
            lines.append(f"{word} : {count}")

        lines.append("")
        lines.append("--- Full Word Frequency ---")
        for word, count in freq.items():
            lines.append(f"{word} : {count}")

        lines.append("")
        lines.append(f"--- Extracted Email IDs ({len(emails)}) ---")
        if emails:
            lines.extend(emails)
        else:
            lines.append("No email IDs found.")

        report_text = "\n".join(lines) + "\n"
        with open(report_path, "w", encoding="utf-8") as report_file:
            report_file.write(report_text)

        return report_text


def print_menu() -> None:
    print("\n===== TEXT FILE ANALYZER =====")
    print("1. Display file")
    print("2. Backup file")
    print("3. File statistics")
    print("4. Unique words")
    print("5. Word frequency")
    print("6. Search a word")
    print("7. Extract email IDs")
    print("8. Save report")
    print("0. Exit")


def main() -> None:
    analyzer = None
    while analyzer is None:
        filepath = input("Enter file name: ").strip()
        try:
            analyzer = TextFileAnalyzer(filepath)
            print(f"Loaded '{filepath}' successfully.")
        except (FileNotFoundError, EmptyFileError, OSError) as err:
            print(f"Error: {err}")
            retry = input("Try another file? (y/n): ").strip().lower()
            if retry != "y":
                print("Exiting program.")
                return

    while True:
        print_menu()
        choice_raw = input("Enter your choice: ").strip()

        try:
            choice = int(choice_raw)
        except ValueError:
            print("Invalid choice. Please enter a number from 0 to 8.")
            continue

        if choice == 0:
            print("Goodbye!")
            break
        elif choice == 1:
            print("\n--- File Contents ---")
            print(analyzer.display_content())
        elif choice == 2:
            backup_name = input("Enter backup file name: ").strip()
            try:
                analyzer.backup_file(backup_name)
                print(f"Backup saved to '{backup_name}'.")
            except (ValueError, OSError) as err:
                print(f"Error: {err}")
        elif choice == 3:
            stats = analyzer.get_statistics()
            print(f"Lines      : {stats['lines']}")
            print(f"Words      : {stats['words']}")
            print(f"Characters : {stats['characters']}")
        elif choice == 4:
            unique_words = analyzer.get_unique_words()
            print(", ".join(unique_words))
        elif choice == 5:
            freq = analyzer.get_word_frequency()
            print("\nWord Frequency:")
            for word, count in freq.items():
                print(f"  {word} : {count}")
            print("\nTop 5 Most Frequent Words:")
            for word, count in analyzer.get_top_five_words():
                print(f"  {word} : {count}")
        elif choice == 6:
            query = input("Enter word: ").strip()
            try:
                cleaned_word, count = analyzer.search_word(query)
                unit = "time" if count == 1 else "times"
                print(f"'{cleaned_word}' occurs {count} {unit}.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == 7:
            emails = analyzer.extract_emails()
            if emails:
                for email in emails:
                    print(email)
            else:
                print("No email IDs found.")
        elif choice == 8:
            report_name = input("Enter report file name (default: report.txt): ").strip()
            if not report_name:
                report_name = "report.txt"
            try:
                analyzer.save_report(report_name)
                print(f"Report saved to '{report_name}'.")
            except (ValueError, OSError) as err:
                print(f"Error: {err}")
        else:
            print("Invalid choice. Please enter a number from 0 to 8.")


if __name__ == "__main__":
    main()