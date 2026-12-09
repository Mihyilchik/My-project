import time
import requests
from django.conf import settings
from django.db import close_old_connections
from apps.users.models import Profile

def run_bot():
    BOT_TOKEN = settings.TELEGRAM_BOT_TOKEN
    if not BOT_TOKEN:
        print("⚠️ ВНИМАНИЕ: TELEGRAM_BOT_TOKEN не найден в .env. Бот не запущен.")
        return

    URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"
    print(" Telegram-бот успешно запущен в фоновом режиме...")
    
    last_update_id = None

    while True:
        close_old_connections()
        
        try:
            url = URL + "getUpdates"
            params = {'timeout': 20, 'offset': last_update_id}
            response = requests.get(url, params=params, timeout=25)
            updates = response.json()
            
            if updates and updates.get("result"):
                for update in updates["result"]:
                    last_update_id = update["update_id"] + 1
                    message = update.get("message")
                    
                    if message and "text" in message:
                        text = message["text"]
                        chat_id = message["chat"]["id"]
                        
                        if text.startswith("/start"):
                            parts = text.split()
                            if len(parts) > 1:
                                token = parts[1]
                                try:
                                    profile = Profile.objects.get(telegram_link_token=token)
                                    profile.telegram_chat_id = str(chat_id)
                                    profile.notification_method = 'telegram'
                                    profile.save()
                                    
                                    payload = {'chat_id': chat_id, 'text': f" Успешно! Ваш Telegram привязан к аккаунту <b>{profile.user.username}</b>.", 'parse_mode': 'HTML'}
                                    requests.post(URL + "sendMessage", json=payload)
                                except Profile.DoesNotExist:
                                    pass
                                except Exception:
                                    pass
        except Exception as e:
            print(f" Ошибка сети бота (нет связи с Telegram). Работа бота остановлена до перезапуска сервера.")
            print(f"Детали: {e}")
            break 
        
        time.sleep(1)