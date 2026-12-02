"""Menu-driven CLI entry point for IPL Match Analyzer."""

from __future__ import annotations

import argparse
import os
import sys

from analyzer.ipl_analyzer import IPLAnalyzer
from analyzer.report_generator import save_report
from analyzer.visualizer import IPLVisualizer

# Menu structure stored as an immutable tuple of (key, label) tuples
MENU_OPTIONS: tuple[tuple[str, str], ...] = (
    ("1", "Dataset overview"),
    ("2", "Team performance"),
    ("3", "Toss analysis"),
    ("4", "Venue analysis"),
    ("5", "Top Player of the Match winners"),
    ("6", "Head-to-head record"),
    ("7", "Show charts"),
    ("8", "Save report"),
    ("0", "Exit"),
)


def resolve_default_dataset_path(cli_path: str | None) -> str:
    """Locate matches.csv from CLI argument, data/matches.csv, or current directory."""
    if cli_path:
        return cli_path
    candidates = [
        os.path.join("data", "matches.csv"),
        "matches.csv",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[0]


def display_menu() -> None:
    """Print the main application menu."""
    print("\n===== IPL MATCH ANALYZER =====")
    for key, label in MENU_OPTIONS:
        print(f"{key}. {label}")


def handle_dataset_overview(analyzer: IPLAnalyzer) -> None:
    """Option 1: Display dataset shape, data types, missing values, and cleaning summary."""
    overview = analyzer.get_dataset_overview()
    raw = overview["raw"]
    summary = overview["cleaning_summary"]

    print("\n--- Dataset Overview ---")
    print(f"File path       : {overview['filepath']}")
    print(f"Rows            : {raw['rows']}")
    print(f"Columns         : {raw['columns']}")
    print(
        f"Seasons covered : {overview['season_range'][0]} to {overview['season_range'][1]} "
        f"({overview['num_seasons']} seasons)"
    )
    print(f"Decided matches : {summary['decided_matches']} | No result: {summary['no_result_matches']}")
    print(
        f"Standardization : Teams {summary['unique_teams_before']} -> {summary['unique_teams_after']}, "
        f"Venues {summary['unique_venues_before']} -> {summary['unique_venues_after']}"
    )

    print(f"\n{'Column':<20} {'Data Type':<12} {'Raw Missing':>12}")
    print("-" * 46)
    for col in raw["column_names"]:
        print(f"{col:<20} {raw['dtypes'][col]:<12} {raw['missing_values'][col]:>12}")


def handle_team_performance(analyzer: IPLAnalyzer) -> None:
    """Option 2: Display matches played, won, and win % for each team."""
    perf_df = analyzer.get_team_performance()
    print("\n--- Team Performance (Excludes No-Result Matches from Win %) ---")
    print(f"{'Team':<32} {'Played':>8} {'Won':>8} {'Win %':>8}")
    print("-" * 60)
    for _, row in perf_df.iterrows():
        print(f"{row['Team']:<32} {int(row['Played']):>8} {int(row['Won']):>8} {row['Win %']:>8.2f}")


def handle_toss_analysis(analyzer: IPLAnalyzer) -> None:
    """Option 3: Display toss-winner vs match-winner statistics."""
    toss = analyzer.get_toss_analysis()
    print("\n--- Toss Analysis ---")
    print(f"Matches with a winner       : {toss['matches_with_winner']}")
    print(f"Toss winner won the match   : {toss['toss_winner_won']}")
    print(f"Toss winner lost the match  : {toss['toss_winner_lost']}")
    print(f"Toss winner win percentage  : {toss['toss_winner_win_pct']:.2f}%")

    bat = toss["by_decision"]["bat"]
    fld = toss["by_decision"]["field"]
    print(f"  Chose to bat   -> won {bat['toss_winner_won']}/{bat['matches']} ({bat['win_pct']:.2f}%)")
    print(f"  Chose to field -> won {fld['toss_winner_won']}/{fld['matches']} ({fld['win_pct']:.2f}%)")


def handle_venue_analysis(analyzer: IPLAnalyzer) -> None:
    """Option 4: Compare batting-first vs fielding-first outcomes by venue."""
    print("\nTip: Enter a venue name (or partial name), 'list' to see venues, or 'all' for all venues.")
    venue_input = input("Enter venue name: ").strip()

    if venue_input.lower() == "list":
        print("\nAvailable venues:")
        for idx, venue in enumerate(analyzer.get_venues(), start=1):
            print(f"  {idx:>2}. {venue}")
        venue_input = input("\nEnter venue name: ").strip()

    if venue_input.lower() == "all":
        summary_df = analyzer.get_all_venues_summary()
        print(f"\n{'Venue':<40} {'Matches':>7} {'Bat 1st':>14} {'Field 1st':>15}")
        print("-" * 78)
        for _, row in summary_df.iterrows():
            b_str = f"{int(row['Bat First Wins'])} ({row['Bat First %']:.1f}%)"
            f_str = f"{int(row['Field First Wins'])} ({row['Field First %']:.1f}%)"
            print(f"{row['Venue'][:39]:<40} {int(row['Matches']):>7} {b_str:>14} {f_str:>15}")
        return

    matched_venue, candidates = analyzer.find_venue(venue_input)
    if matched_venue is None:
        if candidates:
            print("Multiple venues matched. Please be more specific:")
            for candidate in candidates:
                print(f"  - {candidate}")
        else:
            print("Venue not found. Please try again (type 'list' to view available venues).")
        return

    stats = analyzer.get_venue_analysis(matched_venue)
    print(f"\nVenue                   : {stats['venue']}")
    print(f"Matches with a winner   : {stats['matches_with_winner']}")
    print(
        f"Won batting first       : {stats['won_batting_first']} "
        f"({stats['won_batting_first_pct']:.2f}%)"
    )
    print(
        f"Won fielding first      : {stats['won_fielding_first']} "
        f"({stats['won_fielding_first_pct']:.2f}%)"
    )


def handle_top_players(analyzer: IPLAnalyzer) -> None:
    """Option 5: Display the Top 10 Player of the Match winners."""
    top_df = analyzer.get_top_players(10)
    print("\n--- Top 10 Player of the Match Winners ---")
    print(f"{'Rank':<6} {'Player':<28} {'Awards':>8}")
    print("-" * 44)
    for _, row in top_df.iterrows():
        print(f"{int(row['Rank']):<6} {row['Player']:<28} {int(row['Awards']):>8}")


def _prompt_valid_team(analyzer: IPLAnalyzer, prompt_text: str) -> str:
    """Keep prompting until the user enters a valid IPL team name."""
    while True:
        user_input = input(prompt_text).strip()
        resolved = analyzer.resolve_team_name(user_input)
        if resolved is not None:
            return resolved
        print("Team not found. Please try again.")


def handle_head_to_head(analyzer: IPLAnalyzer) -> None:
    """Option 6: Display head-to-head record between two user-selected teams."""
    print("\nAvailable teams:", ", ".join(analyzer.get_teams()))
    team1 = _prompt_valid_team(analyzer, "Enter first team: ")
    team2 = _prompt_valid_team(analyzer, "Enter second team: ")

    if team1 == team2:
        print("Please enter two different teams.")
        return

    record = analyzer.get_head_to_head(team1, team2)
    print(f"\nMatches played : {record['matches_played']}")
    print(f"{record['team1']} won : {record['team1_won']}")
    print(f"{record['team2']} won : {record['team2_won']}")
    print(f"No result      : {record['no_result']}")


def handle_show_charts(visualizer: IPLVisualizer, interactive_show: bool = True) -> None:
    """Option 7: Generate, save, and display all three required Matplotlib charts."""
    print("\nGenerating charts...")
    try:
        saved_paths = visualizer.generate_all_charts(output_dir="charts", show=interactive_show)
    except Exception as exc:
        # Fallback to non-interactive save if no GUI display backend is available
        saved_paths = visualizer.generate_all_charts(output_dir="charts", show=False)
        print(f"Display window unavailable ({exc}); charts saved to disk instead.")

    print("Charts saved successfully:")
    for path in saved_paths:
        print(f"  - {path}")


def handle_save_report(analyzer: IPLAnalyzer) -> None:
    """Option 8: Save summary report to a .txt or .csv file."""
    filename = input("Enter file name (e.g. summary.txt or summary.csv): ").strip()
    try:
        saved_path = save_report(analyzer, filename)
        print(f"Report saved to {saved_path}")
    except (ValueError, OSError) as exc:
        print(f"Could not save report: {exc}")


def run_cli(data_path: str, no_show: bool = False) -> int:
    """Main interactive loop for IPL Match Analyzer."""
    try:
        analyzer = IPLAnalyzer(data_path)
    except FileNotFoundError as exc:
        print(f"Error: {exc}")
        return 1
    except ValueError as exc:
        print(f"Data error: {exc}")
        return 1

    visualizer = IPLVisualizer(analyzer)
    valid_choices = {key for key, _ in MENU_OPTIONS}

    while True:
        display_menu()
        try:
            choice = input("Enter your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for using IPL Match Analyzer.")
            return 0

        if choice not in valid_choices:
            print("Invalid input. Please enter a number from 0 to 8.")
            continue

        if choice == "1":
            handle_dataset_overview(analyzer)
        elif choice == "2":
            handle_team_performance(analyzer)
        elif choice == "3":
            handle_toss_analysis(analyzer)
        elif choice == "4":
            handle_venue_analysis(analyzer)
        elif choice == "5":
            handle_top_players(analyzer)
        elif choice == "6":
            handle_head_to_head(analyzer)
        elif choice == "7":
            handle_show_charts(visualizer, interactive_show=not no_show)
        elif choice == "8":
            handle_save_report(analyzer)
        elif choice == "0":
            print("Thank you for using IPL Match Analyzer.")
            return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse optional command-line arguments."""
    parser = argparse.ArgumentParser(description="IPL Match Analyzer CLI")
    parser.add_argument(
        "--data",
        type=str,
        default=None,
        help="Path to IPL matches.csv file (default: data/matches.csv)",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Save charts to charts/ without opening GUI windows",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    dataset_path = resolve_default_dataset_path(args.data)
    sys.exit(run_cli(dataset_path, no_show=args.no_show))
