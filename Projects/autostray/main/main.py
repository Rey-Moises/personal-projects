import argparse
import time

from config.config import Config
from sensors.simulator import PCSimulator


def dispense_if_needed(sim: PCSimulator, cfg: Config) -> None:
    sim.sync_refill()
    if sim.read_food_grams() <= cfg.food_refill_threshold_g:
        attempts = 0
        while sim.read_food_grams() < cfg.target_food_g and attempts < cfg.max_fill_attempts:
            if sim.hopper_food_g <= 0:
                print("  [WARNING] Hopper empty—stopping food fill.")
                break
            sim.dispense_food_pulse(cfg.food_pulse_g)
            attempts += 1

    if sim.water_is_low():
        sim.dispense_water(cfg.water_pump_sec)


def main() -> None:
    parser = argparse.ArgumentParser(description="AutoStray PC Draft")
    parser.add_argument("--no-cam", action="store_true", help="Run terminal-only without webcam")
    args = parser.parse_args()

    cfg = Config()
    sim = PCSimulator(cfg.log_file)

    if args.no_cam:
        print("Running in terminal-only mode. Press Ctrl+C to stop.")
        while True:
            cmd = input("\n[s] stray arrives | [e] eat/drink | [q] quit: ").strip().lower()
            if cmd == "q":
                break
            elif cmd == "e":
                sim.simulate_consumption()
            elif cmd == "s":
                dispense_if_needed(sim, cfg)
                print(f"[STATUS] Food: {sim.read_food_grams()}g | Water low: {sim.water_is_low()}")
        return
    
    from vision.vision import PCVision

    vision = PCVision(cfg.camera_index, cfg.min_motion_area)
    if not vision.is_open():
        print("Webcam not found. Re-run with --no-cam.")
        return
    
    vision = PCVision(cfg.camera_index, cfg.min_motion_area)
    if not vision.is_open():
        print("Webcam not found. Re-run with --no-cam.")
        return

    last_dispense = 0.0
    stray_already_served = False

    try:
        while True:
            status = f"Food: {sim.read_food_grams()}g/{cfg.target_food_g}g | Water low: {sim.water_is_low()}"
            detected, quit_now, eat_now = vision.check_frame(status)
            if quit_now:
                break
            if eat_now:
                sim.simulate_consumption()

            if not detected:
                stray_already_served = False  # Reset only after the stray leaves
                continue

            now = time.time()
            if not stray_already_served and (now - last_dispense) >= cfg.cooldown_sec:
                print("\n[VISION] Stray detected! Checking bowls...")
                dispense_if_needed(sim, cfg)

                food_now = sim.read_food_grams()
                food_state = "FULL" if food_now >= cfg.target_food_g else f"{food_now}g / {cfg.target_food_g}g"
                water_state = "LOW" if sim.water_is_low() else f"FULL (~{cfg.target_water_ml}mL)"
                print(f"  [STATUS] Food: {food_now}g ({food_state}) | Water: {water_state}")

                last_dispense = time.time()
                stray_already_served = True
    finally:
        vision.close()

if __name__ == "__main__":
    main()