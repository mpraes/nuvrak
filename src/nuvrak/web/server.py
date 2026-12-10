"""Lightweight multi-threaded HTTP server for Nuvrak."""

from __future__ import annotations

import gzip
import json
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from rich.panel import Panel
from rich.text import Text

from nuvrak.ui import console
from nuvrak.web.highlighting import get_pygments_css
from nuvrak.web.index import KnowledgeIndex

STATIC_DIR = Path(__file__).resolve().parent / "static"


class NuvrakHTTPServer(ThreadingHTTPServer):
    """Threading HTTP server holding the shared in-memory knowledge index."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        index: KnowledgeIndex,
        *,
        quiet: bool = True,
    ) -> None:
        self.index = index
        self.quiet = quiet
        super().__init__(server_address, NuvrakRequestHandler)

    def server_close(self) -> None:
        try:
            super().server_close()
        finally:
            self.index.close()


class NuvrakRequestHandler(BaseHTTPRequestHandler):
    """HTTP/1.1 request handler serving the Nuvrak web UI and JSON API."""

    protocol_version = "HTTP/1.1"
    server: NuvrakHTTPServer

    def log_message(self, format: str, *args) -> None:
        if not self.server.quiet:
            super().log_message(format, *args)

    def _accepts_gzip(self) -> bool:
        header = self.headers.get("Accept-Encoding", "")
        return "gzip" in header.lower()

    def _send_bytes(
        self,
        body: bytes,
        content_type: str,
        status: HTTPStatus = HTTPStatus.OK,
        *,
        cache_control: str = "no-cache",
    ) -> None:
        use_gzip = len(body) >= 1024 and self._accepts_gzip()
        payload = gzip.compress(body, compresslevel=6) if use_gzip else body

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", cache_control)
        self.send_header("X-Content-Type-Options", "nosniff")
        if use_gzip:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        self.end_headers()
        self.wfile.write(payload)

    def _send_json(
        self,
        data: dict,
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._send_bytes(body, "application/json; charset=utf-8", status)

    def _send_error_json(self, status: HTTPStatus, message: str) -> None:
        self._send_json({"error": message}, status=status)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path in {"/", "/index.html"}:
            html_bytes = (STATIC_DIR / "index.html").read_bytes()
            self._send_bytes(html_bytes, "text/html; charset=utf-8")
            return

        if path == "/static/styles.css":
            base_css = (STATIC_DIR / "styles.css").read_text(encoding="utf-8")
            combined_css = f"{base_css}\n\n/* Pygments Syntax Highlighting */\n{get_pygments_css()}\n"
            self._send_bytes(
                combined_css.encode("utf-8"),
                "text/css; charset=utf-8",
            )
            return

        if path == "/static/app.js":
            js_bytes = (STATIC_DIR / "app.js").read_bytes()
            self._send_bytes(js_bytes, "application/javascript; charset=utf-8")
            return

        if path == "/api/health":
            self._send_json({"status": "ok", "count": self.server.index.count})
            return

        if path == "/api/resources":
            self._send_json(self.server.index.list_all())
            return

        if path == "/api/search":
            params = parse_qs(parsed.query)
            result = self.server.index.search(
                query=params.get("q", [""])[0],
                technology=params.get("technology", [None])[0],
                resource_type=params.get("type", [None])[0],
                category=params.get("category", [None])[0],
                status=params.get("status", [None])[0],
            )
            self._send_json(result)
            return

        if path.startswith("/api/resources/"):
            resource_id = unquote(path.removeprefix("/api/resources/")).strip("/")
            if not resource_id:
                self._send_error_json(HTTPStatus.BAD_REQUEST, "Missing resource id.")
                return
            detail = self.server.index.get_detail(resource_id)
            if detail is None:
                self._send_error_json(HTTPStatus.NOT_FOUND, "Resource not found.")
                return
            self._send_json(detail)
            return

        self._send_error_json(HTTPStatus.NOT_FOUND, "Not found.")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/reload":
            # Drain any optional request body so HTTP/1.1 keep-alive stays clean.
            content_length = int(self.headers.get("Content-Length", "0") or "0")
            if content_length > 0:
                self.rfile.read(content_length)

            self.server.index.reload()
            self._send_json(self.server.index.list_all())
            return

        self._send_error_json(HTTPStatus.NOT_FOUND, "Not found.")


def create_server(
    knowledge_dir: Path,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    quiet: bool = True,
) -> NuvrakHTTPServer:
    """Create a configured Nuvrak HTTP server bound to host and port."""

    index = KnowledgeIndex(knowledge_dir)
    return NuvrakHTTPServer((host, port), index, quiet=quiet)


def serve(
    knowledge_dir: Path,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    open_browser: bool = False,
) -> None:
    """Start the Nuvrak web server and block until interrupted."""

    server = create_server(knowledge_dir, host=host, port=port, quiet=True)
    bound_host, bound_port = server.server_address[:2]
    display_host = "127.0.0.1" if bound_host in {"0.0.0.0", ""} else bound_host
    url = f"http://{display_host}:{bound_port}"

    banner = Text()
    banner.append("NUVRAK", style="bold cyan")
    banner.append(" Web\n", style="bold white")
    banner.append("URL: ", style="dim")
    banner.append(f"{url}\n", style="bold green")
    banner.append("Indexed: ", style="dim")
    banner.append(f"{server.index.count} resources\n", style="white")
    banner.append("Press Ctrl+C to stop.", style="dim")

    console.print(Panel(banner, border_style="cyan", padding=(1, 3)))

    if open_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        console.print("\n[dim]Nuvrak web server stopped.[/dim]")
    finally:
        server.server_close()
