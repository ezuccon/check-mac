# Apple refurbished MacBook watch

Controlla ogni 5 minuti https://www.apple.com/it/shop/refurbished/mac/macbook e invia un messaggio Telegram per ogni MacBook Pro nuovo con almeno 32 GB di RAM che corrisponde ai filtri.

## Setup
1. Crea un bot con @BotFather su Telegram, copia il token. Scrivi un messaggio al bot, poi apri
   `https://api.telegram.org/bot<TOKEN>/getUpdates` e copia `chat.id`.
2. Nel repo GitHub: Settings > Secrets and variables > Actions
   - Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
   - Variables (opzionali): `INCLUDE` (default `macbook pro`; es. `macbook pro,m4`), `EXCLUDE` (es. `neo`), `MAX_PRICE` (es. `1600`), `MIN_RAM_GB` (default `32`)
3. Actions > Apple refurbished watch > Run workflow. La prima esecuzione registra lo stock attuale senza notificare; da lì in poi notifica solo i nuovi arrivi.

Test locale: `python3 watch.py`
