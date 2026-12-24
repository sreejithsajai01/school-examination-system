"""
Master setup script — runs with system Python.
1. Runs DB migrations via venv Python
2. Creates superuser
3. Runs npm install for frontend
4. Seeds demo data
Writes all output to run_all.log
"""
import subprocess
import sys
import os
import time

LOG = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\run_all.log"
ROOT = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system"
BACKEND = os.path.join(ROOT, "backend")
FRONTEND = os.path.join(ROOT, "frontend")
VENV_PY = os.path.join(BACKEND, "venv", "Scripts", "python.exe")
NPM = r"C:\Program Files\nodejs\npm.cmd"

def log(msg):
    ts = time.strftime('%H:%M:%S')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

def run(cmd, cwd=None, timeout=300):
    log(f"RUN: {' '.join(cmd)}")
    try:
        r = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True,
            timeout=timeout, encoding='utf-8', errors='replace'
        )
        if r.stdout: log(r.stdout[-2000:])
        if r.stderr: log("STDERR: " + r.stderr[-1000:])
        log(f"EXIT: {r.returncode}")
        return r.returncode == 0, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        log(f"TIMEOUT after {timeout}s")
        return False, '', 'timeout'
    except Exception as e:
        log(f"ERROR: {e}")
        return False, '', str(e)

open(LOG, 'w').close()
log("=== SCHOOL EXAM SETUP ===")

# ── 1. DB migrate ────────────────────────────────────────────────────────────
log("--- STEP 1: Django migrate ---")
ok, out, err = run([VENV_PY, "do_migrate.py"], cwd=BACKEND, timeout=120)
if not ok:
    log("migrate failed — checking if tables already exist via psycopg direct...")
    # Try direct psycopg
    ok2, _, _ = run([VENV_PY, "test_conn2.py"], cwd=BACKEND, timeout=30)

# ── 2. Create superuser ───────────────────────────────────────────────────────
log("--- STEP 2: Create admin user ---")
seed_script = os.path.join(BACKEND, "create_admin.py")
with open(seed_script, 'w') as f:
    f.write("""
import sys, os
sys.path.insert(0, r'c:\\Users\\fozzthefozz\\Desktop\\school-examination-syste\\school-examination-system\\backend')
os.chdir(r'c:\\Users\\fozzthefozz\\Desktop\\school-examination-syste\\school-examination-system\\backend')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django; django.setup()
from apps.accounts.models import User
if not User.objects.filter(username='admin').exists():
    u = User.objects.create_superuser('admin', 'admin@school.local', 'admin123')
    u.role = 'ADMIN'; u.first_name = 'Admin'; u.last_name = 'User'; u.save()
    print('Created admin user: admin / admin123')
else:
    print('admin user already exists')
for uname, pwd, role, fn, ln in [
    ('teacher','teacher123','TEACHER','Demo','Teacher'),
    ('examcontroller','exam123','EXAM_CONTROLLER','Exam','Controller'),
    ('principal','principal123','PRINCIPAL','School','Principal'),
]:
    if not User.objects.filter(username=uname).exists():
        u = User.objects.create_user(uname, f'{uname}@school.local', pwd)
        u.role = role; u.first_name = fn; u.last_name = ln; u.save()
        print(f'Created user: {uname} / {pwd} role={role}')
print('USERS DONE')
""")
run([VENV_PY, seed_script], cwd=BACKEND, timeout=30)

# ── 3. npm install ────────────────────────────────────────────────────────────
log("--- STEP 3: npm install ---")
ok, out, err = run([NPM, "install", "--loglevel", "warn"], cwd=FRONTEND, timeout=300)
if ok:
    log("npm install DONE")
else:
    log(f"npm install FAILED: {err[:500]}")

log("=== SETUP COMPLETE ===")
log(f"Backend: cd backend && venv\\Scripts\\python.exe manage.py runserver")
log(f"Frontend: cd frontend && npm run dev")
