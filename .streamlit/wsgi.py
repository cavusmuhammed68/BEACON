"""Production entry point.

Windows (waitress):   waitress-serve --listen=*:8000 wsgi:app
Linux (gunicorn):     gunicorn -w 2 -b 0.0.0.0:8000 wsgi:app
Set BEACON_SECRET_KEY and BEACON_CONTACT_EMAIL in the environment first.
"""
from beacon import create_app

app = create_app()
