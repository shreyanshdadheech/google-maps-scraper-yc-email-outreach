"""Google Maps Lead Scraper (visible browser). Types into Google Maps like a person, scrolls the results, moves
area by area, opens every listing for phone + website, then visits each website for public emails.

  python maps_scraper.py --query "real estate agency" --areas "Dubai Marina, Downtown Dubai, Deira" --max 200

Needs: pip install playwright   (uses your installed Microsoft Edge or Google Chrome, no extra download)
Output: maps_<query>.csv  (Excel ready)
Note: automated use of Google Maps is against Google's Terms of Service. Use it at your own risk, at small volume,
for your own outreach, and contact people one by one. For a terms-compliant option see lead_finder.py (official API).
"""
import argparse, csv, os, random, re, sys, time, urllib.parse
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lead_finder import emails_for, fetch  # website email reader (home + contact + about pages)

PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{7,}\d)")


def human_pause(a=0.4, b=1.2):
    time.sleep(random.uniform(a, b))


def human_type(page, selector, text):
    box = page.locator(selector).first
    box.click()
    human_pause(0.3, 0.7)
    page.keyboard.press("Control+A"); page.keyboard.press("Backspace")
    human_pause(0.2, 0.5)
    for ch in text:
        page.keyboard.type(ch, delay=random.randint(60, 190))
        if ch == " " and random.random() < 0.35:
            human_pause(0.15, 0.5)          # people pause between words
    human_pause(0.4, 0.9)
    page.keyboard.press("Enter")


def human_scroll_feed(page, want, max_rounds=60):
    feed = page.locator('div[role="feed"]')
    try:
        feed.wait_for(timeout=12000)
    except PWTimeout:
        return
    feed.hover()
    last, same = 0, 0
    for _ in range(max_rounds):
        page.mouse.wheel(0, random.randint(350, 900))
        human_pause(0.6, 1.6)
        if random.random() < 0.15:
            page.mouse.wheel(0, -random.randint(100, 250)); human_pause(0.4, 0.9)   # little scroll back, like a person
        n = page.locator('div[role="feed"] a[href*="/maps/place/"]').count()
        if page.get_by_text("You've reached the end of the list").count() or n >= want:
            break
        same = same + 1 if n == last else 0
        if same >= 5:
            break
        last = n


def read_listing(page):
    def txt(sel):
        el = page.locator(sel).first
        try:
            return el.inner_text(timeout=1500).strip() if el.count() else ""
        except Exception:
            return ""
    def attr(sel, a):
        el = page.locator(sel).first
        try:
            return el.get_attribute(a, timeout=1500) or "" if el.count() else ""
        except Exception:
            return ""
    name = txt("h1.DUwDvf") or txt("h1")
    address = attr('button[data-item-id="address"]', "aria-label").replace("Address: ", "")
    phone = attr('button[data-item-id^="phone:tel:"]', "aria-label").replace("Phone: ", "")
    website = attr('a[data-item-id="authority"]', "href")
    rating = attr('div.F7nice span[aria-hidden="true"]', "textContent") or txt("div.F7nice span[aria-hidden='true']")
    category = txt("button.DkEaL")
    return dict(name=name, category=category, address=address, phone=phone, website=website, rating=rating, maps=page.url)


def site_contacts(url):
    """emails from the website's own pages, plus a phone from tel: links if Maps had none."""
    if not url:
        return "", ""
    emails = emails_for(url)
    phone = ""
    try:
        h = fetch(url)
        m = re.search(r'href=["\']tel:([^"\']+)', h, re.I)
        if m:
            phone = urllib.parse.unquote(m.group(1)).strip()
    except Exception:
        pass
    return emails, phone


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--areas", required=True, help="comma separated areas or cities, searched one by one")
    ap.add_argument("--max", type=int, default=150)
    ap.add_argument("--no-websites", action="store_true")
    ap.add_argument("--browser", default="msedge", help="msedge or chrome")
    args = ap.parse_args()
    areas = [a.strip() for a in args.areas.split(",") if a.strip()]
    out_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps_" + re.sub(r"[^a-z0-9]+", "-", args.query.lower()).strip("-") + ".csv")
    rows, seen = [], set()

    with sync_playwright() as pw:
        b = None
        for ch in [args.browser, "chrome", "msedge", None]:      # Mac/Linux: falls back to Chrome or Playwright's Chromium
            try:
                b = pw.chromium.launch(channel=ch, headless=False, args=["--start-maximized"]) if ch else pw.chromium.launch(headless=False)
                break
            except Exception:
                continue
        if b is None:
            raise SystemExit("No browser found. Install Google Chrome, or run: python -m playwright install chromium")
        ctx = b.new_context(viewport={"width": 1366, "height": 820}, locale="en-US")
        page = ctx.new_page()
        page.goto("https://www.google.com/maps?hl=en", timeout=60000)
        human_pause(2, 3)
        for btn in ("Accept all", "Reject all"):           # cookie wall in some countries
            if page.get_by_role("button", name=btn).count():
                page.get_by_role("button", name=btn).first.click(); human_pause(1, 2); break
        for area in areas:
            if len(rows) >= args.max:
                break
            print(f"\n== {args.query} in {area}", flush=True)
            human_type(page, 'input[name="q"], #searchboxinput', f"{args.query} in {area}")
            human_pause(2.5, 4)
            human_scroll_feed(page, want=args.max - len(rows))
            links = page.locator('div[role="feed"] a[href*="/maps/place/"]')
            n = links.count()
            print(f"   {n} listings in this area", flush=True)
            for i in range(n):
                if len(rows) >= args.max:
                    break
                try:
                    href = links.nth(i).get_attribute("href") or ""
                    key = href.split("/maps/place/")[1].split("/")[0] if "/maps/place/" in href else href
                    if key in seen:
                        continue
                    seen.add(key)
                    links.nth(i).scroll_into_view_if_needed(); human_pause(0.3, 0.8)
                    links.nth(i).click(); human_pause(1.6, 2.8)
                    r = read_listing(page)
                    if r["name"]:
                        r["area"] = area
                        rows.append(r)
                        print(f"   {len(rows):4d}. {r['name'][:40]:40s} {r['phone'][:18]:18s} {r['website'][:40]}", flush=True)
                except Exception as e:
                    print("   skip:", type(e).__name__, flush=True)
            human_pause(1.5, 3)
        b.close()

    if not args.no_websites:
        print("\nVisiting websites for emails ...", flush=True)
        for n, r in enumerate(rows, 1):
            r["emails"], site_phone = site_contacts(r["website"])
            if not r["phone"] and site_phone:
                r["phone"] = site_phone
            if n % 10 == 0: print(f"   {n}/{len(rows)}", flush=True)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Name", "Category", "Area", "Address", "Phone", "Website", "Emails", "Rating", "Google Maps link"])
        for r in rows:
            w.writerow([r["name"], r["category"], r.get("area", ""), r["address"], r["phone"], r["website"], r.get("emails", ""), r["rating"], r["maps"]])
    print(f"\nDone: {len(rows)} businesses, {sum(1 for r in rows if r.get('emails'))} with emails, {sum(1 for r in rows if r['phone'])} with phones.\nSaved: {out_csv}")


if __name__ == "__main__":
    main()
