#!/usr/bin/env python3
"""Public directory scraper: Shopify agency listings from Google Maps.
Writes out/places-<run>.jsonl (one JSON object per query). No credentials."""
import json, os, re, sys, time
CITIES = {
 "US": ["New York","Los Angeles","Chicago","Austin","Miami","Seattle","Denver","Atlanta","Dallas","San Francisco","Boston","Portland","Nashville","Phoenix","San Diego","Las Vegas","Charlotte","Minneapolis","Detroit","Houston","Philadelphia","Washington DC","Salt Lake City","Kansas City","Columbus","Indianapolis","Raleigh","Tampa","Orlando","Sacramento","Pittsburgh", "St Louis", "Cincinnati", "Cleveland", "Baltimore", "Richmond", "Milwaukee", "Oklahoma City", "Louisville", "Memphis", "Buffalo", "Tucson", "Albuquerque", "Omaha", "Tulsa", "Wichita", "Scottsdale", "Plano", "Durham", "Madison"],
 "CA": ["Toronto","Vancouver","Montreal","Calgary","Ottawa","Edmonton","Winnipeg","Quebec City","Hamilton","Halifax","Victoria", "Kelowna", "Saskatoon", "Regina", "London Ontario", "Kitchener"],
 "AE": ["Dubai","Abu Dhabi","Sharjah","Ajman", "Ras Al Khaimah"],
 "EU": ["London","Manchester","Birmingham","Leeds","Bristol","Edinburgh","Glasgow","Berlin","Munich","Hamburg","Amsterdam","Rotterdam","Paris","Lyon","Madrid","Barcelona","Milan","Stockholm","Copenhagen","Dublin","Warsaw","Lisbon","Vienna","Zurich","Brussels","Frankfurt","Cologne","Utrecht","Oslo","Helsinki","Prague","Budapest","Athens","Rome","Valencia","Porto","Antwerp","Gothenburg","Aarhus","Liverpool","Sheffield","Cardiff","Belfast","Newcastle", "Nottingham", "Southampton", "Brighton", "Oxford", "Cambridge", "York", "Aberdeen", "Cork", "Galway", "Ghent", "Eindhoven", "Dusseldorf", "Stuttgart", "Leipzig", "Dresden", "Nuremberg", "Hanover", "Malaga", "Seville", "Bilbao", "Turin", "Bologna", "Florence", "Krakow", "Gdansk", "Wroclaw", "Bratislava", "Ljubljana", "Zagreb", "Tallinn", "Riga", "Vilnius", "Reykjavik", "Bergen", "Malmo"],
 "AU": ["Sydney","Melbourne","Brisbane","Perth","Adelaide","Gold Coast","Canberra","Hobart","Newcastle NSW", "Wollongong", "Geelong", "Sunshine Coast"],
 "NZ": ["Auckland","Wellington","Christchurch","Hamilton NZ","Tauranga","Dunedin", "Palmerston North", "Nelson"],
}
TERMS = ["shopify agency in {c}", "shopify experts in {c}", "shopify developer in {c}", "shopify design agency in {c}", "shopify plus agency in {c}"]
LOCAL = [("Shopify Agentur Berlin","EU","Berlin"),("Shopify Agentur München","EU","Munich"),("agence Shopify Paris","EU","Paris"),("agencia Shopify Madrid","EU","Madrid"),("agencia Shopify Barcelona","EU","Barcelona"),("agenzia Shopify Milano","EU","Milan"),("Shopify bureau Amsterdam","EU","Amsterdam"),("Shopify Agentur Hamburg","EU","Hamburg"),("Shopify Agentur Frankfurt","EU","Frankfurt"),("Shopify Agentur Köln","EU","Cologne"),("Shopify Agentur Wien","EU","Vienna"),("Shopify Agentur Zürich","EU","Zurich"),("agence Shopify Lyon","EU","Lyon"),("agence Shopify Bruxelles","EU","Brussels"),("agencia Shopify Valencia","EU","Valencia"),("agencia Shopify Lisboa","EU","Lisbon"),("agenzia Shopify Roma","EU","Rome"),("agenzia Shopify Torino","EU","Turin"),("Shopify bureau Rotterdam","EU","Rotterdam"),("Shopify bureau Utrecht","EU","Utrecht"),("Shopify byrå Stockholm","EU","Stockholm"),("Shopify bureau København","EU","Copenhagen"),("agencja Shopify Warszawa","EU","Warsaw"),("agencja Shopify Kraków","EU","Krakow"),("Shopify agentura Praha","EU","Prague"),("Shopify ügynökség Budapest","EU","Budapest")]

