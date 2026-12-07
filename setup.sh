#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
umask 077
unset POSTGRES_HOST POSTGRES_PORT POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD
export SQLITE_PATH="$PWD/backend/demo.sqlite3"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=backend python -m unittest discover -s tests -v
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
python backend/manage.py test training --noinput
python backend/manage.py migrate
python backend/manage.py shell -c "from training.models import Employee,Session; from django.core.management import call_command; call_command('seed_demo') if not Employee.objects.exists() and not Session.objects.exists() else print('Existing local demo data preserved')"
(cd frontend; npm install --no-audit --no-fund; npm run build)
echo 'Local installation and all configured tests passed.'
echo 'Launch: bash run_local.sh'
if [[ "${1:-}" == --publish-private || "${1:-}" == --publish-public ]]; then
  repo="AbdellahKah/enterprise-training-management-platform"
  gh auth status
  if gh repo view "$repo" >/dev/null 2>&1; then echo "Repository already exists; refusing to overwrite: $repo"; exit 1; fi
  test ! -e .git
  git init -b main
  git add .github .gitignore README.md backend compose.yaml docs examples frontend requirements.txt run_local.sh setup.sh tests
  git diff --cached --check
  git commit -m 'Initial portfolio release: enterprise training management platform'
  visibility=--private
  [[ "$1" == --publish-public ]] && visibility=--public
  gh repo create "$repo" "$visibility" --source=. --remote=origin --push --description 'Independent training management demo with Django, React, PostgreSQL, employee ingestion and mathematical allocation.'
  gh repo edit "$repo" --add-topic data-engineering --add-topic django --add-topic react --add-topic typescript --add-topic postgresql --add-topic optimization --add-topic training-management
  echo "Repository created. CI runs automatically; GitHub Pages and licensing are separate optional steps."
fi
