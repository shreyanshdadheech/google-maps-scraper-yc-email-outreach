"""Send short, personal internship emails from up to 4 Gmail inboxes, slowly.

Dry run by default: it only prints. Add --live to really send.

Setup:
  1. Turn on 2-Step Verification on each Gmail, then create an app password
     (support.google.com/accounts/answer/185833).
  2. Create a file inboxes.txt with one line per inbox:   you@gmail.com app-password-here
  3. Create leads.csv with the columns:  first,company,email,role,line
     ("line" is one true sentence about that company, written by you).
  4. python send.py            (dry run, check every email)
     python send.py --live     (sends, one email every 3 to 7 minutes)

Rules it follows: max 20 emails per inbox per day, a random 3 to 7 minute gap,
never the same address twice (it remembers in sent.txt).
"""
import csv, random, smtplib, ssl, sys, time
from email.message import EmailMessage

LIVE = "--live" in sys.argv
PER_INBOX_PER_DAY = 20
YOUR_NAME = "Your Name"
YOUR_PROOF = "i built X and Y, links below"            # one line of real proof
YOUR_LINKS = "github.com/you  |  linkedin.com/in/you"

TEMPLATE = """hi {first}

i'm looking for a {role} internship at {company}

{line}

a bit about me, {proof}

can i share my resume? or happy to jump on a quick call

{links}

{name}"""

inboxes = [l.split() for l in open("inboxes.txt", encoding="utf-8") if l.strip()][:4]
leads = list(csv.DictReader(open("leads.csv", encoding="utf-8")))
try:
    done = set(open("sent.txt", encoding="utf-8").read().split())
except FileNotFoundError:
    done = set()
count = {box[0]: 0 for box in inboxes}

for i, lead in enumerate(l for l in leads if l["email"] not in done):
    box = min(inboxes, key=lambda b: count[b[0]])          # least used inbox first
    if count[box[0]] >= PER_INBOX_PER_DAY:
        print("daily cap reached on every inbox, stop for today"); break
    msg = EmailMessage()
    msg["From"], msg["To"] = box[0], lead["email"]
    msg["Subject"] = f"{lead['role']} internship at {lead['company']}"
    msg.set_content(TEMPLATE.format(first=lead["first"], role=lead["role"], company=lead["company"],
                                    line=lead["line"], proof=YOUR_PROOF, links=YOUR_LINKS, name=YOUR_NAME))
    if not LIVE:
        print("=" * 60, f"\nFROM {box[0]}\n{msg}"); count[box[0]] += 1; continue
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(box[0], box[1]); s.send_message(msg)
    count[box[0]] += 1
    open("sent.txt", "a", encoding="utf-8").write(lead["email"] + "\n")
    print("sent", lead["email"], "from", box[0])
    time.sleep(random.randint(180, 420))
