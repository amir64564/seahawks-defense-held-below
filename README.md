# Seahawks 2026 defense: held below average

Live app: https://amir64564.github.io/seahawks-defense-held-below/

A one-page data explorer for the 2026 Seattle Seahawks defense (poidh Base bounty #1569). The main idea: judge every opponent against itself.

- **Points allowed vs. the opponent's usual output.** For each game, the points the opponent scored on Seattle next to that opponent's average in its *other* 2026 games (Seattle games removed). Green = held below its norm, red = above.
- **How opponent drives ended.** Every opponent possession from ESPN's drive charts, stacked by result (punt, TD, FG, turnover, downs, missed FG). Click a game to list its drives in order.
- **Game log.** Sortable opponent box-score numbers: yards, pass/rush split, yards per play, third downs, red zone, sacks, turnovers.
- **Who made the plays.** Seattle defenders ranked by tackles, sacks, TFL, QB hits, passes defended or interceptions, summed from each game's box score.

## Data
All numbers come from ESPN's public NFL JSON endpoints (`site.api.espn.com/apis/site/v2/sports/football/nfl/...`): team schedules for scores and game summaries for box scores and drive charts. `python3 fetch_data.py` rebuilds `data.json` (standard library only). No API key.

Not affiliated with the Seahawks, the NFL or ESPN. Built by Amir (amir64564) with help from an AI agent. MIT licence.
