import csv
import json
import os
import random
import time
from datetime import datetime


class PCSimulator:
    def __init__(
        self,
        log_file: str,
        status_file: str = "status.json",
        hopper_g: int = 1000,
        reservoir_ml: int = 1000,
        water_dispense_ml: int = 100,
    ) -> None:
        self.food_g = 0
        self.water_low = True
        self.hopper_food_g = hopper_g
        self.reservoir_water_ml = reservoir_ml
        self.water_dispense_ml = water_dispense_ml
        self.dispense_count = 0
        self.log_file = log_file
        self.status_file = status_file

        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", newline="") as f:
                csv.writer(f).writerow(["id", "timestamp", "event", "food_g", "water_low", "hopper_food_g", "reservoir_water_ml"])
        self._save_status("INIT")

    def read_food_grams(self) -> int:
        return self.food_g

    def water_is_low(self) -> bool:
        return self.water_low

    def simulate_consumption(self) -> None:
        self.food_g = max(0, self.food_g - random.randint(60, 140))
        if random.random() < 0.7:
            self.water_low = True
        self._save_status("CONSUME")
        print(f"  [CONSUME] Bowls now -> Food: {self.food_g}g | Water low: {self.water_low}")

    def _save_status(self, last_event: str) -> None:
        data = {
            "last_event": last_event,
            "updated_at": datetime.now().isoformat(timespec="seconds"),
            "dispense_count": self.dispense_count,
            "bowl_food_g": self.food_g,
            "bowl_water_low": self.water_low,
            "hopper_food_g": self.hopper_food_g,
            "reservoir_water_ml": self.reservoir_water_ml,
        }
        with open(self.status_file, "w") as f:
            json.dump(data, f, indent=2)

    def _log(self, event: str) -> None:
        self._save_status(event)
        with open(self.log_file, "a", newline="") as f:
            csv.writer(f).writerow([
                self.dispense_count,
                datetime.now().isoformat(timespec="seconds"),
                event,
                self.food_g,
                self.water_low,
                self.hopper_food_g,
                self.reservoir_water_ml,
            ])
    def sync_refill(self) -> None:
            if os.path.exists(self.status_file):
                with open(self.status_file) as f:
                    data = json.load(f)
                if data.get("last_event") == "MANUAL_REFILL":
                    self.hopper_food_g = data["hopper_food_g"]
                    self.reservoir_water_ml = data["reservoir_water_ml"]
                    self._save_status("REFILL_SYNCED")
                    print(f"  [REFILL] Synced from dashboard -> Hopper: {self.hopper_food_g}g | Water: {self.reservoir_water_ml}mL")

    def dispense_food_pulse(self, step_g: int) -> None:
        if self.hopper_food_g <= 0:
            print("  [WARNING] Hopper empty (0g)! Refill via dashboard.")
            return
        time.sleep(0.25)
        actual = min(step_g, self.hopper_food_g)
        self.food_g += actual
        self.hopper_food_g -= actual
        self.dispense_count += 1
        self._log("DISPENSE_FOOD")
        print(f"  [SERVO] Dispensing +{actual}g food (bowl: {self.food_g}g | hopper left: {self.hopper_food_g}g)")

    def dispense_water(self, seconds: float) -> None:
        if self.reservoir_water_ml <= 0:
            print("  [WARNING] Water reservoir empty (0mL)! Skipping pump.")
            return
        print(f"  [PUMP] Pumping water for {seconds}s...")
        time.sleep(0.25)
        self.water_low = False
        self.reservoir_water_ml = max(0, self.reservoir_water_ml - self.water_dispense_ml)
        self.dispense_count += 1
        self._log("DISPENSE_WATER")