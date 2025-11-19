from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from .router import match_route
from .controllers import NotFound


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        match = match_route(path)
        if match is None:
            self._send_not_found()
            return

        controller, action, params = match
        try:
            body = action(**params)
        except NotFound:
            self._send_not_found()
            return

        if not isinstance(body, str):
            body = str(body)

        data = body.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_not_found(self) -> None:
        message = "Not Found"
        data = message.encode("utf-8")
        self.send_response(404)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        # Глушим стандартный HTTP-серверный лог.
        return


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), RequestHandler)
    print(f"Server running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
