
import threading
import time
import webview

from app import app

def run_server():
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )

if __name__ == "__main__":
    server = threading.Thread(
        target=run_server,
        daemon=True
    )

    server.start()
    time.sleep(1)

    webview.create_window(
        "Train Meme Challenge",
        "http://127.0.0.1:5000",
        width=1100,
        height=750,
        min_size=(700, 500)
    )

    webview.start()
