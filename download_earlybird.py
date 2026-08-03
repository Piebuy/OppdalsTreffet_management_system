import pandas as pd
from services import *
from settings import *


def main():
    tables = get_all_tables(DEFAULT_URL)
    print(f"Found {len(tables)} tables\n")

    table_herrer = tables[0]
    table_damer = tables[1]
    table_junior = tables[2] # Not really used since junior cannot reach the final day through the 16-finale

    table_herrer.to_excel(
                EARLYBIRD_HERRER_FILEPATH,
                index=False
            )

    table_damer.to_excel(
                    EARLYBIRD_DAMER_FILEPATH,
                    index=False
                )

    print("Tables saved in the Data folder")

if __name__=="__main__":
    main()