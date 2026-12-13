import csv
import json
import os
from datetime import datetime

from config.config import Config


def read_status(cfg: Config) -> dict:
    if os.path.exists(cfg.status_file):
        with open(cfg.status_file) as f:
            return json.load(f)
    return {
        "last_event": "NONE",
        "updated_at": "-",
        "dispense_count": 0,
        "bowl_food_g": 0,
        "bowl_water_low": True,
        "hopper_food_g": cfg.hopper_capacity_g,
        "reservoir_water_ml": cfg.reservoir_capacity_ml,
    }


def read_recent_logs(cfg: Config, limit: int = 10) -> list[list[str]]:
    if not os.path.exists(cfg.log_file):
        return []
    with open(cfg.log_file) as f:
        rows = list(csv.reader(f))[1:]
    return rows[-limit:][::-1]


def mark_refilled(cfg: Config) -> dict:
    status = read_status(cfg)
    status["hopper_food_g"] = cfg.hopper_capacity_g
    status["reservoir_water_ml"] = cfg.reservoir_capacity_ml
    status["last_event"] = "MANUAL_REFILL"
    status["updated_at"] = datetime.now().isoformat(timespec="seconds")
    with open(cfg.status_file, "w") as f:
        json.dump(status, f, indent=2)
    return status