"""
For Niharika - a little bouquet, made with code.

Run it:
    py rose_day.py

It starts a tiny local web server (Python standard library only,
nothing to install) and opens the animation in your browser:
ASCII portrait -> sealed envelope -> opening letter -> blooming
rose -> 3D rotating bouquet.

Tip: put a photo named  portrait.jpg  in this same folder and the
first scene becomes her ASCII portrait automatically.
Press Ctrl+C in this window to stop the server.
"""

import functools
import http.server
import socketserver
import threading
import webbrowser
from pathlib import Path

# --- personalise here -------------------------------------------
NAME = "Niharika"          # shown in the letter and finale
PORT = 8765                # local port; change if it is busy
# ----------------------------------------------------------------

HERE = Path(__file__).resolve().parent


def main() -> None:
    if not (HERE / "index.html").exists():
        raise SystemExit("index.html not found - keep it next to rose_day.py")

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(HERE)
    )
    # allow_reuse_address so re-running right away never fails
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as server:
        url = f"http://127.0.0.1:{PORT}/index.html"
        print(f"For {NAME} - opening {url}", flush=True)
        print("Tap to skip a scene, drag to rotate the bouquet.")
        print("Press Ctrl+C to stop.")
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped. Happy Monthly Anniversary!")


if __name__ == "__main__":
    main()
