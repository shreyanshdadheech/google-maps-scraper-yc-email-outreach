# Maps Lead Finder

Find thousands of local businesses in any city (name, category, address, phone, website, rating, Google Maps link) and the public emails listed on their own websites. It saves everything to one spreadsheet.

It uses **Google's official Places API**, not page scraping, so it does not break when Google changes its website.

## 1. Get your Google API key (5 minutes, one time)

1. Go to console.cloud.google.com and create a project.
2. Turn on billing for the project. Google asks for a card, but there is a free monthly allowance (see costs below).
3. Open "APIs & Services", then "Library", search **Places API (New)** and click Enable.
4. Open "APIs & Services", then "Credentials", then "Create credentials", then "API key". Copy the key.
5. Recommended: click the key, under "API restrictions" choose "Places API (New)" only, and set a budget alert under "Billing", then "Budgets & alerts".
6. Open `key.txt` in this folder, replace the text with your key, save.

## 2. Run it

**Windows:** double click `run.bat` and answer the two questions.

**Any computer with Python 3.9 or newer:**

```
python lead_finder.py --query "real estate agency" --city "Dubai, UAE"
```

The spreadsheet appears in this folder as `leads_real-estate-agency-dubai-uae.csv`. Open it in Excel or Google Sheets.

Options:

| Option | What it does |
|---|---|
| `--max 2000` | stop after this many businesses |
| `--max-requests 400` | hard limit on paid Google calls, protects your bill |
| `--no-emails` | skip the website email step (faster) |
| `--demo` | offline test with sample data, no key needed |

Re-running the same search is free: results are cached in this folder.

## 3. How it gets thousands, not 60

Google returns at most 60 results per search. Maps Lead Finder splits the city into a grid, and any area that comes back full is split again into 4 smaller areas, until everything is collected or your `--max` is reached.

## 4. What it costs

From Google's own pricing page (developers.google.com/maps/billing-and-pricing/pricing), December 2026:

- Each search call returns up to 20 businesses and is billed as **Text Search Enterprise**, because it asks for website and phone.
- **1,000 Enterprise calls per month are free.** After that it costs **$35 per 1,000 calls**.
- So most people can collect several thousand businesses a month for free. The `--max-requests` limit stops the run before you pass your own limit.

Prices can change: check the pricing page before big runs.

## 5. Use it responsibly

- It collects **business** information that companies publish themselves: their Google listing and the emails on their own website.
- Write to people one by one, with a personal message and an easy way to say no. Follow your country's email and privacy laws (for example CAN-SPAM in the US, GDPR in the EU, the DPDP Act in India).
- Never use it for spam or bulk messaging. Never automate WhatsApp: WhatsApp's Terms ban bulk and auto messaging.

Guide: shreydadheech.tech/free/leads/
