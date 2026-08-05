import pandas as pd
from Services.services import *

def main():
    

    settings = load_settings()

    tables = get_all_tables(settings["PARTICIPANTS_URL"])
    print(f"Found {len(tables)} tables\n")

    table_participants = tables[0][["Lisens", "Navn", "Klubb"]].drop_duplicates(subset=["Lisens", "Navn"], keep="first")
    table_participants["Navn"] = table_participants.apply(
        lambda row: row["Navn"].replace(row["Klubb"], "").strip()
        if row["Klubb"] else row["Navn"],
        axis=1
    )

    table_participants_no_club = table_participants[["Lisens", "Navn"]]

    filepath_deltakere = get_unique_filename(settings["DELTAKERE_FILEPATH"])

    table_participants_no_club.to_excel(
                filepath_deltakere,
                index=False
            )

    excel_format(filepath_deltakere)
    print(f"\nTables saved in {filepath_deltakere}")

if __name__=="__main__":
    main()