def build_queries():
    qs=[]
    # interleave regions/terms so rotation covers all markets evenly
    maxlen=max(len(v) for v in CITIES.values())
    for term in TERMS:
        for i in range(maxlen):
            for region,cities in CITIES.items():
                if i < len(cities):
                    c=cities[i]; qs.append((term.format(c=c), region, c))
    qs.extend(LOCAL)
    # 2026-12-29 widening, appended AFTER the original block so
    # existing indices/rotation state stay valid: new terms over
    # existing + second-tier cities, new local-language queries.
    new_cities = {
     "US": ["Boise","Fresno","Mesa","Colorado Springs","Virginia Beach","Oakland","Bakersfield","Arlington","Baton Rouge","Stockton","Lexington","Henderson","Riverside","Santa Ana","Corpus Christi","Greensboro","Newark","Lincoln","Irvine","Toledo","Fort Wayne","Jersey City","Laredo","Lubbock","Garland","Glendale","Hialeah","Reno","Gilbert","Fremont","Spokane","Rochester","Des Moines","Modesto","Fayetteville","Tacoma","Oxnard","Fontana","Moreno Valley","Huntington Beach","Augusta","Grand Rapids","Huntsville","Little Rock","Akron","Knoxville","Worcester","Chattanooga","Providence","Oceanside","Garden Grove","Rancho Cucamonga","Santa Rosa","Vancouver WA","Springfield","Pembroke Pines","Salem","Eugene","Corona","Palmdale","Salinas","Pasadena","Rockford","Joliet","Paterson","Torrance","Bridgeport","Hayward","McKinney","Mesquite","Killeen","Naperville","Alexandria","Sunnyvale","Hollywood","Lakewood","Escondido","Savannah","Clarksville","Orange","Daytona Beach","Pomona","Fullerton","Frisco","McAllen","Hampton","Warren","Bellevue","West Valley City","Columbia SC","Overland Park","Sterling Heights","New Haven","Miramar","Waco","Thousand Oaks","Cedar Rapids","Visalia","Topeka","Elizabeth","Gainesville","Roseville","Thornton","Richardson","Simi Valley","Concord","Hartford","Kent","Santa Clara","Lafayette","Midland","Surprise","Denton","Victorville","Evansville","Santa Maria","Abilene","Athens GA","Vallejo","Lansing","Ann Arbor","Allentown","Beaumont","Independence","Provo","Norman","Berkeley","Cambridge MA","Rochester MN","Costa Mesa","Murfreesboro","Clearwater","West Covina","Miami Gardens","El Monte","Carlsbad","Fairfield","High Point","Billings","Lowell","Manchester NH","Antioch","Inglewood","Murrieta","Odessa","Downey","Clovis","Pueblo","Elgin","Sandy","Waterbury","Gresham","Centennial","Boulder","Westminster","Arvada","Rialto","Everett","Palm Bay","College Station","Broken Arrow","Sparks","Wichita Falls","Green Bay","Daly City","Meridian","League City","Tyler","Lewisville","Davie","Sandy Springs","Lakeland","Renton","Pearland","Allen","Cary","Round Rock","Davenport","Erie","Santa Barbara","Edison","Vacaville","San Mateo","Hesperia","Kenosha","South Bend","Carrollton","Yakima","Kalamazoo","El Cajon","Orem","Largo","Lynn","Temecula","Bend","Lancaster","Rock Hill","Quincy","Sunrise","Coral Springs","Palm Coast","Tuscaloosa","Bend OR","Medford","Bellingham","Olympia","Yakima WA","Kennewick","Richland","Auburn WA","Federal Way","Kirkland","Redmond","Shoreline","Burien","Lacey","Puyallup","Lakewood WA","Bothell","Issaquah","Sammamish","Maple Valley","Covington WA"],
     "CA": ["Brampton","Surrey","Laval","Markham","Vaughan","Gatineau","Longueuil","Burnaby","Regina","Richmond BC","Oakville","Burlington","Oshawa","Sherbrooke","Saguenay","Levis","Abbotsford","Coquitlam","Trois-Rivieres","Guelph","Whitby","Cambridge Ontario","Milton","St Catharines","Ajax","Delta","Chatham-Kent","Brantford","Red Deer","Kamloops","Nanaimo","Lethbridge","Thunder Bay","Saint John","Moncton","Fredericton","Charlottetown","St Johns"],
     "AE": ["Al Ain","Fujairah","Ras al Khaimah"],
     "EU": ["Newcastle","Nottingham","Southampton","Brighton","Oxford","Cambridge","York","Aberdeen","Inverness","Exeter","Norwich","Leicester","Coventry","Hull","Bradford","Stoke-on-Trent","Wolverhampton","Derby","Swansea","Milton Keynes","Northampton","Reading","Luton","Dudley","Newport","Preston","Sunderland","Walsall","Bournemouth","Southend","Swindon","Huddersfield","Poole","Middlesbrough","Blackpool","Bolton","Stockport","Telford","Dortmund","Essen","Bremen","Duisburg","Bochum","Wuppertal","Bielefeld","Bonn","Munster","Mannheim","Augsburg","Wiesbaden","Gelsenkirchen","Monchengladbach","Braunschweig","Chemnitz","Kiel","Aachen","Halle","Magdeburg","Freiburg","Krefeld","Lubeck","Oberhausen","Erfurt","Mainz","Rostock","Kassel","Hagen","Potsdam","Saarbrucken","Hamm","Mulheim","Herne","Ludwigshafen","Leverkusen","Oldenburg","Osnabruck","Solingen","Heidelberg","Neuss","Darmstadt","Paderborn","Regensburg","Ingolstadt","Wurzburg","Furth","Ulm","Heilbronn","Pforzheim","Wolfsburg","Offenbach","Gottingen","Bottrop","Trier","Recklinghausen","Reutlingen","Bremerhaven","Koblenz","Bergisch Gladbach","Jena","Remscheid","Erlangen","Moers","Siegen","Hildesheim","Salzgitter","Cottbus","Kaiserslautern","Schwerin","Witten","Gera","Iserlohn","Tubingen","Giessen","Flensburg","Ratingen","Hanau","Esslingen","Ludwigsburg","Konstanz","Worms","Marburg","Delmenhorst","Wilhelmshaven","Viersen","Rheine","Lippstadt","Detmold","Dormagen","Bayreuth","Aschaffenburg","Bamberg","Kempten","Plauen","Gutersloh","Weimar","Neubrandenburg","Greifswald","Stralsund","Passau","Friedrichshafen","Schweinfurt","Offenburg","Heidenheim","Rosenheim","Bad Kreuznach","Wesel","Frankfurt Oder","Bordeaux","Nantes","Toulouse","Nice","Strasbourg","Montpellier","Lille","Rennes","Reims","Toulon","Grenoble","Dijon","Angers","Nimes","Clermont-Ferrand","Le Mans","Aix-en-Provence","Brest","Tours","Amiens","Limoges","Annecy","Perpignan","Besancon","Orleans","Rouen","Mulhouse","Caen","Nancy","Avignon","Poitiers","Versailles","Pau","La Rochelle","Calais","Antibes","Beziers","Colmar","Bourges","Dunkerque","Saint-Etienne","Valence FR","Quimper","Vannes","Lorient","Saint-Nazaire","Hyeres","Chartres","Beauvais","Cholet","La Seyne-sur-Mer","Frejus","Arles","Laval FR","Belfort","Evreux","Brive-la-Gaillarde","Auxerre","Charleville-Mezieres","Boulogne-sur-Mer","Saint-Brieuc","Bayonne","Castres","Antibes","Montauban","Niort","Chambery","Lorient","Saint-Quentin","Beziers","La Rochelle","Calais","Antibes","Beziers","Colmar","Bourges","Dunkerque"],
     "AU": ["Toowoomba","Ballarat","Bendigo","Albury","Launceston","Mackay","Rockhampton","Bunbury","Coffs Harbour","Bundaberg","Wagga Wagga","Hervey Bay","Mildura","Shepparton","Port Macquarie","Gladstone","Traralgon","Tamworth","Nowra","Bathurst","Dubbo","Geraldton","Kalgoorlie","Albany","Warrnambool","Devonport","Burnie","Lismore","Armidale","Griffith","Goulburn","Orange NSW","Busselton","Karratha","Whyalla","Port Lincoln","Mount Gambier","Horsham","Wodonga","Wangaratta","Echuca","Swan Hill","Sale","Bairnsdale","Warragul","Morwell"],
     "NZ": ["Rotorua","New Plymouth","Whangarei","Invercargill","Hastings","Napier","Porirua","Upper Hutt","Lower Hutt","Gisborne","Timaru","Blenheim","Taupo","Masterton","Levin","Ashburton","Whakatane","Greymouth","Oamaru","Tokoroa","Feilding","Cambridge NZ","Te Awamutu","Pukekohe","Rangiora","Rolleston","Kaiapoi","Queenstown","Wanaka","Alexandra","Cromwell","Gore","Balclutha","Mosgiel"],
    }
    for reg in new_cities:
        seen=set(); ded=[]
        for c in new_cities[reg]:
            if c not in seen and c not in CITIES.get(reg,[]):
                seen.add(c); ded.append(c)
        new_cities[reg]=ded
    merged={reg: CITIES.get(reg,[])+new_cities.get(reg,[])
            for reg in set(CITIES)|set(new_cities)}
    for term in ("shopify plus partner in {c}",
                 "shopify web design agency in {c}",
                 "shopify migration agency in {c}"):
        maxlen=max(len(v) for v in merged.values())
        for i in range(maxlen):
            for region,cities in merged.items():
                if i < len(cities):
                    c=cities[i]
                    qs.append((term.format(c=c), region, c))
    qs.extend([
        ("Shopify Agentur Stuttgart","EU","Stuttgart"),
        ("Shopify Agentur Dusseldorf","EU","Dusseldorf"),
        ("agence Shopify Bordeaux","EU","Bordeaux"),
        ("agence Shopify Nantes","EU","Nantes"),
        ("agencia Shopify Sevilla","EU","Seville"),
        ("agenzia Shopify Bologna","EU","Bologna"),
        ("Shopify bureau Eindhoven","EU","Eindhoven"),
        ("Shopify byra Goteborg","EU","Gothenburg"),
        ("agencja Shopify Gdansk","EU","Gdansk"),
        ("Shopify agentura Brno","EU","Brno")])
    return qs

