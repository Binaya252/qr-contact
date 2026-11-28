import hashlib, time, threading, secrets
from collections import OrderedDict
from backend.config import SECURE_COOKIE

def pw(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 250000).hex()

def session_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def session_cookie(token='', max_age=604800):
    return f'qr_session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age={max_age}' + ('; Secure' if SECURE_COOKIE else '')

_lock = threading.Lock()
_attempts = OrderedDict()
def allow_auth(key, limit=15, window=300):
    now = time.monotonic()
    with _lock:
        count, until = _attempts.get(key, (0, now + window))
        if now >= until: count, until = 0, now + window
        _attempts[key] = (count+1, until)
        _attempts.move_to_end(key)
        while len(_attempts) > 10000: _attempts.popitem(last=False)
        return count < limit

