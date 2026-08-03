import pandas as pd
from settings import *
from docx import Document
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

#TODO: Earlybird hopper over puljesummering fordi vi ikke har puljedata
#      Skulle det være slik at vi har det må vi endre den sjekken i get_top() funksjonen if "earlybird" in klasse
#TODO: Columnnames should probably be retrieved dynamically
#TODO: function filter_non_winners and the 16/dels finalist get_top_... function both filter the same way
#TODO: Formate tables and columnwidth in excel saving function

def get_all_tables(url: str) -> list[pd.DataFrame]:
    """Get all tables from a specific url"""
    try:
        return pd.read_html(url)
    except ValueError:
        return []
    except Exception as exc:
        raise RuntimeError(f"Failed to retrieve tables from {url}") from exc

def url_input() -> str:
    return input("Enter webUrl: ")

def get_top_herrer(lst: pd.DataFrame) -> list:
    return (lst.drop_duplicates(subset="Navn").head(TOP_HERRER)["Navn"].tolist())

def get_top_damer(lst: pd.DataFrame) -> list:
    return (lst.drop_duplicates(subset="Navn").head(TOP_DAMER)["Navn"].tolist())

def get_top_veteran_herrer(lst: pd.DataFrame, alle_vinnere: list) -> list:
    """Filters a list of participants to include only male players in the retired and veteran category,
        who did not already reach the final day in the tournament
    """

    filtered_df = lst[
        lst["Kl"].str.lower().str.contains("-v|-p", na=False)
        & ~lst["Navn"].isin(alle_vinnere)
    ]

    nye_vinnere = (
        filtered_df
        .drop_duplicates(subset="Navn")
        .head(VETERAN_HERRER)["Navn"]
        .tolist()
    )

    alle_vinnere.extend(nye_vinnere)

    return nye_vinnere

def get_top_veteran_damer(lst: pd.DataFrame, alle_vinnere: list) -> list:
    """Filters a list of participants to include only female players in the retired and veteran category,
            who did not already reach the final day in the tournament
        """
    filtered_df = lst[
            lst["Kl"].str.lower().str.contains("-v|-p", na=False)
            & ~lst["Navn"].isin(alle_vinnere)
        ]
    
    nye_vinnere = (
        filtered_df
        .drop_duplicates(subset="Navn")
        .head(VETERAN_DAMER)["Navn"]
        .tolist()
    )

    alle_vinnere.extend(nye_vinnere)

    return nye_vinnere

def get_top_U23_herrer(lst: pd.DataFrame, alle_vinnere: list) -> list:
    """Filters a list of participants to include only male players in the under 23 years old category,
        who did not already reach the final day in the tournament
    """
    filtered_df = lst[
                lst["Kl"].str.lower().str.contains("u23", na=False)
                & ~lst["Navn"].isin(alle_vinnere)
            ]
        
    nye_vinnere = (
        filtered_df
        .drop_duplicates(subset="Navn")
        .head(U23_HERRER)["Navn"]
        .tolist()
    )

    alle_vinnere.extend(nye_vinnere)

    return nye_vinnere

def get_top_U23_damer(lst: pd.DataFrame, alle_vinnere: list) -> list:
    """Filters a list of participants to include only female players in the under 23 years old category,
        who did not already reach the final day in the tournament
    """
    filtered_df = lst[
                lst["Kl"].str.lower().str.contains("u23", na=False)
                & ~lst["Navn"].isin(alle_vinnere)
            ]
        
    nye_vinnere = (
        filtered_df
        .drop_duplicates(subset="Navn")
        .head(U23_DAMER)["Navn"]
        .tolist()
    )

    alle_vinnere.extend(nye_vinnere)

    return nye_vinnere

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

def get_top_klasse(klasse: str) -> int:
    """Takes a category and returns the top player integer from the settings"""
    match klasse:
        case "herrer":
            return TOP_HERRER
        case "damer":
            return TOP_DAMER
        case "veteran_herrer":
            return VETERAN_HERRER
        case "veteran_damer":
            return VETERAN_DAMER
        case "u23_herrer":
            return U23_HERRER
        case "u23_damer":
            return U23_DAMER
        case "earlybird_herrer":
            return EARLYBIRD_HERRER
        case "earlybird_damer":
            return EARLYBIRD_DAMER
        case _:
            return 0

def add_klubb_to_navn(df: pd.DataFrame) -> pd.DataFrame:
    """This function adds the "Klubb" str to the "Navn" Str, because we have a manual earlybird files,
        this function can probably be removed after we get earlybirds with scripts"""
    df = df.copy()
    df["Navn"] = df["Navn"].astype(str) + df["Klubb"].astype(str)
    return df

def fjern_uf(lst: pd.DataFrame) -> pd.DataFrame:
    """Removes participants that are not going to play in the final day (they are labeled with '(UF)' in their name in the tables)"""
    df = lst[~lst["Navn"].str.contains(r"\(uf\)", case=False,na=False)]
    return df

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

    if "earlybird" in klasse: # This probably can be removed once we get earlybirds with scrip
        sums["Best3_1"] = 0
        sums["Best3_2"] = 0
    else:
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

def save_tables(main_tables: list[pd.DataFrame], alle_vinnere: list,earlybird_tables: list[pd.DataFrame], filename: str = "Finalister",header_index: int = 0,file_types: list[str] = ["excel"]):
    """Saves the winners to a filetype, default excel"""

    winners_rows = []
    headers = HEADERS_STRINGS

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
    if "excel" in file_types:
        winners_df.to_excel(
            f"{filename}.xlsx",
            index=False
        )

        excel_format(f"{filename}.xlsx") #TODO: formating the excelfile



    # -------- Save Word --------
    if "word" in file_types:
        doc = Document()
        doc.add_heading("Winners", level=1)

        table = doc.add_table(
            rows=1,
            cols=4
        )

        for i, col in enumerate(winners_df.columns):
            table.rows[0].cells[i].text = col

        for _, row in winners_df.iterrows():
            cells = table.add_row().cells
            for i, value in enumerate(row):
                cells[i].text = str(value)

        doc.save(f"{filename}.docx")


    # -------- Save PDF --------
    if "pdf" in file_types:
        pdf = SimpleDocTemplate(
            f"{filename}.pdf"
        )

        elements = []
        styles = getSampleStyleSheet()

        elements.append(
            Paragraph("Winners", styles["Heading2"])
        )
        elements.append(Spacer(1, 12))

        pdf_data = [
            winners_df.columns.tolist()
        ] + winners_df.values.tolist()

        pdf_table = Table(pdf_data)

        pdf_table.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, None),
                ("VALIGN", (0, 0), (-1, -1), "TOP")
            ])
        )

        elements.append(pdf_table)

        pdf.build(elements)

    return winners_df

def excel_format(filename: str): #TODO:
    pass

def check_headers(table: pd.DataFrame) -> bool:
    """Checking if the tables headers have changed since last time"""
    
    expected_headers = HEADER_NAMES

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