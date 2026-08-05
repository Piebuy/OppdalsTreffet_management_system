import pandas as pd
import sys
from services import *

#TODO: Change some of the var names to english
#TODO: Check if excel files exist before trying to open them
#TODO: Organize files into different directories

def main():
    settings = load_settings()
    url = settings["DEFAULT_URL"]

    # Read tables from website
    tables = get_all_tables(url)
    print(f"Found {len(tables)} tables\n")

    table_herrer = fjern_uf(tables[0])
    table_damer = fjern_uf(tables[1])
    table_junior = fjern_uf(tables[2]) # Not really used since junior cannot reach the final day through the 16-finale

    if not check_headers(table_herrer):
        sys.exit()

    if not file_exists(settings["EARLYBIRD_HERRER_FILEPATH"]) or not file_exists(settings["EARLYBIRD_DAMER_FILEPATH"]):
        print("There are missing earlybird data in the data folder")
        return

    table_earlybird_herrer = pd.read_excel(settings["EARLYBIRD_HERRER_FILEPATH"])
    table_earlybird_herrer = fjern_uf(table_earlybird_herrer)

    table_earlybird_damer = pd.read_excel(settings["EARLYBIRD_DAMER_FILEPATH"])
    table_earlybird_damer = fjern_uf(table_earlybird_damer)

    earlybird_tables = [table_earlybird_herrer, table_earlybird_damer]

    # Finding all the top players in each category
    alle_vinnere = []

    top_herrer = get_top(table_herrer, alle_vinnere, settings["KLASSE_STRINGS"][0])
    top_damer = get_top(table_damer, alle_vinnere, settings["KLASSE_STRINGS"][1])

    top_veteran_herrer = get_top(table_herrer, alle_vinnere, settings["KLASSE_STRINGS"][2])
    top_veteran_damer = get_top(table_damer, alle_vinnere, settings["KLASSE_STRINGS"][3])
    top_U23_herrer = get_top(table_herrer, alle_vinnere, settings["KLASSE_STRINGS"][4])
    top_U23_damer = get_top(table_damer, alle_vinnere, settings["KLASSE_STRINGS"][5])
    top_earlybird_herrer = get_top(table_earlybird_herrer, alle_vinnere, settings["KLASSE_STRINGS"][6])
    top_earlybird_damer = get_top(table_earlybird_damer, alle_vinnere, settings["KLASSE_STRINGS"][7])

    # Printing all the top players in each category
    print_loop(top_herrer, table_herrer, f"Herrer Top: {settings['TOP_HERRER']}")
    print_loop(top_damer, table_damer, f"Damer Top: {settings['TOP_DAMER']}")
    print_loop(top_veteran_herrer, table_herrer, f"Veteran Herrer Top: {settings['VETERAN_HERRER']}")
    print_loop(top_veteran_damer, table_damer, f"Veteran Damer Top: {settings['VETERAN_DAMER']}")
    print_loop(top_U23_herrer, table_herrer, f"U23 Herrer TOP: {settings['U23_HERRER']}")
    print_loop(top_U23_damer, table_damer, f"U23 Damer Top: {settings['U23_DAMER']}")
    print_loop(top_earlybird_herrer, table_earlybird_herrer, f"Earlybird Herrer Top: {settings['EARLYBIRD_HERRER']}")
    print_loop(top_earlybird_damer, table_earlybird_damer, f"Earlybird Damer Top: {settings['EARLYBIRD_DAMER']}")

    # Save all top players in a file
    processed_tables = [
        top_herrer,
        top_damer,
        top_veteran_herrer,
        top_veteran_damer,
        top_U23_herrer,
        top_U23_damer,
        top_earlybird_herrer,
        top_earlybird_damer,
    ]

    filepath1 = save_tables(
        tables,
        processed_tables[:2],
        earlybird_tables,
        settings["RESULTAT_FINALISTER_DAMER_HERRER"],
    )
    filepath2 = save_tables(
        tables,
        processed_tables[2:],
        earlybird_tables,
        settings["RESULTAT_FINALISTER_16DELS_FINALISTER"],
        2,
    )
    filepath3 = save_tables(
        tables,
        processed_tables,
        earlybird_tables,
        settings["RESULTAT_FINALISTER_FULL_LISTE"],
    )

    # Format the excel files
    excel_format(
        filepath1,
        settings["BOLD_ROWS_HERRER_DAMER"],
        settings["BORDER_ROWS_HERRER_DAMER"],
    )
    excel_format(filepath2, settings["BOLD_ROWS_16DELS"])
    excel_format(
        filepath3,
        settings["BOLD_ROWS_FULL_LIST"],
        settings["BORDER_ROWS_HERRER_DAMER"],
    )


if __name__ == "__main__":
    main()
