from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    # Bowl baseline: IKEA UTSADD 11cm x 4cm (240g empty stoneware)
    bowl_tare_g: int = 240

    # Food baseline: TOEI Salmon Tuna Cat Dry Food (80g-100g serving)
    target_food_g: int = 95
    food_refill_threshold_g: int = 20   # ~20% (avoids 0g load-cell drift + stale kibble)
    food_pulse_g: int = 25
    max_fill_attempts: int = 5          # Hard cap at 125g to prevent overflow

    # Water baseline: ~200 mL safe fill
    target_water_ml: int = 200
    water_refill_threshold_ml: int = 100  # 50% threshold
    water_pump_sec: float = 2.0

    # System & Vision
    cooldown_sec: int = 5
    camera_index: int = 0
    min_motion_area: int = 4000
    log_file: str = "autostray_log.csv"