"""Stage 1 placeholder service.

The real behaviour of this stage arrives with the task specification at the 2026-12-15 02:00 KST
kick-off. Until then this file only proves the stage folder can be built and started in a clean
container with no outbound network: it listens on PORT and answers a liveness request.

Standard library only — the image needs no package install at build time.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 - BaseHTTPRequestHandler naming
        if self.path == "/health":
            body = json.dumps({"status": "ok", "stage": 1}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, fmt, *args):  # keep startup visible in docker logs
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"stage-1 placeholder listening on 0.0.0.0:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
