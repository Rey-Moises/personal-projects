import json

from config.config import Config
from main.main import dispense_if_needed
from sensors.simulator import PCSimulator


def make_sim(tmp_path, monkeypatch, hopper_g: int = 1000, reservoir_ml: int = 1000) -> PCSimulator:
    monkeypatch.setattr("sensors.simulator.time.sleep", lambda _: None)
    return PCSimulator(
        log_file=str(tmp_path / "test_log.csv"),
        status_file=str(tmp_path / "status.json"),
        hopper_g=hopper_g,
        reservoir_ml=reservoir_ml,
    )


def test_refills_empty_food_and_water(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch)

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() >= cfg.target_food_g
    assert sim.water_is_low() is False


def test_skips_food_above_20g_threshold(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch)
    sim.food_g = 21
    sim.water_low = False

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() == 21


def test_triggers_food_at_20g_threshold(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch)
    sim.food_g = 20
    sim.water_low = False

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() == 95


def test_water_refills_when_food_is_full(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch)
    sim.food_g = 95
    sim.water_low = True

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() == 95
    assert sim.water_is_low() is False


def test_max_fill_attempts_safety_cap(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch)
    sim.water_low = False
    calls = 0

    def stuck_pulse(step_g: int) -> None:
        nonlocal calls
        calls += 1

    monkeypatch.setattr(sim, "dispense_food_pulse", stuck_pulse)
    dispense_if_needed(sim, cfg)

    assert calls == cfg.max_fill_attempts


def test_stops_when_hopper_and_reservoir_empty(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch, hopper_g=0, reservoir_ml=0)

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() == 0
    assert sim.water_is_low() is True


def test_partial_hopper_never_goes_negative(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch, hopper_g=30, reservoir_ml=0)

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() == 30
    assert sim.hopper_food_g == 0


def test_dashboard_manual_refill_syncs_to_simulator(tmp_path, monkeypatch) -> None:
    cfg = Config()
    sim = make_sim(tmp_path, monkeypatch, hopper_g=0, reservoir_ml=0)

    with open(sim.status_file, "w") as f:
        json.dump({
            "last_event": "MANUAL_REFILL",
            "hopper_food_g": 1000,
            "reservoir_water_ml": 1000,
        }, f)

    dispense_if_needed(sim, cfg)

    assert sim.read_food_grams() >= cfg.target_food_g
    assert sim.water_is_low() is False
    assert sim.hopper_food_g == 900
    assert sim.reservoir_water_ml == 900