import pandas as pd
import sys
from services import *
from settings import *

#TODO: Change settings from py to yaml or something for reading and writing
#TODO: Change some of the var names to english

def main():
    url = DEFAULT_URL
    # Read tables from website
    tables = get_all_tables(url)
    print(f"Found {len(tables)} tables\n")

    table_herrer = fjern_uf(tables[0])
    table_damer = fjern_uf(tables[1])
    table_junior = fjern_uf(tables[2]) # Not really used since junior cannot reach the final day through the 16-finale

    if not check_headers(table_herrer):
        sys.exit()

    table_earlybird_herrer = pd.read_excel(EARLYBIRD_HERRER_FILEPATH)
    table_earlybird_herrer = fjern_uf(table_earlybird_herrer)

    table_earlybird_damer = pd.read_excel(EARLYBIRD_DAMER_FILEPATH)
    table_earlybird_damer = fjern_uf(table_earlybird_damer)

    earlybird_tables = [table_earlybird_herrer,table_earlybird_damer]

    # Finding all the top players in each category
    alle_vinnere = []

    top_herrer = get_top(table_herrer,alle_vinnere,KLASSE_STRINGS[0])
    top_damer = get_top(table_damer,alle_vinnere,KLASSE_STRINGS[1])

    top_veteran_herrer = get_top(table_herrer,alle_vinnere,KLASSE_STRINGS[2])
    top_veteran_damer =  get_top(table_damer,alle_vinnere,KLASSE_STRINGS[3])
    top_U23_herrer =  get_top(table_herrer,alle_vinnere,KLASSE_STRINGS[4])
    top_U23_damer =  get_top(table_damer,alle_vinnere,KLASSE_STRINGS[5])
    top_earlybird_herrer = get_top(table_earlybird_herrer,alle_vinnere,KLASSE_STRINGS[6])
    top_earlybird_damer = get_top(table_earlybird_damer,alle_vinnere,KLASSE_STRINGS[7])

    # Printing all the top players in each category
    print_loop(top_herrer, table_herrer,f"Herrer Top: {TOP_HERRER}")
    print_loop(top_damer,table_damer,f"Damer Top: {TOP_DAMER}")
    print_loop(top_veteran_herrer, table_herrer,f"Veteran Herrer Top: {VETERAN_HERRER}")
    print_loop(top_veteran_damer, table_damer,f"Veteran Damer Top: {VETERAN_DAMER}")
    print_loop(top_U23_herrer, table_herrer,f"U23 Herrer TOP: {U23_HERRER}")
    print_loop(top_U23_damer,table_damer,f"U23 Damer Top: {U23_DAMER}")
    print_loop(top_earlybird_herrer,table_earlybird_herrer,f"Earlybird Herrer Top: {EARLYBIRD_HERRER}")
    print_loop(top_earlybird_damer,table_earlybird_damer,f"Earlybird Damer Top: {EARLYBIRD_DAMER}")

    # Save all top players in a file
    processed_tables = [top_herrer,top_damer,top_veteran_herrer,top_veteran_damer,top_U23_herrer,top_U23_damer,top_earlybird_herrer,top_earlybird_damer]
    file_types = ["excel","word","pdf"]

    save_tables(tables,processed_tables[:2],earlybird_tables,RESULTAT_FINALISTER_DAMER_HERRER) # Saves the two first categories in a single file
    save_tables(tables,processed_tables[2:],earlybird_tables,RESULTAT_FINALISTER_16DELS_FINALISTER,2) # Saves the rest of the categories in a different file
    save_tables(tables,processed_tables,earlybird_tables,RESULTAT_FINALISTER_FULL_LISTE) # Saves all categories in a single file

    # Format the excel files
    excel_format(RESULTAT_FINALISTER_DAMER_HERRER,BOLD_ROWS_HERRER_DAMER,BORDER_ROWS_HERRER_DAMER)
    excel_format(RESULTAT_FINALISTER_16DELS_FINALISTER,BOLD_ROWS_16DELS)
    excel_format(RESULTAT_FINALISTER_FULL_LISTE,BOLD_ROWS_FULL_LIST,BORDER_ROWS_HERRER_DAMER)

if __name__=="__main__":
    main()
