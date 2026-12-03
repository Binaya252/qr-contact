"""Browser smoke for the built React PWA. Requires npm run build --prefix frontend."""
import os, sys, subprocess, tempfile, time, socket
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
url=f'http://127.0.0.1:{port}'
with tempfile.TemporaryDirectory() as tmp:
    env={**os.environ,'QR_DEMO':'1','QR_REACT_BUILD':'1','QR_DB':str(Path(tmp)/'test.sqlite3'),'QR_HOST':'127.0.0.1','PORT':str(port),'QR_PUBLIC_URL':url,'QR_SECURE_COOKIE':'0'}
    proc=subprocess.Popen([sys.executable,'server.py'],cwd=ROOT,env=env)
    try:
        for _ in range(80):
            try:
                with urlopen(url+'/api/v1/health',timeout=1): break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Server failed to start; build the React frontend first')
        with sync_playwright() as p:
            browser=p.chromium.launch();context=browser.new_context(viewport={'width':390,'height':844});page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url);page.get_by_role('button',name='Enter Alex’s demo').click();expect(page.get_by_role('heading',name='Hello, Alex.')).to_be_visible()
            for width in [320,390,768,1440]:
                page.set_viewport_size({'width':width,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'Horizontal overflow at {width}px'
            page.set_viewport_size({'width':390,'height':844})
            page.locator('.mobilebar [data-nav="/contacts"]').click();expect(page.get_by_text('Jordan Lee',exact=True)).to_be_visible()
            page.get_by_role('button',name='＋ Add contact').click();page.locator('#editform [name=name]').fill('Browser test');page.get_by_role('button',name='Save contact').click();expect(page.get_by_text('Browser test',exact=True)).to_be_visible()
            page.locator('.mobilebar [data-nav="/card"]').click();page.locator('#profileform [name=job]').fill('Test director');page.get_by_role('button',name='Save changes').click();expect(page.locator('#preview')).to_contain_text('Test director');expect(page.get_by_role('status')).to_contain_text('Card updated.')
            page.locator('.mobilebar [data-nav="/"]').click();page.get_by_role('button',name='Share QR').click();expect(page.locator('img.qrimage')).to_be_visible();page.get_by_role('button',name='Close dialog').click()
            page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('navigator.serviceWorker.controller !== null')
            assert page.evaluate("caches.keys().then(x=>x.some(k=>k.startsWith('qr-contact-shell-react-')))")
            assert page.evaluate("caches.keys().then(keys=>Promise.all(keys.map(k=>caches.open(k).then(c=>c.keys())))).then(groups=>groups.flat().every(r=>!new URL(r.url).pathname.startsWith('/api/')))")
            context.set_offline(True);page.reload(wait_until='load');expect(page.get_by_role('heading',name="You're offline.")).to_be_visible();context.set_offline(False)
            assert not errors,errors;browser.close()
        print('React browser smoke passed')
    finally:
        proc.terminate();proc.wait(timeout=5)