def maps_scrape_queries(page, query, delay=4.0, max_results=300,
                        known_place_keys=None, out_stats=None):
    """One Maps query -> list of {company, website, niche, market,
    phone}. Adapted from scripts/maps_scrape.py (Playwright, no key).
    Raises RuntimeError on a Google block page or a feed that never
    loaded, so the caller does NOT mark the combo done.

    Completeness (2026-12-15 audit, user order: no company in an
    included city may be skipped): the old max_results=40 cap
    truncated big-city queries, and already-known places counted
    toward that 40, so new companies past the first 40 cards were
    never even seen. Now the feed scrolls to exhaustion (stale
    rounds / end-of-list), max_results=300 is only a safety bound,
    and known places are skipped at visit time without eating the
    new-company budget. out_stats, if given, receives found_total,
    skipped_known and truncated so completeness is measurable."""
    import random
    import re as _re
    from urllib.parse import quote_plus
    from playwright.sync_api import TimeoutError as PWTimeout
    BLOCK_MARKERS = ("unusual traffic", "not a robot", "recaptcha",
                     "our systems have detected", "/sorry/")
    FEATURE_RE = _re.compile(r"(0x[0-9a-fA-F]+:0x[0-9a-fA-F]+)")
    ICON_RE = _re.compile(r"[\ue000-\uf8ff\u200b\ufeff]")

    def clean(t):
        t = ICON_RE.sub("", t or "")
        return " ".join(ln.strip() for ln in t.splitlines() if ln.strip()).strip()

    def pause(mult=1.0):
        time.sleep(max(0.2, delay * mult * random.uniform(0.7, 1.4)))

    def check_blocked():
        if "/sorry/" in (page.url or "").lower():
            raise RuntimeError("Google block page")
        try:
            body = (page.inner_text("body", timeout=3000) or "").lower()
        except Exception:
            return
        if any(m in body for m in BLOCK_MARKERS):
            raise RuntimeError("Google unusual-traffic / CAPTCHA page")

    def text(sel):
        try:
            loc = page.locator(sel)
            if loc.count():
                return clean(loc.first.inner_text(timeout=2500) or "")
        except Exception:
            pass
        return ""

    def attr(sel, name):
        try:
            loc = page.locator(sel)
            if loc.count():
                return (loc.first.get_attribute(name) or "").strip()
        except Exception:
            pass
        return ""

    page.goto(f"https://www.google.com/maps/search/{quote_plus(query)}",
              wait_until="domcontentloaded")
    pause()
    try:
        for label in ("Reject all", "Accept all"):
            btn = page.get_by_role("button", name=label)
            if btn.count() and btn.first.is_visible():
                btn.first.click()
                pause()
                break
    except Exception:
        pass
    check_blocked()
    try:
        page.wait_for_selector('div[role="feed"], h1', timeout=15000)
    except PWTimeout:
        pass
    check_blocked()
    feed = page.locator('div[role="feed"]')
    found = {}
    if not feed.count():
        # Single-result query: Maps redirects straight to the place
        # page (no feed). The old code returned [] and the combo
        # was marked done, losing that company. Genuine zero
        # results say so in the body; anything else is a load
        # failure and must be retried, not marked done.
        if "/maps/place/" in (page.url or "") and text("h1"):
            found[page.url] = ""
        else:
            try:
                body = (page.inner_text("body", timeout=3000)
                        or "").lower()
            except Exception:
                body = ""
            if "no results" not in body and "couldn't find" not in body:
                raise RuntimeError("Maps feed not loaded")
    if feed.count():
        last_count, stale = -1, 0
        while len(found) < max_results and stale < 6:
            cards = page.locator('div[role="feed"] a[href*="/maps/place/"]')
            for i in range(cards.count()):
                try:
                    href = cards.nth(i).get_attribute("href") or ""
                    if href and href not in found:
                        # Card text only a name fallback; reading it
                        # for hundreds of cards made exhaustion
                        # scrolls crawl (2026-12-15). h1 on the
                        # place page is the name source.
                        found[href] = ""
                except Exception:
                    continue
                if len(found) >= max_results:
                    break
            if len(found) == last_count:
                stale += 1
            else:
                stale = 0
            last_count = len(found)
            try:
                feed_text = feed.evaluate(
                    "el => el.textContent.slice(-600)") or ""
            except Exception:
                feed_text = ""
            if "reached the end" in feed_text.lower():
                break
            try:
                feed.evaluate("el => el.scrollBy(0, el.scrollHeight)")
            except Exception:
                break
            pause(0.7)
    records = []
    known = known_place_keys or set()
    skipped_known = 0
    if out_stats is not None:
        out_stats["found_total"] = len(found)
        out_stats["truncated"] = len(found) >= max_results
    for url, card_text in list(found.items()):
        _m = FEATURE_RE.search(url or "")
        if _m and _m.group(1).lower() in known:
            # Already in Directory: visiting the place page only to
            # dedupe it away cost ~5s each (2026-12-15 fuel fix).
            skipped_known += 1
            continue
        pause(0.3)
        try:
            page.goto(url, wait_until="domcontentloaded")
            pause(0.5)
            check_blocked()
            try:
                page.wait_for_selector("h1", timeout=6000)
            except PWTimeout:
                pass
            name = text("h1")
            category = text('button[jsaction*="category"]') or text('span[jsaction*="category"]')
            address = text('button[data-item-id="address"]')
            phone = text('button[data-item-id^="phone:tel:"]')
            website = attr('a[data-item-id="authority"]', "href") or text('a[data-item-id="authority"]')
            if card_text and not name:
                lines = [ln.strip() for ln in card_text.splitlines() if ln.strip()]
                if lines:
                    name = lines[0]
            m = FEATURE_RE.search(url or "")
            place_key = m.group(1).lower() if m else ""
            records.append({"company": name, "website": website or "",
                            "niche": "", "market": address or "",
                            "phone": phone or "", "source": "maps:direct",
                            "place_key": place_key})
        except RuntimeError:
            raise
        except Exception:
            continue
    if out_stats is not None:
        out_stats["skipped_known"] = skipped_known
    return records

