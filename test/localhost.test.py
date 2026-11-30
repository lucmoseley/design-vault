import contextlib
import io
import os
import socket
import struct
import sys
import tempfile
import threading
import typing
import unittest
import urllib.error
import urllib.request
import warnings
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import localhost  # noqa: E402

# A guess, unmeasured: one localhost request and answer (#736).
REQUEST_S = 10
# guess, past any socket buffer between the server and a client that hung up, #736
PAST_SOCKET_BUFFERS_BYTES = 100 * 65536


def error_handled(test):
    done = threading.Event()
    original = localhost.HangUpQuietServer.handle_error

    def handle_error(self, *args):
        try:
            original(self, *args)
        finally:
            done.set()

    test.enterContext(
        mock.patch.object(localhost.HangUpQuietServer, "handle_error", handle_error)
    )
    return done


def port_of(origin):
    return int(origin.rsplit(":", 1)[1])


class Served(unittest.TestCase):
    def test_it_serves_the_directory_it_is_given(self):
        with tempfile.TemporaryDirectory() as site:
            with open(os.path.join(site, "a.txt"), "w", encoding="utf8") as fh:
                fh.write("here")
            with (
                localhost.served(directory=site) as origin,
                urllib.request.urlopen(f"{origin}/a.txt", timeout=REQUEST_S) as got,
            ):
                self.assertEqual(got.read(), b"here")

    def test_its_port_is_closed_once_it_ends_not_left_to_the_collector(self):
        with warnings.catch_warnings(record=True) as warned:
            warnings.simplefilter("always", ResourceWarning)
            with localhost.served() as origin:
                port = port_of(origin)
        self.assertEqual([str(w.message) for w in warned], [])
        with self.assertRaises(ConnectionRefusedError):
            socket.create_connection(("127.0.0.1", port), timeout=REQUEST_S).close()

    def test_a_handler_on_quiet_serves_no_file_it_does_not_answer_itself_736(self):
        class Own(localhost.Quiet):
            @typing.override
            def do_GET(self):
                self.send_response(204)
                self.end_headers()

        with localhost.served(Own) as origin:
            request = urllib.request.Request(f"{origin}/README.md", method="HEAD")
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(request, timeout=REQUEST_S)
        self.assertEqual(raised.exception.code, 501)

    def test_a_client_hanging_up_before_its_answer_prints_nothing_736(self):
        hung_up, done = threading.Event(), error_handled(self)

        class Late(localhost.Quiet):
            @typing.override
            def do_GET(self):
                hung_up.wait(REQUEST_S)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"x" * PAST_SOCKET_BUFFERS_BYTES)

        printed = io.StringIO()
        with (
            contextlib.redirect_stderr(printed),
            localhost.served(Late) as origin,
        ):
            port = port_of(origin)
            client = socket.create_connection(("127.0.0.1", port), REQUEST_S)
            client.sendall(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")
            client.setsockopt(
                socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)
            )
            client.close()
            hung_up.set()
            self.assertTrue(done.wait(REQUEST_S))  # #736
        self.assertEqual(printed.getvalue(), "")

    def test_any_other_error_in_a_handler_still_prints_its_traceback(self):
        done = error_handled(self)

        class Broken(localhost.Quiet):
            @typing.override
            def do_GET(self):
                raise ValueError("planted")

        printed = io.StringIO()
        with (
            contextlib.redirect_stderr(printed),
            localhost.served(Broken) as origin,
        ):
            with self.assertRaises((urllib.error.URLError, ConnectionError)):
                urllib.request.urlopen(origin, timeout=REQUEST_S)
            self.assertTrue(done.wait(REQUEST_S))  # #736
        self.assertIn("ValueError: planted", printed.getvalue())


if __name__ == "__main__":
    unittest.main()
