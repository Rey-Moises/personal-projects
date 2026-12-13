import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, redirect, render_template

from config.config import Config
from dashboard.storage import mark_refilled, read_recent_logs, read_status

app = Flask(__name__)
cfg = Config()


@app.route("/")
def index():
    s = read_status(cfg)
    food_pct = max(0, min(100, round((s["hopper_food_g"] / cfg.hopper_capacity_g) * 100)))
    water_pct = max(0, min(100, round((s["reservoir_water_ml"] / cfg.reservoir_capacity_ml) * 100)))
    logs = read_recent_logs(cfg)
    return render_template("index.html", s=s, cfg=cfg, food_pct=food_pct, water_pct=water_pct, logs=logs)


@app.route("/api/status")
def api_status():
    return jsonify(read_status(cfg))


@app.route("/refill", methods=["POST"])
def refill():
    mark_refilled(cfg)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)