import os
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get('QR_DB', ROOT/'data'/'contacts.sqlite3'))
PORT = int(os.environ.get('PORT', '8000'))
HOST = os.environ.get('QR_HOST', '127.0.0.1')
PUBLIC_URL = os.environ.get('QR_PUBLIC_URL', f'http://127.0.0.1:{PORT}').rstrip('/')
SECURE_COOKIE = os.environ.get('QR_SECURE_COOKIE', '1' if PUBLIC_URL.startswith('https://') else '0') == '1'
REACT_BUILD = os.environ.get('QR_REACT_BUILD', '0') == '1'
DEMO = os.environ.get('QR_DEMO', '0') == '1'
parsed = urlsplit(PUBLIC_URL)
if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.path or parsed.query or parsed.fragment or parsed.username:
    raise ValueError('QR_PUBLIC_URL must be an HTTP(S) origin without a path')

