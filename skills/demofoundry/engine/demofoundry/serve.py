"""No-cache static server for proof pages and technique cards.

  python -m demofoundry serve [port] [--root DIR]

A normal static server lets the browser keep old CSS (``@import``-ed sheets even stay in
memory across navigations), and a proof page then reports results for styles you already
changed. This one sends no-store on every response.
"""
import argparse
import errno
import functools
import http.server
import os
import socket
import sys


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache'); self.send_header('Expires', '0')
        super().end_headers()

    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    # SO_REUSEADDR only means "rebind right after a restart" on macOS and Linux, but on
    # Windows it lets a second server bind a port another one is listening on, so two
    # serves would share 8777 and answer requests at random. Claim the port exclusively there.
    allow_reuse_address = os.name != 'nt'

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main(argv=None):
    ap = argparse.ArgumentParser(prog='demofoundry serve', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port', nargs='?', type=int, default=8777)
    ap.add_argument('--root', default='.')
    a = ap.parse_args(argv)
    port, root = a.port, a.root
    handler = functools.partial(Handler, directory=os.path.abspath(root))
    try:
        server = Server(('127.0.0.1', port), handler)
    except OSError as error:
        if error.errno == errno.EADDRINUSE:
            sys.exit(f'Port {port} is already in use. Choose another port with df serve <port>.')
        if error.errno == errno.EACCES:
            # Windows also answers this for ports it reserves (Hyper-V, WSL); low ports elsewhere
            sys.exit(f'Port {port} is not allowed here (permission denied). Choose another port with df serve <port>.')
        raise
    with server as s:
        # flush: run in the background with a pipe, the line (and the URL) would otherwise wait for exit
        print(f'serving {os.path.abspath(root)} on http://127.0.0.1:{port} (no-store)', flush=True)
        s.serve_forever()
