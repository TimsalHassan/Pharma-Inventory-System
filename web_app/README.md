Medicine Inventory System (Django)

Quick start:

1. Create and activate virtualenv (Windows PowerShell):

python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

2. Run migrations and create superuser:

python manage.py migrate
python manage.py createsuperuser
python manage.py loaddata seed_data.json  # optional if provided

3. Run development server:

python manage.py runserver
or 
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000

Notes:
- Uses SQLite by default. Configure `DATABASES` in `med_inv/settings.py` to use PostgreSQL.
- Static files use default Django staticfiles. Media files uploaded to `media/`.
- Admin: create users with roles (Admin/Staff/Customer). Seed command available.
