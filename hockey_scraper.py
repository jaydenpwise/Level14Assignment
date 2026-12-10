"""
Level 14 Assignment - IS 303
Hockey Team Statistics Scraper

Collects historical hockey team statistics from
https://www.scrapethissite.com/pages/forms/ across every page,
stores each team-season as a TeamSeason object, prints a summary,
and saves the results to hockey_team_statistics.csv.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://www.scrapethissite.com"
START_URL = BASE_URL + "/pages/forms/?page_num=1"
OUTPUT_FILE = "hockey_team_statistics.csv"


class TeamSeason:
    """Represents one hockey team during one season."""

    def __init__(self, team_name, year, wins, losses, ot_losses,
                 win_percentage, goals_for, goals_against):
        self.team_name = team_name
        self.year = year
        self.wins = wins
        self.losses = losses
        self.ot_losses = ot_losses
        self.win_percentage = win_percentage
        self.goals_for = goals_for
        self.goals_against = goals_against

    def goal_differential(self):
        """Return goals for minus goals against."""
        return self.goals_for - self.goals_against

    def has_winning_record(self):
        """Return True if the team won more games than it lost
        (regulation losses plus overtime losses)."""
        return self.wins > (self.losses + self.ot_losses)

    def to_dict(self):
        """Convert the object into a dictionary for use with Pandas."""
        return {
            "Team Name": self.team_name,
            "Year": self.year,
            "Wins": self.wins,
            "Losses": self.losses,
            "OT Losses": self.ot_losses,
            "Win %": self.win_percentage,
            "Goals For": self.goals_for,
            "Goals Against": self.goals_against,
            "Goal Differential": self.goal_differential(),
            "Winning Record": self.has_winning_record(),
        }

    def __str__(self):
        return f"{self.year} {self.team_name}"


def get_cell_text(row, class_name):
    """Return the stripped text of the <td> with the given class."""
    cell = row.find("td", class_=class_name)
    return cell.get_text(strip=True) if cell else ""


def to_int(text):
    """Convert text to an int, treating blank values as 0."""
    return int(text) if text else 0


def to_float(text):
    """Convert text to a float, treating blank values as 0.0."""
    return float(text) if text else 0.0


def download_page(url):
    """Download a web page and return it as a BeautifulSoup object."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def parse_page(soup):
    """Find the statistics table on a page and return a list of
    TeamSeason objects, one for each team row."""
    team_seasons = []
    table = soup.find("table", class_="table")
    if table is None:
        return team_seasons

    for row in table.find_all("tr", class_="team"):
        team_season = TeamSeason(
            team_name=get_cell_text(row, "name"),
            year=to_int(get_cell_text(row, "year")),
            wins=to_int(get_cell_text(row, "wins")),
            losses=to_int(get_cell_text(row, "losses")),
            ot_losses=to_int(get_cell_text(row, "ot-losses")),
            win_percentage=to_float(get_cell_text(row, "pct")),
            goals_for=to_int(get_cell_text(row, "gf")),
            goals_against=to_int(get_cell_text(row, "ga")),
        )
        team_seasons.append(team_season)
    return team_seasons


def get_next_page_url(soup):
    """Return the full URL of the next page, or None on the last page."""
    next_link = soup.find("a", attrs={"aria-label": "Next"})
    if next_link and next_link.get("href"):
        return BASE_URL + next_link["href"]
    return None


def scrape_all_pages(start_url):
    """Go through every page of results and return all TeamSeason objects."""
    all_team_seasons = []
    url = start_url
    page_number = 1

    while url:
        print(f"Downloading page {page_number}: {url}")
        soup = download_page(url)
        page_records = parse_page(soup)
        if not page_records:
            break
        all_team_seasons.extend(page_records)
        url = get_next_page_url(soup)
        page_number += 1

    return all_team_seasons


def print_summary(team_seasons):
    """Display a brief summary using the TeamSeason methods."""
    winning_count = 0
    for team_season in team_seasons:
        if team_season.has_winning_record():
            winning_count += 1

    most_wins = max(team_seasons, key=lambda ts: ts.wins)
    best_pct = max(team_seasons, key=lambda ts: ts.win_percentage)
    best_diff = max(team_seasons, key=lambda ts: ts.goal_differential())

    print()
    print("=" * 60)
    print("HOCKEY TEAM STATISTICS SUMMARY")
    print("=" * 60)
    print(f"Number of records collected: {len(team_seasons)}")
    print(f"Team-seasons with winning records: {winning_count}")
    print(f"Most wins: {most_wins} ({most_wins.wins} wins)")
    print(f"Highest win percentage: {best_pct} "
          f"({best_pct.win_percentage:.3f})")
    print(f"Greatest goal differential: {best_diff} "
          f"({best_diff.goal_differential():+d})")
    print("=" * 60)


def main():
    team_seasons = scrape_all_pages(START_URL)

    if not team_seasons:
        print("No records were collected.")
        return

    print_summary(team_seasons)

    records = [team_season.to_dict() for team_season in team_seasons]
    df = pd.DataFrame(records)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved {len(df)} records to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
