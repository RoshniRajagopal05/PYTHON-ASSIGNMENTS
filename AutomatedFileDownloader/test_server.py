
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

SERVER_DIR = BASE_DIR / "test_server_files"

SERVER_DIR.mkdir(exist_ok=True)


def create_sample_files():

    # Minimal valid PDF
    pdf_objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 300 200] /Resources << >> /Contents 4 0 R >> endobj\n",
        b"4 0 obj << /Length 0 >> stream\nendstream endobj\n"
    ]

    pdf = b"%PDF-1.4\n"
    offsets = [0]

    for obj in pdf_objects:
        offsets.append(len(pdf))
        pdf += obj

    xref_offset = len(pdf)

    pdf += b"xref\n0 5\n"
    pdf += b"0000000000 65535 f \n"

    for offset in offsets[1:]:
        pdf += f"{offset:010d} 00000 n \n".encode()

    pdf += (
        b"trailer << /Size 5 /Root 1 0 R >>\n"
        + f"startxref\n{xref_offset}\n".encode()
        + b"%%EOF"
    )

    (SERVER_DIR / "sample.pdf").write_bytes(pdf)

    # CSV sample
    (SERVER_DIR / "sample.csv").write_text(
        "Name,Department,Salary\n"
        "Arun,Python,30000\n"
        "Meera,Java,35000\n"
        "Rahul,Testing,28000\n",
        encoding="utf-8"
    )

    # TXT sample
    (SERVER_DIR / "sample.txt").write_text(
        "Automated File Downloader\n"
        "This is a local test file.\n"
        "Download completed successfully.\n",
        encoding="utf-8"
    )

    print("[SUCCESS] Sample files created.")


class CustomHandler(SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(
            *args,
            directory=str(SERVER_DIR),
            **kwargs
        )


def start_server():

    create_sample_files()

    server_address = ("127.0.0.1", 8000)

    server = ThreadingHTTPServer(
        server_address,
        CustomHandler
    )

    print("\nLocal HTTP server started!")
    print("URL: http://127.0.0.1:8000")
    print("Files: /sample.pdf, /sample.csv, /sample.txt")
    print("Press CTRL+C to stop the server.\n")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nServer stopped.")

    finally:
        server.server_close()


if __name__ == "__main__":
    start_server()
