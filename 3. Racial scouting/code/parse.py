"""Parse Transfermarkt league transfer pages into one arrivals table with origin classes."""
import re, sys, pathlib
import pandas as pd
from bs4 import BeautifulSoup

RAW, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
LEAGUE = {"GB1": ("Premier League", "England", "Top 5"), "ES1": ("LaLiga", "Spain", "Top 5"),
          "IT1": ("Serie A", "Italy", "Top 5"), "L1": ("Bundesliga", "Germany", "Top 5"),
          "FR1": ("Ligue 1", "France", "Top 5"), "NL1": ("Eredivisie", "Netherlands", "Next 7"),
          "PO1": ("Liga Portugal", "Portugal", "Next 7"), "BE1": ("Pro League", "Belgium", "Next 7"),
          "TR1": ("Süper Lig", "Türkiye", "Next 7"), "A1": ("Austrian Bundesliga", "Austria", "Next 7"),
          "DK1": ("Superliga", "Denmark", "Next 7"), "SC1": ("Scottish Premiership", "Scotland", "Next 7")}

EUROPE = set("""Albania|Andorra|Armenia|Austria|Azerbaijan|Belarus|Belgium|Bosnia-Herzegovina|Bulgaria|Croatia|Cyprus|
Czech Republic|Denmark|England|Estonia|Faroe Islands|Finland|France|Georgia|Germany|Gibraltar|Greece|Hungary|Iceland|Ireland|United Kingdom|Jersey|Guernsey|Isle of Man|
Israel|Italy|Kazakhstan|Kosovo|Latvia|Liechtenstein|Lithuania|Luxembourg|North Macedonia|Macedonia|Malta|Moldova|Monaco|
Montenegro|Netherlands|Northern Ireland|Norway|Poland|Portugal|Romania|Russia|San Marino|Scotland|Serbia|Slovakia|Slovenia|
Spain|Sweden|Switzerland|Türkiye|Turkey|Ukraine|Wales|Czechia|Serbia and Montenegro|Yugoslavia (Republic)|CSSR|UdSSR|Jugoslawien""".replace("\n", "").split("|"))
SSA = set("""Angola|Benin|Botswana|Burkina Faso|Burundi|Cameroon|Cape Verde|Central African Republic|Chad|Comoros|Congo|DR Congo|
Cote d'Ivoire|Djibouti|Equatorial Guinea|Eritrea|Ethiopia|Gabon|The Gambia|Gambia|Ghana|Guinea|Guinea-Bissau|Kenya|Lesotho|Liberia|
Madagascar|Malawi|Mali|Mauritania|Mauritius|Mozambique|Namibia|Niger|Nigeria|Rwanda|Senegal|Sierra Leone|Somalia|South Africa|
Southern Sudan|South Sudan|Réunion|Seychelles|Sao Tome and Principe|Tanzania|Togo|Uganda|Zambia|Zimbabwe|Mayotte|Reunion|Eswatini|Sudan""".replace("\n", "").split("|"))
MENA = set("Algeria|Egypt|Libya|Morocco|Tunisia|Iran|Iraq|Jordan|Lebanon|Palestine|Qatar|Saudi Arabia|Syria|United Arab Emirates|Kuwait|Bahrain|Oman|Yemen".split("|"))
CARIB = set("""Aruba|Barbados|Bermuda|Bonaire|Cuba|Curacao|Dominica|Dominican Republic|French Guiana|Grenada|Guadeloupe|Guyana|Haiti|
Jamaica|Martinique|Montserrat|Puerto Rico|Sint Maarten|St. Kitts & Nevis|St. Lucia|St. Vincent & Grenadinen|Suriname|Trinidad and Tobago|Antigua and Barbuda|Cayman Islands|Saint-Martin|Turks- and Caicosinseln""".replace("\n", "").split("|"))
SAM = set("Argentina|Bolivia|Brazil|Chile|Colombia|Ecuador|Paraguay|Peru|Uruguay|Venezuela".split("|"))
NCAM = set("Canada|Costa Rica|El Salvador|Guatemala|Honduras|Mexico|Nicaragua|Panama|United States|Belize".split("|"))
ASIA = set("Japan|Korea, South|Korea, North|China|Australia|New Zealand|Uzbekistan|Thailand|Vietnam|Indonesia|Philippines|India|Malaysia|Hong Kong|Kyrgyzstan|Tajikistan|Turkmenistan|Singapore|Fiji|New Caledonia|Tahiti|Chinese Taipei|Myanmar|Afghanistan|Timor-Leste|Pakistan|Hongkong|Laos|Bangladesh|Brunei Darussalam|Samoa".split("|"))
REG = [("Europe", EUROPE), ("Sub-Saharan Africa", SSA), ("North Africa / Middle East", MENA), ("Caribbean", CARIB),
       ("South America", SAM), ("North & Central America", NCAM), ("Asia & Oceania", ASIA)]


