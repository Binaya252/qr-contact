from http.server import ThreadingHTTPServer
from backend.config import HOST, PORT, REACT_BUILD, ROOT
from backend.database import init
from backend.api import Handler

if __name__ == '__main__':
    if REACT_BUILD and not (ROOT/'frontend/dist/sw.js').is_file():
        raise SystemExit('Run npm run build in frontend before enabling QR_REACT_BUILD.')
    init()
    print(f'QR Contact development server: http://{HOST}:{PORT}', flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

