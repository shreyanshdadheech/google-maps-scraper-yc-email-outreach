"""YC Companies Finder: every Y Combinator company that is hiring (or all of them), filtered by city / industry,
with public emails and phone numbers from each company's own website. No API key, no installs.

  python yc_finder.py --location "Bangalore" --hiring
  python yc_finder.py --location "San Francisco" --industry "Fintech" --max 100

Data: the free public YC directory mirror at yc-oss.github.io/api (refreshed daily from ycombinator.com/companies).
Output: yc_<filters>.csv (Excel ready). Write to founders one by one, with a real, personal message.
"""
import argparse, csv, json, os, re, sys, urllib.request, urllib.parse, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lead_finder import emails_for, fetch

BASE = "https://yc-oss.github.io/api/companies/"


def load(hiring):
    url = BASE + ("hiring.json" if hiring else "all.json")
    req = urllib.request.Request(url, headers={"User-Agent": "yc-finder"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def phone_from_site(url):
    try:
        m = re.search(r'href=["\']tel:([^"\']+)', fetch(url), re.I)
        return urllib.parse.unquote(m.group(1)).strip() if m else ""
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--location", default="", help="city or country text, e.g. Bangalore, India, Remote")
    ap.add_argument("--industry", default="", help="e.g. Fintech, B2B, Healthcare, Consumer")
    ap.add_argument("--hiring", action="store_true", help="only companies YC marks as hiring")
    ap.add_argument("--batch", default="", help='e.g. "Summer 2025"')
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--no-websites", action="store_true")
    a = ap.parse_args()

    rows = load(a.hiring)
    def ok(c):
        loc = (c.get("all_locations") or "") + " " + " ".join(c.get("regions") or [])
        ind = (c.get("industry") or "") + " " + " ".join(c.get("industries") or []) + " " + " ".join(c.get("tags") or [])
        return ((not a.location or a.location.lower() in loc.lower()) and (not a.industry or a.industry.lower() in ind.lower())
                and (not a.batch or a.batch.lower() == (c.get("batch") or "").lower()) and c.get("status", "Active") == "Active")
    picked = [c for c in rows if ok(c)][: a.max]
    print(f"{len(picked)} YC companies match.")
    contacts = {}
    if not a.no_websites and picked:
        print("Reading public emails and phones from their websites ...")
        with cf.ThreadPoolExecutor(12) as ex:
            fut = {ex.submit(lambda u: (emails_for(u), phone_from_site(u)), c.get("website", "")): c["id"] for c in picked}
            for n, f in enumerate(cf.as_completed(fut), 1):
                contacts[fut[f]] = f.result()
                if n % 20 == 0: print(f"  {n}/{len(picked)}", flush=True)
    slug = re.sub(r"[^a-z0-9]+", "-", f"{a.location} {a.industry} {'hiring' if a.hiring else 'all'}".lower()).strip("-")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"yc_{slug}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Company", "One liner", "Batch", "Team size", "Location", "Industry", "Hiring", "Website", "Emails", "Phone", "YC page"])
        for c in picked:
            em, ph = contacts.get(c["id"], ("", ""))
            w.writerow([c.get("name"), c.get("one_liner"), c.get("batch"), c.get("team_size"), c.get("all_locations"), c.get("industry"),
                        "yes" if c.get("isHiring") else "", c.get("website"), em, ph, c.get("url")])
    print(f"Done: {len(picked)} companies, {sum(1 for v in contacts.values() if v[0])} with emails.\nSaved: {out}")


if __name__ == "__main__":
    main()
