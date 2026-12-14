"""Loopback test harness for the built site and Netlify security policy."""

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import tomllib, os

headers = tomllib.load(open("netlify.toml", "rb"))["headers"][0]["values"]
os.chdir("web/dist")


class Site(SimpleHTTPRequestHandler):
    def end_headers(self):
        for key, value in headers.items():
            self.send_header(key, value)
        super().end_headers()

    def do_GET(self):
        if not os.path.isfile(self.translate_path(self.path)) and "." not in self.path:
            self.path = "/index.html"
        super().do_GET()


ThreadingHTTPServer(("127.0.0.1", 4243), Site).serve_forever()
