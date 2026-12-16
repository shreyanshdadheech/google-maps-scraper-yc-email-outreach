"""Maps Lead Finder: thousands of local businesses from Google's official Places API (New), plus public emails
from each business's own website. One file, Python 3.9+, no installs.

Quick start
  1. Put your Google API key in key.txt (see README.md, takes 5 minutes, Google gives free monthly usage).
  2. python lead_finder.py --query "real estate agency" --city "Dubai"
  3. Open leads_<query>_<city>.csv in Excel or Google Sheets.

Useful options
  --max 2000          stop after this many businesses
  --max-requests 400  hard cap on paid Google calls (protects your bill)
  --no-emails         skip the website email step
  --demo              offline test run with sample data (no key, no internet needed)
"""
import argparse, concurrent.futures as cf, csv, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://places.googleapis.com/v1/places:searchText"
FIELDS = ("places.id,places.displayName,places.formattedAddress,places.nationalPhoneNumber,places.internationalPhoneNumber,"
          "places.websiteUri,places.rating,places.userRatingCount,places.googleMapsUri,places.businessStatus,places.primaryTypeDisplayName,nextPageToken")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MapsLeadFinder/1.0"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,24}")
BAD_EMAIL = re.compile(r"\.(png|jpe?g|gif|webp|svg|css|js)$|example\.|sentry|wixpress|domain\.com|email\.com|yourname|@2x|godaddy|placeholder", re.I)
HERE = os.path.dirname(os.path.abspath(__file__))


class Google:
    def __init__(self, key, max_requests, cache_path, demo=False):
        self.key, self.max, self.calls, self.demo = key, max_requests, 0, demo
        self.cache_path = cache_path
        self.cache = {}
        if os.path.exists(cache_path):
            for line in open(cache_path, encoding="utf-8"):
                k, v = line.rstrip("\n").split("\t", 1)
                self.cache[k] = json.loads(v)

    def search(self, body, fields=FIELDS):
        ck = json.dumps(body, sort_keys=True) + "|" + fields
        if ck in self.cache:
            return self.cache[ck]
        if self.demo:
            data = demo_response(body)
        else:
            if self.calls >= self.max:
                raise RuntimeError(f"stopped at --max-requests {self.max} (raise it if you want more)")
            req = urllib.request.Request(API, json.dumps(body).encode(), {
                "Content-Type": "application/json", "X-Goog-Api-Key": self.key, "X-Goog-FieldMask": fields})
            for attempt in range(4):
                try:
                    data = json.load(urllib.request.urlopen(req, timeout=40)); break
                except urllib.error.HTTPError as e:
                    msg = e.read().decode("utf-8", "replace")[:400]
                    if e.code in (429, 500, 503) and attempt < 3:
                        time.sleep(2 * (attempt + 1)); continue
                    raise SystemExit(f"Google API error {e.code}: {msg}\nCheck key.txt and that 'Places API (New)' is enabled with billing on.")
            self.calls += 1
        self.cache[ck] = data
        with open(self.cache_path, "a", encoding="utf-8") as f:
            f.write(ck + "\t" + json.dumps(data) + "\n")
        return data


def city_box(g, city):
    d = g.search({"textQuery": city, "pageSize": 1}, "places.displayName,places.viewport,places.location")
    p = (d.get("places") or [None])[0]
    if not p or "viewport" not in p:
        raise SystemExit(f"Could not find the area for '{city}'. Try a fuller name, like 'Dubai, UAE'.")
    v = p["viewport"]
    return v["low"]["latitude"], v["low"]["longitude"], v["high"]["latitude"], v["high"]["longitude"]


def search_cell(g, query, box, depth, out, args, stats):
    """Search one rectangle. If it is full (60 results = Google's cap), split it into 4 and go deeper."""
    if len(out) >= args.max:
        return
    lo_lat, lo_lng, hi_lat, hi_lng = box
    body = {"textQuery": query, "pageSize": 20,
            "locationRestriction": {"rectangle": {"low": {"latitude": lo_lat, "longitude": lo_lng}, "high": {"latitude": hi_lat, "longitude": hi_lng}}}}
    got, token = 0, None
    for _ in range(3):
        b = dict(body, pageToken=token) if token else body
        d = g.search(b)
        for p in d.get("places", []):
            got += 1
            if p["id"] not in out and p.get("businessStatus", "OPERATIONAL") == "OPERATIONAL":
                out[p["id"]] = p
        token = d.get("nextPageToken")
        if not token:
            break
    stats["cells"] += 1
    print(f"  cell depth {depth}: {got} results, total unique {len(out)}, Google calls {g.calls}", flush=True)
    if got >= 60 and depth < args.depth and len(out) < args.max:
        mid_lat, mid_lng = (lo_lat + hi_lat) / 2, (lo_lng + hi_lng) / 2
        for sub in [(lo_lat, lo_lng, mid_lat, mid_lng), (lo_lat, mid_lng, mid_lat, hi_lng), (mid_lat, lo_lng, hi_lat, mid_lng), (mid_lat, mid_lng, hi_lat, hi_lng)]:
            search_cell(g, query, sub, depth + 1, out, args, stats)


def fetch(url, limit=400_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=12) as r:
        if "html" not in (r.headers.get("Content-Type") or "html"):
            return ""
        return r.read(limit).decode("utf-8", "replace")