def region(c):
    if not c:
        return None
    for n, s in REG:
        if c in s:
            return n
    return "Unmapped"


def fee_eur(t):
    t = (t or "").replace(",", ".")
    m = re.search(r"€\s*([\d.]+)\s*(bn|m|k|Th\.)?", t, re.I)
    if not m:
        return 0.0
    v = float(m.group(1)); u = (m.group(2) or "").lower()
    return v * {"bn": 1e9, "m": 1e6, "k": 1e3, "th.": 1e3}.get(u, 1)


rows = []
for f in sorted(RAW.glob("*_*.html")):
    code, season = f.stem.split("_")
    lg, lc, block = LEAGUE[code]
    s = BeautifulSoup(f.read_text(encoding="utf-8"), "html.parser")
    for b in s.select("div.box"):
        h = b.select_one("h2"); tabs = b.select("table")
        if not h or not tabs:
            continue
        th = tabs[0].select_one("thead")
        if not th or not th.get_text(" ", strip=True).startswith("In"):
            continue
        club = h.get_text(strip=True)
        for tr in tabs[0].select("tbody tr"):
            td = tr.find_all("td", recursive=False)
            if len(td) < 9:
                continue
            a = td[0].select_one("a")
            nats = [i.get("title") for i in td[2].select("img") if i.get("title")]
            fc = td[7].select_one("img")
            fee_txt = td[8].get_text(" ", strip=True)
            prof = a.get("href", "") if a else ""
            pid = re.search(r"/spieler/(\d+)", prof)
            rows.append(dict(season=int(season), season_lbl=f"{season}-{str(int(season) + 1)[2:]}", league=lg,
                             league_country=lc, block=block, club=club,
                             player=a.get("title") or a.get_text(strip=True) if a else td[0].get_text(" ", strip=True),
                             player_id=int(pid.group(1)) if pid else None,
                             age=pd.to_numeric(td[1].get_text(strip=True), errors="coerce"),
                             nat1=nats[0] if nats else None, nat2=nats[1] if len(nats) > 1 else None,
                             position=td[3].get_text(" ", strip=True), mv_txt=td[5].get_text(" ", strip=True),
                             from_club=td[7].get_text(" ", strip=True), from_country=fc.get("title") if fc else None,
                             fee_txt=fee_txt, fee_eur=fee_eur(fee_txt)))
d = pd.DataFrame(rows)
d["is_return"] = d.fee_txt.str.contains("End of loan", case=False)
d["is_loan"] = d.fee_txt.str.contains("loan", case=False) & ~d["is_return"]
d["youth_own"] = d.from_club.str.contains(r"\b(?:U1\d|U2\d|B|II|Yth\.|Youth|Jong|Reserves)\b", regex=True) & (
    d.from_club.str.split().str[0] == d.club.str.split().str[0])
d["nat1_reg"], d["nat2_reg"] = d.nat1.map(region), d.nat2.map(region)
d["from_reg"] = d.from_country.map(region)
eu1, eu2 = d.nat1_reg.eq("Europe"), d.nat2_reg.eq("Europe")
ne1 = d.nat1_reg.notna() & ~eu1
ne2 = d.nat2_reg.notna() & ~eu2
d["player_type"] = "European"
d.loc[(eu1 & ne2) | (ne1 & eu2), "player_type"] = "Diaspora (European + non-European passport)"
d.loc[ne1 & (d.nat2.isna() | ne2), "player_type"] = "Non-European"
d["origin_country"] = d.nat1.where(~eu1 | d.nat2.isna(), d.nat2).where(d.player_type != "European", d.nat1)
d.loc[d.player_type.str.startswith("Diaspora"), "origin_country"] = d.nat2.where(ne2, d.nat1)
d["origin_region"] = d.origin_country.map(region)
d["source_club_outside_europe"] = d.from_reg.notna() & d.from_reg.ne("Europe")
arr = d[~d.is_return & ~d.youth_own].copy()
d.to_csv(OUT / "transfers_in_all_rows.csv", index=False)
arr.to_csv(OUT / "arrivals_clean.csv", index=False)
um = pd.concat([d.loc[d.nat1_reg.eq("Unmapped"), "nat1"], d.loc[d.nat2_reg.eq("Unmapped"), "nat2"],
                d.loc[d.from_reg.eq("Unmapped"), "from_country"]]).value_counts()
print(len(d), "rows", len(arr), "arrivals", "files", d.groupby(["league", "season"]).ngroups)
print("UNMAPPED", um.to_dict())
