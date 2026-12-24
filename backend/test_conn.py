import sys, os
sys.path.insert(0, r'c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend\venv\Lib\site-packages')

print("Testing psycopg3 binary connection to Neon...", flush=True)
try:
    import psycopg
    from psycopg import pq
    print(f"psycopg version: {psycopg.__version__}, impl: {pq.__impl__}", flush=True)

    url = "postgresql://neondb_owner:npg_yzhqUIX7QC5V@ep-curly-glitter-boauv746-pooler.c-11.us-east-2.aws.neon.tech/neondb?sslmode=require"
    print("Connecting (timeout=15s)...", flush=True)
    conn = psycopg.connect(url, connect_timeout=15)
    cur = conn.cursor()
    cur.execute("SELECT version()")
    row = cur.fetchone()
    print(f"SUCCESS: {row[0][:80]}", flush=True)
    cur.execute("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename")
    tables = [r[0] for r in cur.fetchall()]
    print(f"Existing tables ({len(tables)}): {tables[:10]}", flush=True)
    conn.close()
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}", flush=True)
    import traceback; traceback.print_exc()
print("DONE", flush=True)