def emails_for(site):
    """Public emails from the business's own website: home page, then contact and about pages on the same domain."""
    if not site:
        return ""
    found, seen = [], set()
    try:
        base = urllib.parse.urlsplit(site)
        root = f"{base.scheme}://{base.netloc}"
        pages = [site]
        home = fetch(site)
        links = re.findall(r'href=["\']([^"\']+)["\']', home, re.I)
        for l in links:
            if re.search(r"contact|about|team|reach", l, re.I):
                u = urllib.parse.urljoin(root + "/", l)
                if urllib.parse.urlsplit(u).netloc == base.netloc and u not in pages:
                    pages.append(u)
        for extra in ("/contact", "/contact-us", "/about"):
            if len(pages) < 4 and root + extra not in pages:
                pages.append(root + extra)
        texts = [home]
        for u in pages[1:4]:
            try: texts.append(fetch(u))
            except Exception: pass
        for t in texts:
            t = html.unescape(t).replace("\\u003e", " ").replace("\\u003c", " ").replace("u003e", " ").replace("u003c", " ").replace("\\/", "/").replace("\\", " ")
            t = re.sub(r"\s*[\[\(\{]\s*at\s*[\]\)\}]\s*", "@", t, flags=re.I)
            t = re.sub(r"\s*[\[\(\{]\s*dot\s*[\]\)\}]\s*", ".", t, flags=re.I)
            for e in EMAIL_RE.findall(t) + re.findall(r"mailto:([^\"'?>\s]+)", t, re.I):
                e = e.strip(".").lower()
                if e not in seen and not BAD_EMAIL.search(e):
                    seen.add(e); found.append(e)
    except Exception:
        pass
    return "; ".join(found[:5])


def main():
    ap = argparse.ArgumentParser(description="Find local businesses + public emails (Google Places API, official).")
    ap.add_argument("--query", required=True, help='what to find, e.g. "real estate agency"')
    ap.add_argument("--city", required=True, help='where, e.g. "Dubai, UAE"')
    ap.add_argument("--max", type=int, default=2000)
    ap.add_argument("--max-requests", type=int, default=400)
    ap.add_argument("--depth", type=int, default=4, help="how many times a busy area may split into 4")
    ap.add_argument("--no-emails", action="store_true")
    ap.add_argument("--threads", type=int, default=12)
    ap.add_argument("--out", default="")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    key = ""
    if not args.demo:
        kp = os.path.join(HERE, "key.txt")
        key = os.environ.get("GOOGLE_MAPS_API_KEY") or (open(kp).read().strip() if os.path.exists(kp) else "")
        if not key or key.startswith("PASTE"):
            raise SystemExit("Put your Google API key in key.txt first (see README.md).")
    slug = re.sub(r"[^a-z0-9]+", "-", f"{args.query} {args.city}".lower()).strip("-")
    out_csv = args.out or os.path.join(HERE, f"leads_{slug}{'_demo' if args.demo else ''}.csv")
    g = Google(key, args.max_requests, os.path.join(HERE, f".cache_{slug}{'_demo' if args.demo else ''}.tsv"), demo=args.demo)

    print(f"Finding '{args.query}' in {args.city} ...")
    box = city_box(g, args.city)
    places, stats = {}, {"cells": 0}
    try:
        search_cell(g, args.query, box, 0, places, args, stats)
    except RuntimeError as e:
        print("Note:", e)
    rows = list(places.values())[: args.max]
    print(f"Found {len(rows)} businesses with {g.calls} paid Google calls.")

    emails = {}
    if not args.no_emails and rows:
        print("Reading public emails from their websites ...")
        with cf.ThreadPoolExecutor(args.threads) as ex:
            futs = {ex.submit(emails_for, p.get("websiteUri", "")): p["id"] for p in rows}
            for n, f in enumerate(cf.as_completed(futs), 1):
                emails[futs[f]] = f.result()
                if n % 25 == 0: print(f"  {n}/{len(rows)} websites checked", flush=True)

    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Name", "Category", "Address", "Phone", "Website", "Emails", "Rating", "Reviews", "Google Maps link"])
        for p in rows:
            w.writerow([(p.get("displayName") or {}).get("text", ""), (p.get("primaryTypeDisplayName") or {}).get("text", ""),
                        p.get("formattedAddress", ""), p.get("internationalPhoneNumber") or p.get("nationalPhoneNumber", ""),
                        p.get("websiteUri", ""), emails.get(p["id"], ""), p.get("rating", ""), p.get("userRatingCount", ""), p.get("googleMapsUri", "")])
    with_email = sum(1 for v in emails.values() if v)
    print(f"\nDone: {len(rows)} businesses, {with_email} with a public email.\nSaved: {out_csv}")


# ------------------------------------------------------------------ demo data (offline self test)
def demo_response(body):
    import random
    if "locationRestriction" not in body:
        return {"places": [{"displayName": {"text": "Demo City"}, "viewport": {"low": {"latitude": 25.0, "longitude": 55.0}, "high": {"latitude": 25.4, "longitude": 55.5}}}]}
    r = body["locationRestriction"]["rectangle"]
    seed = f"{r['low']['latitude']:.4f}{r['low']['longitude']:.4f}{body.get('pageToken', '')}"
    rnd = random.Random(seed)
    size = (r["high"]["latitude"] - r["low"]["latitude"])
    n = 20 if size > 0.1 else rnd.randint(4, 20)
    page = int(body.get("pageToken", "p0")[1:])
    places = [{"id": f"{seed}-{i}", "displayName": {"text": f"Demo Agency {seed[-6:]}-{i}"}, "formattedAddress": "Demo Street, Demo City",
               "nationalPhoneNumber": "04 000 0000", "websiteUri": "", "rating": 4.5, "userRatingCount": 120, "businessStatus": "OPERATIONAL",
               "googleMapsUri": "https://maps.google.com/?cid=0"} for i in range(n)]
    out = {"places": places}
    if n == 20 and page < 2:
        out["nextPageToken"] = f"p{page + 1}"
    return out


if __name__ == "__main__":
    main()
