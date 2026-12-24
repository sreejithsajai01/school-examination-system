"""
Phase 1 — Database connection test.
Runs three layers:
  1. Raw psycopg3 binary connect (bypasses Django)
  2. Django get_connection_params() inspection (no actual connect)
  3. Django connection.ensure_connection() + SELECT 1
"""
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

# ── 1. Load settings and check DB config ────────────────────────────────────
import django
django.setup()
print(f"[1] Django {django.__version__} loaded OK", flush=True)

from django.conf import settings as s
db = s.DATABASES["default"]
print(f"[1] DB ENGINE  : {db['ENGINE']}", flush=True)
print(f"[1] DB HOST    : {db['HOST']}", flush=True)
print(f"[1] DB NAME    : {db['NAME']}", flush=True)
print(f"[1] DB USER    : {db['USER']}", flush=True)
print(f"[1] DB OPTIONS : {db['OPTIONS']}", flush=True)

# ── 2. Raw psycopg3 test (direct, no Django) ─────────────────────────────────
print("\n[2] Testing raw psycopg3 connection ...", flush=True)
try:
    import psycopg
    print(f"[2] psycopg {psycopg.__version__} impl={psycopg.pq.__impl__}", flush=True)
    opts = db["OPTIONS"].copy()
    conn = psycopg.connect(
        host=db["HOST"],
        port=int(db["PORT"]),
        dbname=db["NAME"],
        user=db["USER"],
        password=db["PASSWORD"],
        **opts,
    )
    cur = conn.cursor()
    cur.execute("SELECT 1")
    assert cur.fetchone()[0] == 1
    conn.close()
    print("[2] Raw psycopg3 SELECT 1 — OK", flush=True)
except Exception as e:
    print(f"[2] Raw psycopg3 FAILED: {type(e).__name__}: {e}", flush=True)
    sys.exit(1)

# ── 3. Django connection.ensure_connection() ────────────────────────────────
print("\n[3] Testing Django DB connection ...", flush=True)
try:
    from django.db import connection
    connection.ensure_connection()
    with connection.cursor() as cur:
        cur.execute("SELECT 1")
        result = cur.fetchone()[0]
    connection.close()
    assert result == 1
    print("[3] Django connection.ensure_connection() — OK", flush=True)
    print("[3] SELECT 1 result:", result, flush=True)
    print("\n=== DATABASE CONNECTED ===", flush=True)
except Exception as e:
    print(f"[3] Django connection FAILED: {type(e).__name__}: {e}", flush=True)
    import traceback; traceback.print_exc()
    sys.exit(1)
