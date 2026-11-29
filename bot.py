import os
import urllib.request
import xml.etree.ElementTree as ET

# 1. Replace with your exact ntfy topic name
NTFY_TOPIC = "titas-studio-hunt-ELA-928"

# 2. OpenRSS feed for LA apartments <= $1,200 matching East LA / nearby areas
RSS_URL = (
    "https://openrss.org/losangeles.craigslist.org/search/apa?"
    "max_price=1200&query=studio+"
    "(east+la|boyle+heights|city+terrace|lincoln+heights|el+sereno)"
)

SEEN_FILE = "seen.txt"
BAD_WORDS = ["room for rent", "shared bath", "shared kitchen", "roommate", "female only", "male only", "no kids"]
GOOD_WORDS = ["utilities included", "all utilities", "adu", "back house", "guest house", "biles incluidos"]

def load_seen():
    if not os.path.exists(SEEN_FILE):
        return set()
    with open(SEEN_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def save_seen(seen_ids):
    with open(SEEN_FILE, "w") as f:
        for item in list(seen_ids)[-500:]:
            f.write(item + "\n")

def send_alert(title, link, is_priority):
    tag = "STAR MATCH: " if is_priority else "New Listing: "
    intro = (
        "Hi, I'm Christian. I saw your studio listing and would love to see it today if it's still available. "
        "It's just for me and my 10-year-old son—quiet, clean, and reliable. "
        "I have steady full-time income and deposit + first month ready. What time works for a walkthrough?"
    )
    body = f"{tag}{title}\n\nLink: {link}\n\nCopy-Paste Reply:\n{intro}"
    req = urllib.request.Request(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=body.encode("utf-8"),
        headers={"Title": "East LA Studio Alert", "Click": link}
    )
    urllib.request.urlopen(req)

def main():
    seen = load_seen()
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
    xml_data = urllib.request.urlopen(req).read()
    root = ET.fromstring(xml_data)

    for item in root.iter():
        if not item.tag.endswith("item"):
            continue
        title = next((el.text for el in item if el.tag.endswith("title") and el.text), "")
        link = next((el.text for el in item if el.tag.endswith("link") and el.text), "")
        desc = next((el.text for el in item if el.tag.endswith("description") and el.text), "")
        full_text = (title + " " + desc).lower()

        if not link or link in seen:
            continue
        seen.add(link)

        if any(bad in full_text for bad in BAD_WORDS):
            continue

        is_priority = any(good in full_text for good in GOOD_WORDS)
        send_alert(title, link, is_priority)

    save_seen(seen)

if __name__ == "__main__":
    main()
