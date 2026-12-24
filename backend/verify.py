"""Verify Django setup, DB connection, migrations, and existing tables."""
import sys, os

ROOT = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

import django
django.setup()
print(f"Django {django.__version__} OK", flush=True)

from django.db import connection

# DB ping
cursor = connection.cursor()
cursor.execute("SELECT 1")
print("DB connection: OK", flush=True)

# Show existing tables
cursor.execute(
    "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename"
)
tables = [r[0] for r in cursor.fetchall()]
print(f"Existing tables in DB ({len(tables)}):", flush=True)
for t in tables:
    print(f"  {t}", flush=True)

# Show Django migration state
from django.db.migrations.executor import MigrationExecutor
executor = MigrationExecutor(connection)
plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
print(f"\nMigrations to apply: {len(plan)}", flush=True)
for mig, backwards in plan[:20]:
    print(f"  {'<--' if backwards else '-->'} {mig}", flush=True)

print("\nDONE", flush=True)
