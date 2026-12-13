from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    target_food_g: int = 200
    food_pulse_g: int = 50
    max_fill_attempts: int = 6
    water_pump_sec: float = 2.0
    cooldown_sec: int = 5
    camera_index: int = 0
    min_motion_area: int = 4000
    log_file: str = "autostray_log.csv"