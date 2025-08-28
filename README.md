# DRF_TO_DO_LIST

## Running locally (dev)

1. Use Docker Image for DB, if Postgres not installed:
    ```bash
   docker compose up -d
    ```

2. Create venv:
   python -m venv .venv
   source .venv/bin/activate

3. Install:
   pip install -r requirements.txt

4. Create .env (see .env.example)

5. Run migrations:
   python manage.py makemigrations
   python manage.py migrate

6. Create superuser:
   python manage.py createsuperuser --email admin@example.com

7. Start server:
   python manage.py runserver

8. Swagger:
   http://127.0.0.1:8000/api/docs/

## Logs

- Application logs: `logs/app.log`
- Error logs (server & DB errors): `logs/errors.log`
