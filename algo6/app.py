from flask import Flask, render_template
from flask_socketio import SocketIO
from ws_module import ws_connect
import threading
import queue

app = Flask(__name__)

# Stable and modern
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Queue for ultra fast non-blocking emits
message_queue = queue.Queue()

@app.route("/")
def index():
    return render_template("index.html")


def handle_ws_message(msg):
    if msg.get("type") != "v2/ticker":
        return

    symbol = msg.get("symbol")
    if symbol not in ["BTCUSD", "ETHUSD", "SOLUSD", "XRPUSD"]:
        return

    price = float(msg.get("mark_price", 0))

    # Push to queue instead of direct emit
    message_queue.put({
        "symbol": symbol,
        "price": price
    })


# Worker that sends to frontend as fast as possible
def emit_worker():
    while True:
        data = message_queue.get()
        socketio.emit("ticker_update", data)


def start_ws():
    ws_connect(
        tickers=["BTCUSD", "ETHUSD", "SOLUSD", "XRPUSD"],
        on_message=handle_ws_message
    )


def launch_threads():
    threading.Thread(target=start_ws, daemon=True).start()
    threading.Thread(target=emit_worker, daemon=True).start()


if __name__ == "__main__":
    launch_threads()
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)