import pandas as pd
from Services.services import *

def main():
    """Downloads the earlybird tables from the website and saves them in the Data folder"""

    settings = load_settings()

    tables = get_all_tables(settings["DEFAULT_URL"])
    print(f"Found {len(tables)} tables\n")

    table_herrer = tables[0]
    table_damer = tables[1]
    table_junior = tables[2] # Not really used since junior cannot reach the final day through the 16-finale

    filepath_herrer = get_unique_filename(settings["EARLYBIRD_HERRER_FILEPATH"])
    filepath_damer = get_unique_filename(settings["EARLYBIRD_DAMER_FILEPATH"])

    table_herrer.to_excel(
                filepath_herrer,
                index=False
            )

    table_damer.to_excel(
                    filepath_damer,
                    index=False
                )

    excel_format(filepath_herrer)
    excel_format(filepath_damer)
    print(f"\nTables saved in {filepath_herrer} and {filepath_damer}")

if __name__=="__main__":
    main()