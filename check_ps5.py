import os
import sys
import requests
from bs4 import BeautifulSoup

URL = "https://www.playstation.com/it-it/ps5/playstation-digital-edition-console-model-group-slim/product/astro-bot-bundle/"

def check_ps5():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7"
    }

    try:
        print(f"Controllo della pagina: {URL}")
        response = requests.get(URL, headers=headers, timeout=30)
        print(f"Status code ricevuto: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Errore HTTP: {response.status_code}")
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        page_text = soup.get_text()

        # Frase tipica di non disponibilità sulla pagina PlayStation Direct o store IT
        # Cerchiamo varianti o la stringa specifica menzionata ("non disponibile per l'acquisto")
        unavailable_phrase = "non disponibile per l'acquisto"
        
        # Facciamo un controllo case-insensitive normalizzando gli spazi
        normalized_page_text = " ".join(page_text.lower().split())
        normalized_phrase = " ".join(unavailable_phrase.lower().split())

        print(f"Testo normalizzato estratto (primi 500 caratteri): {normalized_page_text[:500]}")

        #is_unavailable = normalized_phrase in normalized_page_text
        is_unavailable = False  # TEST FORZATO TELEGRAM
        print("MODIFICA TEST APPLICATA")
        
        if is_unavailable:
            print("La PS5 risulta ANCORA NON DISPONIBILE per l'acquisto.")
        else:
            print("ATTENZIONE: La frase di non disponibilità NON è stata trovata! Potrebbe essere disponibile!")
            send_telegram_notification("🚨 PS5 DISPONIBILE O PAGINA CAMBIATA! La frase 'non disponibile per l'acquisto' non è stata trovata sulla pagina:\n" + URL)

    except Exception as e:
        print(f"Errore durante la richiesta: {e}")
        sys.exit(1)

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
