import os
import re
import sys
import pandas as pd
import requests
import keyring
from requests import Response,exceptions
from datetime import datetime, date
from bs4 import BeautifulSoup
from openpyxl import load_workbook
from openpyxl.styles import Font, Border, Side
from openpyxl.utils import get_column_letter
import yaml
from pathlib import Path

# TODO: Make different types of services / utils files?

def load_settings(filename="../settings.yaml"):
    """Loads settings from a YAML file"""
    settings_path = Path(__file__).resolve().parent / filename
    with settings_path.open("r", encoding="utf-8") as settings_file:
        settings = yaml.safe_load(settings_file)
        
    settings["HEADERS_STRINGS"] = [
        s.format(**settings) for s in settings["HEADERS_STRINGS"]
    ]
    return settings

def get_all_tables(url: str) -> list[pd.DataFrame]:
    """Get all tables from a specific url"""
    try:
        return pd.read_html(url)
    except ValueError:
        return []
    except Exception as exc:
        raise RuntimeError(f"Failed to retrieve tables from {url}") from exc

def get_top_klasse(klasse: str) -> int:
    """Takes a category and returns the top player integer from the settings"""

    settings = load_settings()

    match klasse:
        case "herrer":
            return settings["TOP_HERRER"]
        case "damer":
            return settings["TOP_DAMER"]
        case "veteran_herrer":
            return settings["VETERAN_HERRER"]
        case "veteran_damer":
            return settings["VETERAN_DAMER"]
        case "u23_herrer":
            return settings["U23_HERRER"]
        case "u23_damer":
            return settings["U23_DAMER"]
        case "earlybird_herrer":
            return settings["EARLYBIRD_HERRER"]
        case "earlybird_damer":
            return settings["EARLYBIRD_DAMER"]
        case _:
            return 0

def get_top(raw_lst: pd.DataFrame, alle_vinnere: list,klasse: str) -> list:
    """Takes a dataframe of players and finding the players that have not reached the final day of the tournamet but are elligible to reach the final day in a different category
        there are some tiebreaker rules in order: Total sum, total sum without handicap, best 3-game series (no hcp), second best 3-game series (no hcp)
        also if someone is tied with the cutoffplayer and tiebreakers are equal, they are also added to the list for manuall checking"""

    # "herrer" and "damer" does not need to filter since they are already filtered from the website
    if klasse != "herrer" and klasse != "damer":
        lst = filter_non_winners(raw_lst, alle_vinnere,klasse)
    else:
        lst = raw_lst
    top_klasse = get_top_klasse(klasse) # Top n people in a category

    players = lst.drop_duplicates(subset="Navn", keep="first").copy()

    # Calculate score without handicap
    players["NoHcp"] = players["Total"] - players["Hcp"]

    # Get the three rounds ("Sum") for each player
    sums = (
        lst.groupby("Navn")["Sum"]
        .apply(list)
        .reset_index()
    )

   
    # Add best 3-game scores as columns
    sums["Best3_1"] = sums["Sum"].apply(lambda x: x[0])
    try:
        sums["Best3_2"] = sums["Sum"].apply(lambda x: x[1])
    except IndexError:
        sums["Best3_2"] = 0
        print("Best3_2 Index error. Value set to 0")

    players = players.merge(
        sums[["Navn", "Best3_1", "Best3_2"]],
        on="Navn",
        how="left"
    )

    # Sort by tiebreak rules
    players = players.sort_values(
        by=["Total", "NoHcp", "Best3_1", "Best3_2"],
        ascending=False
    )

    # Find the score of the last guaranteed position
    cutoff = players.iloc[top_klasse - 1][
        ["Total", "NoHcp", "Best3_1", "Best3_2"]
    ]

    # Keep everyone ranked equal to cutoff
    winners = players[
        (players["Total"] == cutoff["Total"]) &
        (players["NoHcp"] == cutoff["NoHcp"]) &
        (players["Best3_1"] == cutoff["Best3_1"]) &
        (players["Best3_2"] == cutoff["Best3_2"])
    ]

    # Include everyone above cutoff
    winners = pd.concat([
        players.head(top_klasse),
        winners
    ]).drop_duplicates(subset="Navn")

    alle_vinnere.extend(winners["Navn"].tolist())

    return winners["Navn"].tolist()

