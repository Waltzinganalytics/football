# 3. Racial scouting

**Is racial scouting real? 15 years of European recruitment from outside Europe + Diaspora in numbers**

This research looks at 15 seasons of arrivals (2011-12 to 2025-26) in twelve European leagues: the Top 5 (England, Spain, Italy, Germany, France) and the next 7 (Netherlands, Portugal, Belgium, Türkiye, Austria, Denmark, Scotland). It asks where clubs recruit from outside Europe, what the diaspora (players with a European and a non-European passport) looks like, and whether players from certain backgrounds are signed for certain positions.

The full article is in `Is racial scouting real.md`.

## What's in this folder

| Path | What it is |
|---|---|
| `Is racial scouting real.md` | The article |
| `code/scrape.py` | Fetches the Transfermarkt league transfer pages (12 leagues x 15 seasons) |
| `code/parse.py` | Parses those pages into one arrivals table and classifies every player as European, Non-European or Diaspora |
| `code/charts.py` | Shared helpers and charts T01-T32 |
| `code/charts2.py` | Charts T33-T75 (countries, regions, positions, like-for-like tests) |
| `code/charts3.py` | Charts T76-T77 (the within-country test: same European passport, different heritage) |
| `code/fog.py` | The Waltzing Analytics chart style |
| `visuals/` | All 77 charts |

## How to rebuild

Requires Python 3 with `pandas`, `numpy`, `matplotlib` and `beautifulsoup4`.

```bash
cd code
python3 scrape.py ../raw_html          # download the league transfer pages
python3 parse.py ../raw_html ../data   # writes data/arrivals_clean.csv
python3 charts.py && python3 charts2.py && python3 charts3.py   # writes visuals/
```

## Definitions

- **European**: every nationality the player holds is European.
- **Non-European**: no European nationality.
- **Diaspora**: one European and one non-European nationality (dual nationals).
- Positions are grouped into eight roles: GK, CB, FB, DM, CM, AM, Winger, Striker.
- Counts are moves (arrivals), not unique players, unless stated otherwise.

## Data

All data comes from Transfermarkt. The scraped pages and the derived CSVs are not included in this repository. Run the scripts above to rebuild them.

## License

The code is MIT licensed (see the repository root). Transfermarkt data is not covered by this license.

Marc Lamberts, Waltzing Analytics
