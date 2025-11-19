from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from .router import match_route
from .controllers import NotFound


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._handle_request("GET")

    def do_POST(self) -> None:
        self._handle_request("POST")

    def _handle_request(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        match = match_route(path)
        if match is None:
            self._send_not_found()
            return

        controller, action, params = match

        form_data: dict[str, str] = {}
        if method == "POST":
            length_str = self.headers.get("Content-Length", "0")
            try:
                length = int(length_str)
            except ValueError:
                length = 0
            body_bytes = self.rfile.read(length) if length > 0 else b""
            parsed_body = parse_qs(body_bytes.decode("utf-8"))
            form_data = {k: v[0] for k, v in parsed_body.items()}

        try:
            if action.__name__ == "edit":
                id_str = params.get("id", "0")
                body = action(id=int(id_str), method=method, form_data=form_data)
            else:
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


def run(host: str = "127.0.0.1", port: int = 8002) -> None:
    server = HTTPServer((host, port), RequestHandler)
    print(f"Server running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
