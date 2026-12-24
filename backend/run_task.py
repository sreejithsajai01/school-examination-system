"""
Task runner script. Set TASK env var to control what runs.
Usage: python run_task.py <task>
Tasks: makemigrations, migrate, seed, check
"""
import sys
import os

# Point to venv site-packages
VENV_SP = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend\venv\Lib\site-packages"
ROOT = r"c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend"

sys.path.insert(0, VENV_SP)
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()
print(f"Django {django.__version__} ready", flush=True)

task = sys.argv[1] if len(sys.argv) > 1 else 'check'

if task == 'makemigrations':
    from django.db.migrations.loader import MigrationLoader
    from django.db.migrations.autodetector import MigrationAutodetector
    from django.db.migrations.state import ProjectState
    from django.db.migrations.questioner import NonInteractiveMigrationQuestioner
    from django.db.migrations.writer import MigrationWriter
    from django.apps import apps as django_apps

    loader = MigrationLoader(None, ignore_no_migrations=True)
    autodetector = MigrationAutodetector(
        loader.project_state(),
        ProjectState.from_apps(django_apps),
        NonInteractiveMigrationQuestioner(specified_apps=None, dry_run=False),
    )
    changes = autodetector.changes(graph=loader.graph)

    if not changes:
        print("No changes detected.")
    for app_label, migrations in changes.items():
        mig_dir = os.path.join(ROOT, 'apps', app_label, 'migrations')
        os.makedirs(mig_dir, exist_ok=True)
        init = os.path.join(mig_dir, '__init__.py')
        if not os.path.exists(init):
            open(init, 'w').close()
        for migration in migrations:
            writer = MigrationWriter(migration)
            content = writer.as_string()
            fname = writer.path.split(os.sep)[-1]
            fpath = os.path.join(mig_dir, fname)
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Created: {app_label}/{fname}", flush=True)
    print("makemigrations DONE", flush=True)

elif task == 'migrate':
    from django.core.management import call_command
    call_command('migrate', '--run-syncdb', verbosity=1)
    print("migrate DONE", flush=True)

elif task == 'seed':
    from django.core.management import call_command
    call_command('seed_data')
    print("seed DONE", flush=True)

elif task == 'check':
    from django.core.management import call_command
    call_command('check')
    print("check DONE", flush=True)

elif task == 'createsuperuser_auto':
    from apps.accounts.models import User
    if not User.objects.filter(username='admin').exists():
        u = User.objects.create_superuser('admin', 'admin@school.local', 'admin123')
        u.role = 'ADMIN'
        u.save()
        print("Superuser admin created", flush=True)
    else:
        print("admin already exists", flush=True)
