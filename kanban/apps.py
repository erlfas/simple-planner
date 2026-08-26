import os
import sys
from django.apps import AppConfig

class KanbanConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'kanban'

    def ready(self):
        # Print database in use once on server start / test execution
        if os.environ.get('RUN_MAIN') == 'true' or 'runserver' not in sys.argv:
            if any(cmd in sys.argv for cmd in ['runserver', 'gunicorn', 'uvicorn']):
                from django.db import connection
                vendor = connection.vendor.upper()
                db_name = connection.settings_dict.get('NAME', 'unknown')
                print(f"[*] [Simple planner] Database in use: {vendor} -> {db_name}")
