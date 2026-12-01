import contextlib
import functools
import io
import pathlib

import localhost


class _Handler(localhost.QuietFiles):
    def __init__(self, *args, other, cors, refuse_fetch, **kw):
        self.other, self.cors, self.refuse_fetch = other, cors, refuse_fetch
        super().__init__(*args, **kw)

    def send_head(self):
        if self.refuse_fetch and "Sec-Fetch-Dest" not in self.headers:
            self.send_error(403)
            return None
        if self.path.startswith("/moved/"):
            self.send_response(302)
            self.send_header("Location", self.path.removeprefix("/moved"))
            self.end_headers()
            return None
        if self.path.split("?")[0].endswith(".html"):
            body = (
                pathlib.Path(self.translate_path(self.path))
                .read_text(encoding="utf8")
                .replace("{{OTHER}}", self.other)
                .encode()
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return io.BytesIO(body)
        return super().send_head()

    def end_headers(self):
        if self.cors:
            self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()


@contextlib.contextmanager
def serve(directory, *, refuse_fetch=False):
    def handler(**kw):
        return functools.partial(_Handler, **kw)

    with (
        localhost.served(
            handler(other=None, cors=True, refuse_fetch=refuse_fetch), directory
        ) as second,
        localhost.served(
            handler(other=second, cors=False, refuse_fetch=False), directory
        ) as first,
    ):
        yield first, second
