import os
import sys
import time
import requests
from bs4 import BeautifulSoup

# Array delle pagine da monitorare (puoi aggiungerne quante ne vuoi)
URLS = [
    "https://www.playstation.com/it-it/ps5/playstation-digital-edition-console-model-group-slim/product/astro-bot-bundle/",
    "https://www.playstation.com/it-it/ps5/digital-edition-825-gb/product/fortnite-flowering-chaos-bundle/"
]

# Delay configurabile in secondi tra il controllo di una pagina e la successiva
DELAY_BETWEEN_PAGES = 5

def check_ps5():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7"
    }

    for index, url in enumerate(URLS):
        print(f"\n[{index + 1}/{len(URLS)}] Controllo della pagina: {url}")
        try:
            response = requests.get(url, headers=headers, timeout=30)
            print(f"Status code ricevuto: {response.status_code}")
            
            if response.status_code != 200:
                print(f"Errore HTTP {response.status_code} per l'URL: {url}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            # Cerchiamo specificamente il blocco "buy box" (la card bianca con il titolo e lo stato d'acquisto)
            buy_box = soup.find('div', class_=lambda x: x and 'shadow-elevation-1-lc' in x)
            
            if not buy_box:
                # Se non trova esattamente la classe della card, cerchiamo il blocco principale dei dettagli prodotto
                buy_box = soup.find('section', class_=lambda x: x and 'theme--light' in x)

            if buy_box:
                box_text = buy_box.get_text()
            else:
                box_text = soup.get_text()

            normalized_box_text = " ".join(box_text.lower().split())
            
            # Controllo di sicurezza: se il testo estratto è troppo corto, la pagina è incompleta
            if len(normalized_box_text) < 50:
                print("ATTENZIONE: Il box d'acquisto sembra incompleto o protetto. Salto il controllo per evitare falsi allarmi.")
                continue

            unavailable_phrase = "non disponibile per l'acquisto"
            is_unavailable = unavailable_phrase in normalized_box_text
            
            print(f"Testo estratto dal box (primi 200 caratteri): {normalized_box_text[:200]}")

            if is_unavailable:
                print("La PS5 in questa card prodotto risulta ANCORA NON DISPONIBILE per l'acquisto.")
            else:
                print("ATTENZIONE: La frase di non disponibilità NON è stata trovata nella card prodotto!")
                send_telegram_notification(f"🚨 PS5 DISPONIBILE O CARD CAMBIATA! La frase 'non disponibile per l'acquisto' non è stata trovata nel box d'acquisto:\n{url}")

        except Exception as e:
            print(f"Errore durante la richiesta per {url}: {e}")

        # Se non è l'ultima URL, attendi il delay configurato prima di passare alla successiva
        if index < len(URLS) - 1:
            print(f"Attesa di {DELAY_BETWEEN_PAGES} secondi prima del prossimo controllo...")
            time.sleep(DELAY_BETWEEN_PAGES)

def send_telegram_notification(message):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("Errore: TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID non configurati nelle variabili d'ambiente/segreti.")
        return

    telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(telegram_url, json=payload, timeout=10)
        if response.status_code == 200:
            print("Messaggio Telegram inviato con successo!")
        else:
            print(f"Errore invio Telegram: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Errore di connessione a Telegram: {e}")

if __name__ == "__main__":
    check_5 = check_ps5()



