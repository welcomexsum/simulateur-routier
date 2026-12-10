"""Tests unitaires et paramétrés pour le module traffic_lights et son intégration."""

import pytest

from simulateur_routier import Road, RoadNetwork, TrafficLight, TrafficSimulation, Vehicle


def test_create_valid_traffic_light():
    light = TrafficLight(light_id="TL-1", state="RED", red_duration=10.0, green_duration=15.0, orange_duration=3.0)
    assert light.light_id == "TL-1"
    assert light.get_state() == "RED"
    assert light.timer == 0.0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"red_duration": 0},
        {"red_duration": -5.0},
        {"green_duration": 0},
        {"green_duration": -2.0},
        {"orange_duration": 0},
        {"orange_duration": -1.0},
        {"state": "BLUE"},
        {"timer": -0.5},
    ],
)
def test_invalid_parameters_rejected(kwargs):
    params = {
        "light_id": "TL-ERR",
        "state": "RED",
        "red_duration": 10.0,
        "green_duration": 10.0,
        "orange_duration": 3.0,
        "timer": 0.0,
    }
    params.update(kwargs)
    with pytest.raises(ValueError):
        TrafficLight(**params)


@pytest.mark.parametrize(
    "initial_state, expected_next",
    [
        ("RED", "GREEN"),
        ("GREEN", "ORANGE"),
        ("ORANGE", "RED"),
    ],
)
def test_change_state_cycle(initial_state, expected_next):
    light = TrafficLight(light_id="TL-CYCLE", state=initial_state, timer=4.0)
    new_state = light.change_state()
    assert new_state == expected_next
    assert light.get_state() == expected_next
    assert light.timer == 0.0


@pytest.mark.parametrize(
    "initial_state, elapsed, expected_state, expected_timer",
    [
        ("RED", 5.0, "RED", 5.0),
        ("RED", 10.0, "GREEN", 0.0),
        ("GREEN", 12.0, "ORANGE", 0.0),
        ("ORANGE", 3.0, "RED", 0.0),
        ("RED", 11.5, "GREEN", 1.5),
    ],
)
def test_update_automatic_transition(initial_state, elapsed, expected_state, expected_timer):
    light = TrafficLight(
        light_id="TL-UPD",
        state=initial_state,
        red_duration=10.0,
        green_duration=12.0,
        orange_duration=3.0,
    )
    light.update(elapsed)
    assert light.get_state() == expected_state
    assert light.timer == pytest.approx(expected_timer)


def test_update_negative_elapsed_rejected():
    light = TrafficLight(light_id="TL-NEG")
    with pytest.raises(ValueError):
        light.update(-1.0)


@pytest.mark.parametrize(
    "state, expected_can_pass",
    [
        ("RED", False),
        ("ORANGE", False),
        ("GREEN", True),
    ],
)
def test_can_pass_all_states(state, expected_can_pass):
    light = TrafficLight(light_id="TL-PASS", state=state)
    assert light.can_pass() is expected_can_pass


def test_reset_restores_red_and_zero_timer():
    light = TrafficLight(light_id="TL-RST", state="GREEN", green_duration=10.0)
    light.update(4.5)
    assert light.get_state() == "GREEN"
    assert light.timer == 4.5
    light.reset()
    assert light.get_state() == "RED"
    assert light.timer == 0.0


@pytest.mark.parametrize(
    "state, should_move",
    [
        ("RED", False),
        ("ORANGE", False),
        ("GREEN", True),
    ],
)
def test_vehicle_behavior_with_traffic_light(state, should_move):
    net = RoadNetwork()
    light = TrafficLight(
        light_id="TL-INT",
        state=state,
        red_duration=10.0,
        green_duration=10.0,
        orange_duration=5.0,
    )
    net.add_road(Road("Intersection_1", length_m=1000.0, speed_limit_kmh=72.0, lanes=2, traffic_light=light))
    v = Vehicle("V1", road_name="Intersection_1", max_speed_kmh=90.0)
    net.add_vehicle(v)

    sim = TrafficSimulation(net)
    sim.step(dt_seconds=2.0)

    if should_move:
        assert v.position_m > 0.0
        assert v.speed_kmh == 72.0
    else:
        assert v.position_m == 0.0
        assert v.speed_kmh == 0.0


def test_vehicle_resumes_when_light_turns_green():
    net = RoadNetwork()
    light = TrafficLight(light_id="TL-RES", state="RED", red_duration=4.0, green_duration=10.0, orange_duration=3.0)
    net.add_road(Road("R1", length_m=1000.0, speed_limit_kmh=72.0, lanes=2))
    net.set_traffic_light("R1", light)
    v = Vehicle("V1", road_name="R1")
    net.add_vehicle(v)

    sim = TrafficSimulation(net)
    sim.step(dt_seconds=4.0)  # Pendant RED : véhicule arrêté, puis feu passe à GREEN
    assert v.position_m == 0.0
    assert light.get_state() == "GREEN"

    sim.step(dt_seconds=2.0)  # Pendant GREEN : véhicule reprend son déplacement (72 km/h = 20 m/s * 2s = 40 m)
    assert v.position_m == pytest.approx(40.0)
    assert v.speed_kmh == 72.0
