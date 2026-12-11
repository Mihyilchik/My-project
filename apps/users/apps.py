from django.apps import AppConfig
import os
import sys
import threading

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'
    verbose_name = 'Пользователи и профили'

    def ready(self):
        #if 'runserver' in sys.argv and os.environ.get('RUN_MAIN') == 'true':
        #    from .bot_worker import run_bot
        #    bot_thread = threading.Thread(target=run_bot, daemon=True)
        #    bot_thread.start()
        pass