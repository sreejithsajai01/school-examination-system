"""Run Django migrate. Run with venv Python."""
import sys, os

ROOT = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()
sys.stdout.write(f"Django {django.__version__} ready\n"); sys.stdout.flush()

# Quick DB test
from django.db import connection
sys.stdout.write("Pinging DB...\n"); sys.stdout.flush()
cursor = connection.cursor()
cursor.execute("SELECT 1")
sys.stdout.write("DB ping OK\n"); sys.stdout.flush()

from django.core.management import call_command
sys.stdout.write("Running migrate...\n"); sys.stdout.flush()
call_command('migrate', verbosity=1, stdout=sys.stdout, stderr=sys.stderr)
sys.stdout.write("MIGRATE DONE\n"); sys.stdout.flush()
