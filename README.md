# Google Maps Scraper + YC Startup Finder + Email Outreach (Free, Python, Windows and Mac)

**A complete free lead generation and cold email system.** Scrape businesses from Google Maps with a human-like
visible browser, find every Y Combinator startup that is hiring, extract emails and phone numbers from company
websites, and send personal cold emails slowly from multiple Gmail inboxes. Built for **internship and job hunting**,
**freelancers and agencies looking for clients**, and **B2B lead generation**.

⭐ **If this saves you time, please star the repo.** It is free and it helps other people find it.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![windows](https://img.shields.io/badge/Windows-supported-success) ![mac](https://img.shields.io/badge/macOS-supported-success) ![license](https://img.shields.io/badge/license-MIT-green)

---

## What's inside

| Tool | What it does | Needs |
|---|---|---|
| `maps_scraper.py` | **Google Maps scraper.** Opens a real browser, types the search letter by letter like a person, scrolls the results, moves area by area across a city, opens every listing for **phone, website, address, rating**, then visits each website for **emails**. | Edge or Chrome |
| `yc_finder.py` | **YC companies finder.** Every Y Combinator startup (or only the ones **hiring**), filtered by city, industry and batch, with emails and phones from their websites. | Nothing |
| `lead_finder.py` | **Official Google Places API** version: thousands of businesses per city by splitting the map into a grid. Terms compliant and never breaks. | Free Google API key |
| `send.py` | **Cold email sender.** Personal emails from up to 4 Gmail inboxes, 20 per inbox per day, 3 to 7 minutes apart. Dry run by default. | Gmail app passwords |
| `FUNDED_COMPANY_LIST.xlsx` | **4,387 YC funded companies**, 1,460 hiring now, India, Bengaluru, Gurugram, Noida, Pune tabs, with public emails. | Excel or Google Sheets |
| `WHATSAPP_SETUP.md` + `whatsapp-link.mjs` | OpenClaw AI assistant + Baileys: link WhatsApp with a QR code, AI drafts replies, you send. | Node.js |
| `CLAUDE_SKILL.md` | A **Claude skill** so Claude walks a beginner through the whole system step by step. | Claude |

## Quick start

**Windows:** install Python 3.9+ (tick "Add to PATH"), then double click `run.bat`.

**Mac:** install Python 3 and Google Chrome, open Terminal in this folder and run `bash run.command`.

Or run any tool directly:

```bash
pip install playwright

# Internship / job hunting: YC startups hiring in your city
python yc_finder.py --location "Bengaluru" --hiring

# Clients: Google Maps businesses, area by area, with emails and phones
python maps_scraper.py --query "real estate agency" --areas "Dubai Marina, Downtown Dubai, Deira" --max 200

# Large and terms compliant: official Google Places API
python lead_finder.py --query "dentist" --city "Pune, India"

# Send personal emails slowly (dry run first)
python send.py
python send.py --live
```

Every tool saves an **Excel ready CSV** (Name, Category, Address, Phone, Website, Emails, Rating, Google Maps link).

## How the Google Maps scraper works

1. Opens Google Maps in a visible Edge or Chrome window (`headless=False`).
2. Types `<query> in <area>` letter by letter with random human delays.
3. Scrolls the results panel in small uneven steps with pauses and the odd scroll back.
4. Clicks each listing and reads name, category, address, phone, website, rating.
5. Repeats for every area you give it (location changes), skipping duplicates.
6. Visits each business website (home, contact, about pages) and extracts **public emails** and **tel: phone numbers**.

## How the email finder avoids bad emails

It reads the company's own pages, decodes `[at]` and `(at)` tricks, and drops image file names, tracking addresses
(sentry, wix), placeholders like `example.com`, and duplicates.

## Who this is for

- **Students and freshers** looking for internships at funded startups (YC finder + Funded Company List).
- **Job seekers** doing off campus outreach to founders and hiring managers.
- **Freelancers, agencies and B2B sales** finding local business clients in any city (Google Maps scraper).

## FAQ

**Is it free?** Yes, MIT licensed. The official API version uses Google's free monthly allowance.
**Does it work on Mac?** Yes. Use `bash run.command` and Google Chrome.
**How many leads?** The Maps scraper gets around 100 to 200 per area; split a city into more areas for more.
The API version and the YC finder go into the thousands.

## Use it responsibly

- Automated use of Google Maps pages is against Google's Terms of Service. Keep volumes small and use it for your
  own outreach. `lead_finder.py` (official API) is the terms compliant option.
- Send personal emails with an easy way to say no, at most 20 per inbox per day. Follow CAN-SPAM, GDPR and India's DPDP Act.
- Never send bulk or automated WhatsApp messages: WhatsApp's Terms ban them.

## More free guides

- Internship guide: https://shreydadheech.tech/free/internship/
- Client leads guide: https://shreydadheech.tech/free/leads/
- Instagram: [@shreyanshdadheech](https://instagram.com/shreyanshdadheech) and [@shreydecodes](https://instagram.com/shreydecodes)

⭐ **Found it useful? Star the repo** so more students and founders can find it.

**Keywords:** google maps scraper, google maps lead scraper, google maps email extractor, yc companies list,
y combinator startups hiring, startup jobs india, funded startups list, email finder, phone number extractor,
cold email automation, lead generation python, b2b leads, internship outreach, playwright scraper.
