DEFAULT_URL = "https://www.bowlingres.no/turneringer/2026/oppdalstreffet/report/segment/17433/xx3"

# Filepaths
EARLYBIRD_HERRER_FILEPATH = "Data/earlybird_herrer.xlsx"
EARLYBIRD_DAMER_FILEPATH = "Data/earlybird_damer.xlsx"
RESULTAT_FINALISTER_DAMER_HERRER = "Resultat/finalister_herrer_damer"
RESULTAT_FINALISTER_16DELS_FINALISTER = "Resultat/finalister_veteran_u23_earlybird"
RESULTAT_FINALISTER_FULL_LISTE = "Resultat/finalister_full_liste"

# Player categories and the expected columnnames for the tables
KLASSE_STRINGS = ["herrer","damer","veteran_herrer","veteran_damer","u23_herrer","u23_damer","earlybird_herrer","earlybird_damer"]
HEADER_NAMES = ["#","Kl","Navn","Klubb","1","2","3","Sum","Snitt","Hcp","Total"]

# Top n players in each category
TOP_HERRER = 16
TOP_DAMER = 8
VETERAN_HERRER = 2
VETERAN_DAMER = 1
U23_HERRER = 2
U23_DAMER = 1
EARLYBIRD_HERRER = 4
EARLYBIRD_DAMER = 2

# Headerstrings for printing
HEADERS_STRINGS = [
    f"Herrer top {TOP_HERRER}",
    f"Damer top {TOP_DAMER}",
    f"Veteran Herrer top: {VETERAN_HERRER}",
    f"Veteran Damer top: {VETERAN_DAMER}",
    f"U23 Herrer top: {U23_HERRER}",
    f"U23 Damer top: {U23_DAMER}",
    f"Earlybird Herrer top: {EARLYBIRD_HERRER}",
    f"Earlybird Damer top: {EARLYBIRD_DAMER}",
]

# Excel Format rows
BOLD_ROWS_HERRER_DAMER = [1,3,21]
BORDER_ROWS_HERRER_DAMER = [7,11,15,19,23,25,27,29]
BOLD_ROWS_16DELS = [1,3,7,10,14,17,23]
BOLD_ROWS_FULL_LIST = [1,3,21,31,35,38,42,45,51]

tiebreaker="""
høyest score uten handicap
høyeste beste tellende puljestart uten handicap
Nest beste tellende puljestart uten handicap

hvis alt er likt, legg til tiebreakers i listen for manuell sjekking
"""