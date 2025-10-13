# app.py
from flask import Flask, render_template, request, jsonify
import pandas as pd, os
import psutil
from detector import start_capture, stop_capture, LOG_FILE

app = Flask(__name__)

@app.route("/")
def index():
    # Get available interfaces
    interfaces = psutil.net_if_addrs().keys()
    return render_template("index.html", interfaces=interfaces)

@app.route("/start", methods=["POST"])
def start():
    iface = request.form.get("interface")
    if iface:
        start_capture(iface)
        return jsonify({"status": f"Started capturing on {iface}"})
    return jsonify({"status": "No interface selected"}), 400

@app.route("/stop")
def stop():
    stop_capture()
    return jsonify({"status": "Stopped capturing"})

@app.route("/data")
def get_data():
    if not os.path.exists(LOG_FILE):
        return jsonify({"packets": [], "stats": {}, "graph": {}})

    df = pd.read_csv(LOG_FILE)
    if df.empty:
        return jsonify({"packets": [], "stats": {}, "graph": {}})

    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s")
    recent = df.tail(25)
    df["timestamp_str"] = df["timestamp"].dt.strftime("%H:%M:%S")

    stats = {
        "total_packets": len(df),
        "suspected_loops": int(df["suspect"].sum()),
        "unique_flows": df.groupby(["src", "dst"]).ngroups
    }

    graph = {
        "timestamps": df["timestamp_str"].tolist()[-30:],
        "ttl_changes": df["ttl_change"].tolist()[-30:]
    }

    return jsonify({
        "packets": recent.to_dict(orient="records"),
        "stats": stats,
        "graph": graph
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
