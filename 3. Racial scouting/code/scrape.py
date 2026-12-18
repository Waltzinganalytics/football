"""Fetch Transfermarkt league transfer pages (all clubs, both windows) for 12 leagues x 15 seasons."""
import sys, time, random, pathlib, subprocess
RAW = pathlib.Path(sys.argv[1])
LEAGUES = {"GB1": "premier-league", "ES1": "laliga", "IT1": "serie-a", "L1": "bundesliga", "FR1": "ligue-1",
           "NL1": "eredivisie", "PO1": "liga-portugal", "BE1": "jupiler-pro-league", "TR1": "super-lig",
           "A1": "bundesliga", "DK1": "superliga", "SC1": "scottish-premiership"}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
for season in range(2011, 2026):
    for code, slug in LEAGUES.items():
        out = RAW / f"{code}_{season}.html"
        if out.exists() and out.stat().st_size > 200_000:
            continue
        url = f"https://www.transfermarkt.com/{slug}/transfers/wettbewerb/{code}/saison_id/{season}/s_w//leihe/1/intern/0"
        for attempt in range(3):
            r = subprocess.run(["curl", "-s", "-A", UA, "-H", "Accept-Language: en-US,en;q=0.9", "-o", str(out), "-w", "%{http_code}", url],
                               capture_output=True, text=True)
            ok = r.stdout == "200" and out.exists() and out.stat().st_size > 200_000
            print(code, season, r.stdout, out.stat().st_size if out.exists() else 0, flush=True)
            if ok:
                break
            time.sleep(20 * (attempt + 1))
        time.sleep(random.uniform(3, 6))
print("DONE")
