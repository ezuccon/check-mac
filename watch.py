#!/usr/bin/env python3
"""Monitora i MacBook ricondizionati sull'Apple Store e notifica via Telegram i nuovi arrivi."""
import json, os, re, sys, urllib.request, urllib.parse
from pathlib import Path

URL = os.environ.get("REFURB_URL", "https://www.apple.com/it/shop/refurbished/mac/macbook")
STATE = Path(os.environ.get("STATE_FILE", "seen.json"))
# Filtri (tutti opzionali, separati da virgola dove indicato)
INCLUDE = [s.strip().lower() for s in (os.environ.get("INCLUDE") or "macbook pro").split(",") if s.strip()]  # es. "macbook pro,m4"
EXCLUDE = [s.strip().lower() for s in os.environ.get("EXCLUDE", "").split(",") if s.strip()]  # es. "intel"
MAX_PRICE = float(os.environ.get("MAX_PRICE") or 0)
MIN_RAM_GB = int(os.environ.get("MIN_RAM_GB") or 32)
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def extract_bootstrap(html):
    m = re.search(r"window\.REFURB_GRID_BOOTSTRAP\s*=\s*", html)
    if not m:
        raise RuntimeError("REFURB_GRID_BOOTSTRAP non trovato: la pagina Apple è cambiata")
    obj, _ = json.JSONDecoder().raw_decode(html[m.end():])
    return obj


def parse(html):
    tiles = extract_bootstrap(html).get("tiles", [])
    items = []
    for t in tiles:
        title = t.get("title", "").replace("\u00a0", " ").strip()
        price = (t.get("price") or {}).get("currentPrice") or {}
        try:
            value = float(price.get("raw_amount") or 0)
        except ValueError:
            value = 0.0
        label = re.sub(r"<[^>]+>", "", price.get("amount") or "").replace("Ora", "").strip()
        dims = (t.get("filters") or {}).get("dimensions") or {}
        link = t.get("productDetailsUrl", "")
        if link.startswith("/"):
            link = "https://www.apple.com" + link
        items.append({
            "id": t.get("partNumber") or (t.get("price") or {}).get("partNumber") or link.split("?")[0],
            "title": title,
            "price": value,
            "price_label": label,
            "ram": dims.get("tsMemorySize", ""),
            "storage": dims.get("dimensionCapacity", ""),
            "url": link.split("?")[0],
        })
    return items


def ram_gb(item):
    m = re.search(r"(\d+)\s*gb", (item["ram"] + " " + item["title"]).lower())
    return int(m.group(1)) if m else 0


def matches(item):
    text = item["title"].lower()
    if INCLUDE and not all(k in text for k in INCLUDE):
        return False
    if any(k in text for k in EXCLUDE):
        return False
    if MAX_PRICE and item["price"] and item["price"] > MAX_PRICE:
        return False
    if MIN_RAM_GB and ram_gb(item) < MIN_RAM_GB:
        return False
    return True


def tg(method, **params):
    data = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(f"https://api.telegram.org/bot{TG_TOKEN}/{method}", data=data, timeout=30) as r:
        return json.loads(r.read())


def announce_chat_id():
    """Senza TELEGRAM_CHAT_ID: trova la chat di chi ha scritto al bot e gli manda il suo chat ID."""
    chats = {u["message"]["chat"]["id"] for u in tg("getUpdates").get("result", []) if "message" in u}
    if not chats:
        print("TELEGRAM_CHAT_ID mancante: scrivi un messaggio al bot su Telegram.")
    for cid in chats:
        tg("sendMessage", chat_id=cid, text=f"Il tuo chat ID è:\n{cid}\n\nCopialo nel secret TELEGRAM_CHAT_ID su GitHub.")
        print("Chat ID inviato su Telegram.")


def notify(text):
    print(text)
    if not (TG_TOKEN and TG_CHAT):
        return
    tg("sendMessage", chat_id=TG_CHAT, text=text, disable_web_page_preview="true")


def main():
    if TG_TOKEN and not TG_CHAT:
        announce_chat_id()
    items = [i for i in parse(fetch(URL)) if matches(i)]
    seen = set(json.loads(STATE.read_text())) if STATE.exists() else None
    current = {i["id"] for i in items}
    if seen is None:
        print(f"Prima esecuzione: {len(items)} prodotti corrispondenti registrati, nessuna notifica.")
        for i in items:
            print(f" - {i['title']} | {i['price_label']}")
    else:
        new = [i for i in items if i["id"] not in seen]
        for i in new:
            notify(f"Nuovo MacBook ricondizionato\n{i['title']}\n{i['price_label']}\n{i['url']}")
        print(f"{len(items)} corrispondenti, {len(new)} nuovi.")
    STATE.write_text(json.dumps(sorted(current), indent=1))


if __name__ == "__main__":
    sys.exit(main())