def filter_non_winners(lst: pd.DataFrame, alle_vinnere: list, klasse: str) -> pd.DataFrame:
    """Filters a dataframe based on category and are participants who have not reached the final day already"""

    match klasse:
        case "veteran_herrer":
            result = "-v|-p"
        case "veteran_damer":
            result = "-v|-p"
        case "u23_herrer":
            result = "u23"
        case "u23_damer":
            result = "u23"
        case "earlybird_herrer":
            return lst[~lst["Navn"].isin(alle_vinnere)] 
        case "earlybird_damer":
            return lst[~lst["Navn"].isin(alle_vinnere)] 
        case _:
            result = ""

    return lst[
        lst["Kl"].str.lower().str.contains(result, na=False)
        & ~lst["Navn"].isin(alle_vinnere)
    ] 

def check_headers(table: pd.DataFrame) -> bool:
    """Checking if the tables headers have changed since last time"""
    settings = load_settings()

    expected_headers = settings["HEADER_NAMES"]

    missing = set(expected_headers) - set(table.columns)
    extra = set(table.columns) - set(expected_headers)

    if not missing and not extra:
        print("Headers match.")
        return True
    else:
        print("Headers are not matching, check headers in settings and see if they have changed on the website")
        print(f"Headers Missing: {missing}")
        print(f"Extra Headers: {extra}")
        return False

def fjern_uf(lst: pd.DataFrame) -> pd.DataFrame:
    """Removes participants that are not going to play in the final day (they are labeled with '(UF)' in their name in the tables)"""
    df = lst[~lst["Navn"].str.contains(r"\(uf\)", case=False,na=False)]
    return df

def add_klubb_to_navn(df: pd.DataFrame) -> pd.DataFrame:
    """This function adds the "Klubb" str to the "Navn" Str, because we have a manual earlybird files,
        this function can probably be removed after we get earlybirds with scripts"""
    df = df.copy()
    df["Navn"] = df["Navn"].astype(str) + df["Klubb"].astype(str)
    return df

def print_loop(lst: list, full_table: pd.DataFrame, klasse: str):
    """Prints all players that are in the final day of the tournament in each category"""
    rows = []

    for navn in lst:
        matches = full_table[full_table["Navn"].str.contains(navn, na=False)]

        if matches.empty:
            continue

        row = matches.iloc[0]
        clean_name = row["Navn"].replace(row["Klubb"], "").strip() # "Klubb" str is also attached to "Navn" String so we remove it from the "Navn" 

        rows.append([clean_name, row["Klubb"], row["Total"]])

    if not rows:
        return

    # Find longest values for formatting
    name_width = max(len(row[0]) for row in rows) + 2
    club_width = max(len(row[1]) for row in rows) + 2

    print(klasse)
    print("-" * (name_width + club_width + 15))

    print(
        f"{'#':<5}"
        f"{'Navn':<{name_width}}"
        f"{'Klubb':<{club_width}}"
        f"{'Total':>8}"
    )
    print("-" * (name_width + club_width + 15))

    for i, row in enumerate(rows, start=1):
        print(
            f"{i:<5}"
            f"{row[0]:<{name_width}}"
            f"{row[1]:<{club_width}}"
            f"{row[2]:>8}"
        )
    print()

def save_tables(main_tables: list[pd.DataFrame], alle_vinnere: list,earlybird_tables: list[pd.DataFrame], filename: str = "Finalister",header_index: int = 0,file_types: list[str] = ["excel"]) -> str:
    """Saves the winners to a filetype, default excel"""

    settings = load_settings()
    winners_rows = []
    headers = settings["HEADERS_STRINGS"]

    # Find every winner in the tables
    for i, processed_table in enumerate(alle_vinnere):
        winners_rows.append(["", "", "", ""])
        winners_rows.append(["",headers[i+header_index],"",""])

        plass = 1  # Reset numbering for each class

        for winner in processed_table:
            found = False

            if "Earlybird" in headers[i+header_index]:
                tables = earlybird_tables
            else:
                tables = main_tables

            for table in tables:
                matches = table[table["Navn"].str.contains(winner, na=False)]

                if not matches.empty:
                    row = matches.iloc[0]

                    winners_rows.append([
                        plass,
                        row["Navn"],
                        row["Klubb"],
                        row["Total"]
                    ])

                    plass += 1
                    found = True
                    break

            if not found:
                print(f"Could not find: {winner}")

    # Create clean dataframe
    winners_df = pd.DataFrame(
        winners_rows,
        columns=["#", "Navn", "Klubb", "Total"]
    )

    # Remove club from name
    winners_df["Navn"] = winners_df.apply(
        lambda row: row["Navn"].replace(row["Klubb"], "").strip()
        if row["Klubb"] else row["Navn"],
        axis=1
    )


    # -------- Save Excel --------

    filepath = get_unique_filename(f"{filename}.xlsx")

    winners_df.to_excel(
        filepath,
        index=False
    )

    excel_format(filepath) #TODO: formating the excelfile

    return filepath

