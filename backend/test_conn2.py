import sys
sys.path.insert(0, r'c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend\venv\Lib\site-packages')

print("Testing connection variants...", flush=True)

try:
    import psycopg
    print(f"psycopg: {psycopg.__version__} binary={psycopg.pq.__impl__}", flush=True)

    # Try with explicit conninfo string including connect_timeout
    conninfo = (
        "host=ep-curly-glitter-boauv746-pooler.c-11.us-east-2.aws.neon.tech "
        "port=5432 "
        "dbname=neondb "
        "user=neondb_owner "
        "password=npg_yzhqUIX7QC5V "
        "sslmode=require "
        "connect_timeout=10"
    )
    print("Trying conninfo string...", flush=True)
    conn = psycopg.connect(conninfo)
    cur = conn.cursor()
    cur.execute("SELECT 1")
    print("Connected OK!", flush=True)
    conn.close()
except Exception as e:
    print(f"conninfo failed: {type(e).__name__}: {str(e)[:200]}", flush=True)
    import traceback; traceback.print_exc()

print("DONE", flush=True)
