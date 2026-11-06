"""Read-only loopback review server. No app proxy, write endpoints or runtime data."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[3]
REVIEW = Path(__file__).resolve().parent
PAGE = '/' + str(REVIEW.relative_to(ROOT)) + '/index.html'
FOLDERS = [REVIEW, ROOT / 'web/src/ai-project/assets/aixora',
           ROOT / 'web/src/ai-project/assets/proposal-fonts', ROOT / 'web/src/assets/fonts']
FILES = [ROOT / 'web/src/ai-project/capstone.js',
         ROOT / 'docs/design/aixora-vc-options-2026-11-06/content.js']

class Preview(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def permitted(self):
        path = unquote(urlsplit(self.path).path)
        if path == '/':
            self.send_response(302)
            self.send_header('Location', PAGE)
            self.end_headers()
            return False
        target = (ROOT / path.lstrip('/')).resolve()
        allowed = target in FILES or any(target.is_relative_to(p) for p in FOLDERS)
        if not allowed or not target.is_file():
            self.send_error(403)
            return False
        return True

    def do_GET(self):
        if not self.permitted():
            return
        super().do_GET()

    def do_HEAD(self):
        if not self.permitted():
            return
        super().do_HEAD()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *_):
        pass

if __name__ == '__main__':
    print('AIXORA five editions: http://127.0.0.1:4411' + PAGE, flush=True)
    ThreadingHTTPServer(('127.0.0.1', 4411), Preview).serve_forever()
