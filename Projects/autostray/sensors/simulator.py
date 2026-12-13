import csv
import os
import random
import time
from datetime import datetime

class PCSimulator:
    def __init__(self, log_file: str) -> None:
        self.food_g = 0
        self.water_low = True
        self.log_file = log_file
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", newline="") as f:
                csv.writer(f).writerow(["timestamp", "event", "food_g", "water_low"])

    def read_food_grams(self) -> int:
        return self.food_g

    def water_is_low(self) -> bool:
        return self.water_low

    def dispense_food_pulse(self, step_g: int) -> None:
        time.sleep(0.25)
        self.food_g += step_g
        self._log("DISPENSE_FOOD")
        print(f"  [SERVO] Dispensing +{step_g}g food (now {self.food_g}g)...")
        

    def dispense_water(self, seconds: float) -> None:
        print(f"  [PUMP] Pumping water for {seconds}s...")
        time.sleep(0.25)
        self.water_low = False
        self._log("DISPENSE_WATER")

    def simulate_consumption(self) -> None:
        self.food_g = max(0, self.food_g - random.randint(60, 140))
        if random.random() < 0.7:
            self.water_low = True
        print(f"  [CONSUME] Bowls now -> Food: {self.food_g}g | Water low: {self.water_low}")

    def _log(self, event: str) -> None:
        with open(self.log_file, "a", newline="") as f:
            csv.writer(f).writerow([datetime.now().isoformat(timespec="seconds"), event, self.food_g, self.water_low])
