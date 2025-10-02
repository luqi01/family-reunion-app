# Deploy checklist (local -> GitHub -> Render)


1. Create a GitHub repo and push all files.


2. On Render:
- New -> Web Service -> connect GitHub -> select repo
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Add env var: `SECRET_KEY` (set a secure value)


3. Add a managed PostgreSQL in Render (New -> PostgreSQL). Link it to the Web Service or copy the DATABASE_URL.


4. Create tables on the production DB:
- Locally in PowerShell:
```ps1
$env:DATABASE_URL = 'postgresql://USER:PASS@HOST:5432/DBNAME'
python manage.py
```
- (Or attach/manage via Render's console)


5. After deploy, visit the public URL Render provides.


Notes:
- If you use Render's managed Postgres, Render will usually set `DATABASE_URL` automatically for the service.
- For quick testing you can leave `DATABASE_URL` unset and the app will use local `family.db` (sqlite).