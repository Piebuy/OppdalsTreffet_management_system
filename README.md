# OppdalsTreffet Final Placing

## Overview
This project processes tournament data from BowlingRes for the OppdalsTreffet bowling tournament. Its purpose is to manage and or automate some of the manual work that has to be done by the tournament organizers.

## Tournament Rules Supported
- Each participant plays a 3-series pool.
- Players may enter as many pools as they want during the tournament, but only the three best pools count toward the leaderboard.
- The top male and female players in the main classes qualify for the final day.
- The remaining final-day spots are filled through a 16th-final round.
- Players eligible for the 16th final come from the following classes:
  - Veteran class
  - Under-23 (U23) class
  - Earlybird class
- If a player already qualifies for the final day through the main ranking, that player is not placed in the corresponding class for the 16th final. The next eligible player in that class advances instead.
- Tiebreakers are handled according to the tournament's defined rules.

## What the Project Does
- Reads and processes BowlingRes tournament data
- Calculates each player's best three pool results
- Builds the overall leaderboard
- Assigns players to their respective classes
- Determines who qualifies for the final day and who advances through the 16th final
- Applies tournament tiebreakers
- Exports leaderboard results to Excel files formatted for printing
- Classifying participants into age-groups through bowling.no database (user has to log into bowling.no account to use this feature)

## Additional Feature
- The project also includes a script that downloads the leaderboard once the earlybird period has ended. This allows organizers to track who qualifies as earlybirds and use that information when presenting the final-day leaderboard.
- download_earlybird_start.bat and start.bat are scripts to activate the .venv environment and run the download earlybird scrip and the main.py (leaderboard building script) for quick use

## Output
The program generates Excel files containing:
- Leaderboard results
- Class-based placements
- Print-ready formatting for tournament use
- Participants and their age class

## Result from tournament 2026
The results for the 2026 tournament is in the result folder.
All information is publicly available on BowlingRes' tournament page for this trournament
