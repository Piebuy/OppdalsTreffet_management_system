import os
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Border, Side
from openpyxl.utils import get_column_letter
import yaml
from pathlib import Path

def load_settings(filename="settings.yaml"):
    """Loads settings from a YAML file"""
    settings_path = Path(__file__).resolve().parent / filename
    with settings_path.open("r", encoding="utf-8") as settings_file:
        return yaml.safe_load(settings_file)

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

def get_unique_filename(filepath: str) -> str:
    """Generates a unique filename by appending a counter if the file already exists"""
    base, ext = os.path.splitext(filepath)
    candidate = filepath
    counter = 1

    while os.path.exists(candidate):
        candidate = f"{base}_({counter}){ext}"
        counter += 1

    return candidate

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
    headers = settings["HEADER_NAMES"]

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
