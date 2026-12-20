# Apple refurbished MacBook watch

Controlla ogni 5 minuti https://www.apple.com/it/shop/refurbished/mac/macbook e invia un messaggio Telegram per ogni MacBook Pro nuovo con almeno 32 GB di RAM che corrisponde ai filtri.

## Setup
1. Crea un bot con @BotFather su Telegram e copia il token. Scrivi un messaggio al bot.
   Chat ID, uno qualsiasi di questi metodi:
   - Inserisci solo il secret `TELEGRAM_BOT_TOKEN`: al controllo successivo il bot ti scrive il tuo chat ID.
   - Safari > digita a mano `https://api.telegram.org/bot<TOKEN>/getUpdates` > copia il numero dopo `"chat":{"id":`.
     (Non toccare il link da un'altra app: iOS lo apre in Telegram.)
   - Browser > https://web.telegram.org/a/ > apri "Messaggi salvati": il numero dopo `#` nell'indirizzo è il tuo chat ID.
2. Nel repo GitHub: Settings > Secrets and variables > Actions
   - Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
   - Variables (opzionali): `INCLUDE` (default `macbook pro`; es. `macbook pro,m4`), `EXCLUDE` (es. `neo`), `MAX_PRICE` (es. `1600`), `MIN_RAM_GB` (default `32`)
3. Actions > Apple refurbished watch > Run workflow. La prima esecuzione registra lo stock attuale senza notificare; da lì in poi notifica solo i nuovi arrivi.

Test locale: `python3 watch.py`
