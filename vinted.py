import requests
from bs4 import BeautifulSoup
import time

# Deine Filter-URLs
FILTER_URLS = [
    "https://www.vinted.de/catalog?search_id=24294017813&time=1750374487&catalog_from=0&page=1&currency=EUR&order=newest_first&catalog%5B%5D=1809&size_ids%5B%5D=207&size_ids%5B%5D=208&size_ids%5B%5D=209&brand_ids%5B%5D=88&brand_ids%5B%5D=304&brand_ids%5B%5D=53&brand_ids%5B%5D=14&brand_ids%5B%5D=14803&brand_ids%5B%5D=97&status_ids%5B%5D=6&status_ids%5B%5D=1&status_ids%5B%5D=2&status_ids%5B%5D=3&price_to=10",
    "https://www.vinted.de/catalog?time=1750424559&catalog[]=1206&catalog_from=0&size_ids[]=207&size_ids[]=208&size_ids[]=209&page=1&brand_ids[]=53&brand_ids[]=14&brand_ids[]=304&brand_ids[]=88&status_ids[]=6&status_ids[]=1&status_ids[]=2&status_ids[]=3&price_to=15&currency=EUR&order=newest_first",
    "https://www.vinted.de/catalog?search_text=poloshirt&time=1750276646&catalog[]=1809&page=1&size_ids[]=207&size_ids[]=208&size_ids[]=209&brand_ids[]=88&brand_ids[]=304&brand_ids[]=4273&brand_ids[]=430791&brand_ids[]=442625&brand_ids[]=6962946&status_ids[]=2&status_ids[]=1&status_ids[]=6&price_to=10&currency=EUR&order=newest_first"
]

DISCORD_WEBHOOK_URL = "https://discordapp.com/api/webhooks/1389246252402610277/Xwx24XBQooz0dUt9_Ksy1QyUYL7AYx9IbSQr5T__hzQX0ULPGT-9JHGjZvs4Bj88gN19"

# Bereits gesendete Artikel merken (nur Links)
gesendete_links = set()

def suche_vinted(url):
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    gefundene_artikel = []

    for item in soup.select("div.feed-grid__item"):
        link_element = item.select_one("a")
        if not link_element:
            continue

        link = "https://www.vinted.de" + link_element["href"]
        if link in gesendete_links:
            continue  # Schon gepostet

        titel_element = item.select_one("div.title")
        preis_element = item.select_one("div.price")
        bild_element = item.select_one("img")

        titel = titel_element.get_text(strip=True) if titel_element else "Kein Titel"
        preis = preis_element.get_text(strip=True) if preis_element else "Kein Preis"
        bild_url = bild_element["src"] if bild_element else None

        gefundene_artikel.append((link, titel, preis, bild_url))

    return gefundene_artikel

def sende_discord_nachricht(link, titel, preis, bild_url):
    embed = {
        "title": titel,
        "url": link,
        "description": f"💶 **Preis:** {preis}",
        "color": 5814783,
    }
    if bild_url:
        embed["image"] = {"url": bild_url}

    payload = {
        "embeds": [embed]
    }

    response = requests.post(DISCORD_WEBHOOK_URL, json=payload)
    if response.status_code != 204:
        print(f"❌ Fehler beim Senden an Discord: {response.status_code} {response.text}")
    else:
        print(f"✅ Artikel gepostet: {titel}")

def main():
    while True:
        print("🔎 Suche nach neuen Artikeln bei Vinted...")
        try:
            for url in FILTER_URLS:
                artikel_liste = suche_vinted(url)
                for link, titel, preis, bild_url in artikel_liste:
                    sende_discord_nachricht(link, titel, preis, bild_url)
                    gesendete_links.add(link)
        except Exception as e:
            print(f"⚠️ Fehler: {e}")
        time.sleep(90)  # Alle 90 Sekunden neu prüfen

if __name__ == "__main__":
    main()
