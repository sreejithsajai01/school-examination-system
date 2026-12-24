import sys, os
sys.path.insert(0, r'c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend\venv\Lib\site-packages')
sys.path.insert(0, r'c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend')
os.chdir(r'c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django
django.setup()
print(f"Django {django.__version__} OK", flush=True)

from django.db import connection
cursor = connection.cursor()
cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
tables = [r[0] for r in cursor.fetchall()]
print(f"Tables in DB: {len(tables)}", flush=True)
for t in tables:
    print(f"  {t}", flush=True)
