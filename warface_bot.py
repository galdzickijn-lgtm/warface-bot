import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

RSS_URL = "https://ru.warface.com/rss.xml"

# Токен и id берутся из Secrets на GitHub, в код их не пишите
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

SEEN_FILE = "seen.json"
GIFT_WORDS = ("подар", "бонус", "бесплатн", "пин-код", "награ", "приз")


def download(url, data=None):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def get_news():
    root = ET.fromstring(download(RSS_URL))
    news = []
    for item in root.iter("item"):
        text = item.findtext("description", "")
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        news.append({
            "title": item.findtext("title", "").strip(),
            "link": item.findtext("link", "").strip(),
            "text": " ".join(text.split()),
        })
    return news


def send(message):
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": message}).encode()
    download(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data)


def load_seen():
    if not os.path.exists(SEEN_FILE):
        return []
    with open(SEEN_FILE, encoding="utf-8") as f:
        return json.load(f)


def check():
    seen = load_seen()
    for item in reversed(get_news()):
        if item["link"] in seen:
            continue
        full = (item["title"] + " " + item["text"]).lower()
        mark = "🎁 ПОДАРОК" if any(word in full for word in GIFT_WORDS) else "📰 Новость"
        send(f"{mark}\n{item['title']}\n{item['link']}")
        seen.append(item["link"])
        with open(SEEN_FILE, "w", encoding="utf-8") as f:
            json.dump(seen[-500:], f)
        time.sleep(1)


if __name__ == "__main__":
    check()
