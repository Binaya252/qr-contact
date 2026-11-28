from http.server import ThreadingHTTPServer
from backend.config import HOST, PORT
from backend.database import init
from backend.api import Handler

if __name__ == '__main__':
    init()
    print(f'QR Contact development server: http://{HOST}:{PORT}', flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