def excel_format(filepath: str, bold_rows: list[int] = [], border_rows: list[int] = []): 
    """Formating the excel sheets with bold fonts, bottom borders and column width"""
    if not file_exists(filepath):
        return

    wb = load_workbook(f"{filepath}")
    ws = wb["Sheet1"]

    for row in bold_rows:
        for cell in ws[row]:
            cell.font = Font(bold=True)

    bottom_side = Side(border_style="thin", color="000000")
    bottom_border = Border(bottom=bottom_side)

    for row in border_rows:
        for cell in ws[row]:
            cell.border = bottom_border

    # Auto-fit column widths
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column) #type: ignore

        for cell in column:
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))

        ws.column_dimensions[column_letter].width = max_length + 2


    wb.save(f"{filepath}")


# From alder project

def string_to_date(string: str) -> datetime.date | None: # type: ignore
    """
    Convert a date string in the format 'YYYY-MM-DD' to a date object.
    Returns None if the input is not a valid date string.
    """
    from datetime import datetime
    match = re.search(r"(\d{4}-\d{2}-\d{2})", string)
    birthdate_date = None
    if match:
        try:
            birthdate_date = datetime.strptime(match.group(1), "%Y-%m-%d").date()
            return birthdate_date
        
        except ValueError:
            birthdate_date = None

def string_to_name(strings: tuple[str, str]) -> str | None: # type: ignore
    """
    Convert a tuple of strings to a tuple of names (first name, last name).
    Returns None if the input is not valid.
    """
    first_name = ""
    last_name = ""
    for string in strings:
        if "fornavn" in string.lower():
            first_name = string.split(":")[1].replace("</li>", "").strip()
        elif "etternavn" in string.lower():
            last_name = string.split(":")[1].replace("</li>", "").strip()
    
    if first_name and last_name:
        return first_name + " " + last_name
    else:
        return None

def find_birthdate_line(page: str) -> tuple[datetime.date | None, str | None]: # type: ignore
    """
    Find the line in the page text that contains "født:" (case-insensitive).
    Returns the line if found, otherwise returns an empty string.
    """
    # Print the line(s) that contain "født:" (case-insensitive)
    for line in page.splitlines():
        if "fornavn" in line.lower():
            first_name = line
        if "etternavn" in line.lower():
            last_name = line
        if "født:" in line.lower():
            if "(krever innlogging)" in line.lower():
                print("You are not logged in, please log in with the authenticate script first.")
                sys.exit(1)
            return (string_to_date(line), string_to_name((first_name, last_name)))

def get_session(username: str, p: str) -> tuple[requests.Session, Response]:
    """
    Get the response from the page.
    Returns the response object.
    """

    login_url = "https://data.bowling.no/login/"
    session = requests.Session()

    # Step 1: Get the login page
    try:
        r = session.get(login_url, timeout=30)
    except requests.exceptions.Timeout:
        print("Request timed out. Please check your internet connection and try again.")
        sys.exit(1)

    soup = BeautifulSoup(r.text, "html.parser")

    loginid = soup.find("input", {"name": "loginid"})["value"] #type: ignore

    password = p

    # Step 2: Login
    payload = {
        "loginid": loginid,
        "UName": username,
        "UserPsw": password,
        "Submit": "log in"
    }

    r = session.post(login_url, data=payload)

    return session, r

def url_to_player_id(url: str) -> str | None:
    """
    Extract the player ID from the URL.
    Returns the player ID if found, otherwise returns None.
    """
    match = re.search(r"Id=(\d+)", url)
    if match:
        return match.group(1)
    else:
        return None

