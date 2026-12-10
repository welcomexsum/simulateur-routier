"""Moteur de simulation de trafic routier avec gestion des feux."""

from dataclasses import dataclass
from .models import RoadNetwork


@dataclass
class SimulationResult:
    """Résultats agrégés d'une exécution de simulation."""

    steps_executed: int
    total_time_s: float
    total_distance_m: float
    average_speed_kmh: float
    congested_roads: list[str]
    final_positions: dict[str, float]


class TrafficSimulation:
    """Exécute la simulation pas à pas sur un réseau routier."""

    def __init__(self, network: RoadNetwork, congestion_threshold_per_lane: float = 2.0) -> None:
        self.network = network
        self.congestion_threshold_per_lane = congestion_threshold_per_lane
        self.elapsed_time_s = 0.0
        self.total_distance_m = 0.0

    def step(self, dt_seconds: float = 1.0) -> None:
        """Avance les véhicules selon l'état des feux puis met à jour les feux."""
        if dt_seconds <= 0:
            raise ValueError("dt_seconds doit être strictement positif.")
        for road_name, road in self.network.roads.items():
            vehicles = self.network.vehicles_on_road(road_name)
            can_move = road.traffic_light.can_pass() if road.traffic_light is not None else True

            if not can_move:
                for vehicle in vehicles:
                    vehicle.speed_kmh = 0.0
            else:
                density = len(vehicles) / road.lanes
                factor = 0.65 if density >= self.congestion_threshold_per_lane else 1.0
                effective_limit = road.speed_limit_kmh * factor
                for vehicle in vehicles:
                    self.total_distance_m += vehicle.advance(
                        dt_seconds=dt_seconds,
                        effective_limit_kmh=effective_limit,
                        road_length_m=road.length_m,
                    )

            if road.traffic_light is not None:
                road.traffic_light.update(dt_seconds)

        self.elapsed_time_s += dt_seconds

    def run(self, steps: int = 10, dt_seconds: float = 1.0) -> SimulationResult:
        """Lance la simulation sur un nombre donné de pas et retourne SimulationResult."""
        if steps <= 0:
            raise ValueError("Le nombre de pas doit être positif.")
        for _ in range(steps):
            self.step(dt_seconds=dt_seconds)

        vehicles = list(self.network.vehicles.values())
        avg_speed = sum(v.speed_kmh for v in vehicles) / len(vehicles) if vehicles else 0.0
        congested = [
            name
            for name, road in self.network.roads.items()
            if (len(self.network.vehicles_on_road(name)) / road.lanes) >= self.congestion_threshold_per_lane
        ]
        positions = {v.vehicle_id: round(v.position_m, 2) for v in vehicles}
        return SimulationResult(
            steps_executed=steps,
            total_time_s=round(self.elapsed_time_s, 2),
            total_distance_m=round(self.total_distance_m, 2),
            average_speed_kmh=round(avg_speed, 2),
            congested_roads=congested,
            final_positions=positions,
        )
