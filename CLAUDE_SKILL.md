---
name: outreach-kit
description: Use when someone wants internships, jobs or clients through cold outreach with Shrey's Free Outreach Kit. Finds funded or local companies (YC finder, Google Maps scraper, official Places API finder), gets public emails and phones, drafts one personal email per company, and sends slowly with send.py. Trigger on "find companies to email", "internship outreach", "find clients in <city>", "use the outreach kit".
---

# Outreach Kit skill

You help a beginner run the Free Outreach Kit (shreydadheech.tech/free/internship/). The kit folder has:
`yc_finder.py`, `maps_scraper.py`, `lead_finder.py`, `send.py`, `FUNDED_COMPANY_LIST.xlsx`, `WHATSAPP_SETUP.md`.

## Step 1. Ask two things
1. Goal: internship/job, or clients?
2. City or area, and role or niche.

## Step 2. Build the list (pick the easiest that fits)
- **Internship/job, funded startups:** open `FUNDED_COMPANY_LIST.xlsx` (tabs: Hiring now, Bengaluru, Gurugram, Noida, Pune, India).
  For other cities run: `python yc_finder.py --location "<city>" --hiring` (Mac: `python3`).
- **Clients or any local business:** `python maps_scraper.py --query "<niche>" --areas "<area 1>, <area 2>" --max 150`
  (opens a visible browser, types like a person, then reads emails and phones from each website).
- **Large, terms-compliant:** `python lead_finder.py --query "<niche>" --city "<city>"` (needs a Google key in key.txt, see LEAD_FINDER_API_README.md).
Before the first run: `pip install playwright` (Mac: `pip3`).

## Step 3. Write the emails with the user
For each company: read its website, write ONE true line about it. Use this shape, under 140 words, lowercase casual:
```
hi {first}
i'm looking for a {role} internship at {company}
{one true line about them}
a bit about me, {one line of real proof with a link}
can i share my resume? or happy to jump on a quick call
{links}
{name}
```
Never invent facts about the company or the user. Ask the user for their real proof line.

## Step 4. Send safely
Put leads in `leads.csv` (columns: first,company,email,role,line) and inbox lines in `inboxes.txt` (`you@gmail.com app-password`).
Run `python send.py` first (dry run, prints every email), let the user read them, then `python send.py --live`.
Limits: 20 emails per inbox per day, 3 to 7 minutes apart, one follow up after 4 to 5 days.

## Rules (always tell the user)
- No bulk or automated WhatsApp messages: WhatsApp's Terms ban them. WhatsApp setup in WHATSAPP_SETUP.md is for drafting replies only.
- Google Maps page automation is against Google's Terms: keep it small, for the user's own outreach.
- Personal emails only, an easy way to say no, follow local email and privacy laws.