def get_player_id(licens_number: str, session: requests.Session | None = None) -> str:
    """
    Get the player ID from the page.
    Returns the player ID if found, otherwise returns None.
    """
    url = f"https://data.bowling.no/ajax/search/list.php?query={licens_number}"
    if session:
        response = session.get(url)
    else:
        response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    # Find the player ID in the page
    number = re.search(r'Id=(\d+)', soup.text).group(1) #type: ignore
    return number

def get_class(_date: datetime, year: int) -> str:
    birth = _date.date() if isinstance(_date, datetime) else _date

    # Calculate cutoffs dynamically
    junior_cutoff = date(year - 18, 9, 1)       # Sep 1, year-18 or later
    senior_cutoff = date(year - 18, 8, 31)      # Aug 31, year-18 or earlier
    u23_cutoff = date(year - 23, 7, 18)         # Jul 18, year-23 or later
    veteran_cutoff = date(year - 62, 7, 18)     # Jul 18, year-62 or earlier
    retired_cutoff = date(year - 67, 7, 18)     # Jul 18, year-67 or earlier

    # Exclusive priority (oldest groups first)
    if birth <= retired_cutoff:
        return "P"       # Retired
    elif birth <= veteran_cutoff:
        return "V"       # Veteran
    elif birth >= u23_cutoff and birth < junior_cutoff:
            return "U-23"       # U-23
    elif birth <= senior_cutoff:
        return ""       # Senior
    elif birth >= junior_cutoff:
        return "Jr"       # Junior
    

    return "Ukjent"

def get_participant_from_excel(file_path: str) -> list[list[str,str,str]]: # type: ignore
    """
    Get the participant list from the Excel file.
    Returns a list of tuples containing (license number, name).
    """
    if not file_exists(file_path):
        return []
    workbook = load_workbook(filename=file_path)
    sheet = workbook.active

    participants = []
    for row in sheet.iter_rows(min_row=2, values_only=True):  # type: ignore skip the header row
        license_number = str(row[0]).strip()  # Assuming license number is in the first column
        name = str(row[1]).strip()  # Assuming name is in the second column
        participants.append([license_number, name,""])  # Append an empty string for the class

    return participants

def save_participants_to_excel(participants: list[list[str,str,str]], file_path: str) -> None: # type: ignore

    if participants[0][0] == "Lisens":
        participants.pop(0)

    # Create clean dataframe
    participants_df = pd.DataFrame(
        participants,
        columns=["Lisens", "Navn", "Klasse"]
    )

    participants_df = participants_df.sort_values(by=["Klasse","Navn"])
    
    file_path = get_unique_filename(file_path)
    participants_df.to_excel(file_path, index=False)

    excel_format(file_path)
    print(f"\nParticipants saved to {file_path}")

def get_unique_filename(filepath: str) -> str:
    """Generates a unique filename by appending a counter if the file already exists"""
    base, ext = os.path.splitext(filepath)
    candidate = filepath
    counter = 1

    if os.path.exists(candidate):
        option = input(f'\nThe file "{filepath}" already exist, \ndo you want to overwrite it?(y/n): ')
        while option.lower() not in ["y","n"]:
            option = input("You have to write either y or n")

        if option =="n":
            while os.path.exists(candidate):
                candidate = f"{base}_({counter}){ext}"
                counter += 1

    return candidate

def file_exists(file_path: str) -> bool:
    """Check if the specified file exists."""
    return os.path.exists(file_path)


def get_classified_participants(file_path: str) -> list[list[str]]:

    if not file_exists(file_path):
        return []

    df = pd.read_excel(file_path, sheet_name="Sheet1", header=None, dtype=object)
    df = df.fillna('')                      # replace NaN with empty string
    df = df.reindex(columns=[0, 1, 2], fill_value='')  # ensure at least 3 columns

    return df.iloc[:, :3].astype(str).values.tolist()

def get_new_participants(classified_list: list, unclassified_list: list) -> list:

    licensnumbers = {row[0] for row in classified_list}
    new_list = [row for row in unclassified_list if row[0] not in licensnumbers]

    return new_list

def update_options():
    print("\nDo you want to add only new participants or update all participants?: ")
    print("\n1. Add new Participants")
    print("2. Update existing Participants")
    option = input("\nEnter your option: ")

    while option not in ["1","2"]:
        option = input("Enter either 1 or 2")

    return option
