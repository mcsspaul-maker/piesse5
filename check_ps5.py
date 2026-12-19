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

# Frequenza di esecuzione in minuti (es. 15, 30, 60)
CHECK_INTERVAL_MINUTES = 15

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
            page_text = soup.get_text()

            unavailable_phrase = "non disponibile per l'acquisto"
            
            normalized_page_text = " ".join(page_text.lower().split())
            normalized_phrase = " ".join(unavailable_phrase.lower().split())

            print(f"Testo normalizzato estratto (primi 300 caratteri): {normalized_page_text[:300]}")

            is_unavailable = normalized_phrase in normalized_page_text
            
            if is_unavailable:
                print("La PS5 in questa pagina risulta ANCORA NON DISPONIBILE per l'acquisto.")
            else:
                print("ATTENZIONE: La frase di non disponibilità NON è stata trovata! Potrebbe essere disponibile!")
                send_telegram_notification(f"🚨 PS5 DISPONIBILE O PAGINA CAMBIATA! La frase 'non disponibile per l'acquisto' non è stata trovata sulla pagina:\n{url}")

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
    check_ps5()