def scrape_one(arg):
    idx, query, region, city = arg
    from playwright.sync_api import sync_playwright
    t0=time.time()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            ctx=browser.new_context(locale="en-GB", user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
            ctx.route("**/*", lambda r: r.abort() if r.request.resource_type in ("image","media","font") else r.continue_())
            page=ctx.new_page(); page.set_default_timeout(30000)
            stats={}
            recs=maps_scrape_queries(page, query, delay=1.5, out_stats=stats)
            browser.close()
        for r in recs: r.update(query=query, region=region, city=city)
        return {"idx":idx,"query":query,"region":region,"city":city,"ok":True,"places":len(recs),
                "with_web":sum(1 for r in recs if r.get("website")),"stats":stats,
                "secs":round(time.time()-t0,1),"recs":recs}
    except Exception as e:
        return {"idx":idx,"query":query,"region":region,"city":city,"ok":False,
                "error":f"{type(e).__name__}: {e}","secs":round(time.time()-t0,1),"recs":[]}

def main():
    import multiprocessing as mp
    batch=int(os.environ.get("BATCH","36"))*2
    qs=build_queries()
    # deterministic rotation: each 3h slot advances by batch, full cycle ~1.75 days
    slot=int(time.time()//10800)
    state_next=None
    try:
        state_next=int(json.load(open("out/state.json"))["next"])
    except Exception:
        pass
    start=int(os.environ.get("START", str(state_next if state_next is not None else (slot*batch)%len(qs))))%len(qs)
    todo=[((start+i)%len(qs),)+qs[(start+i)%len(qs)] for i in range(batch)]
    print(f"queries total {len(qs)} batch {batch} start {start}",flush=True)
    os.makedirs("out",exist_ok=True)
    run=os.environ.get("GITHUB_RUN_ID",str(int(time.time())))
    path=f"out/places-{run}.jsonl"; ok=0
    with open(path,"w") as out, mp.Pool(3) as pool:
        for res in pool.imap_unordered(scrape_one,todo):
            out.write(json.dumps(res)+"\n"); out.flush(); ok+=bool(res["ok"])
            print(res["idx"],res["query"],"ok",res["ok"],"places",res.get("places","-"),res.get("error",""),flush=True)
    json.dump({"next":(start+batch)%len(qs)}, open("out/state.json","w"))
    print(f"DONE ok {ok}/{batch} -> {path}",flush=True)
    return 0 if ok else 1

if __name__=="__main__":
    sys.exit(main())
