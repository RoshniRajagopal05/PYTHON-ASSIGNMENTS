from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent

API_PRODUCTS_PATH = ROOT / "api_products.json"


class MockSourceHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/products":
            body = API_PRODUCTS_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return

        pages = {
            "/static-products": ("static_products.html", "text/html; charset=utf-8"),
            "/dynamic-products": ("dynamic_products.html", "text/html; charset=utf-8"),
        }
        if self.path in pages:
            filename, content_type = pages[self.path]
            body = (ROOT / filename).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404, "Mock source not found")

    def log_message(self, format, *args):
        print(f"[MOCK SERVER] {args[0]}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), MockSourceHandler)
    print("Mock sources running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping mock source server...")
    finally:
        server.server_close()
