import contextlib
import functools
import http.server
import sys
import threading


class Quiet(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass


class QuietFiles(Quiet, http.server.SimpleHTTPRequestHandler):
    pass


class HangUpQuietServer(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


@contextlib.contextmanager
def served(handler=QuietFiles, directory=None):
    if directory is not None:
        handler = functools.partial(handler, directory=str(directory))
    server = HangUpQuietServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
