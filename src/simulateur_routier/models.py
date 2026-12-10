"""Modèles de domaine du simulateur routier."""

from dataclasses import dataclass, field
from typing import Optional

from .traffic_lights import TrafficLight


@dataclass
class Road:
    """Représente un tronçon routier éventuellement contrôlé par un feu de circulation."""

    name: str
    length_m: float
    speed_limit_kmh: float = 90.0
    lanes: int = 2
    traffic_light: Optional[TrafficLight] = None

    def __post_init__(self) -> None:
        if self.length_m <= 0:
            raise ValueError("La longueur de la route doit être positive.")
        if self.speed_limit_kmh <= 0:
            raise ValueError("La limitation de vitesse doit être positive.")
        if self.lanes < 1:
            raise ValueError("Le nombre de voies doit être au moins égal à 1.")


@dataclass
class Vehicle:
    """Représente un véhicule circulant sur une route du réseau."""

    vehicle_id: str
    road_name: str
    position_m: float = 0.0
    speed_kmh: float = 0.0
    max_speed_kmh: float = 110.0

    def advance(self, dt_seconds: float, effective_limit_kmh: float, road_length_m: float) -> float:
        """Fait avancer le véhicule pendant dt_seconds et retourne la distance parcourue."""
        if dt_seconds < 0:
            raise ValueError("Le pas de temps doit être positif.")
        target_speed = min(self.max_speed_kmh, effective_limit_kmh)
        self.speed_kmh = max(0.0, target_speed)
        distance_m = (self.speed_kmh / 3.6) * dt_seconds
        new_pos = self.position_m + distance_m
        if new_pos > road_length_m:
            distance_m = max(0.0, road_length_m - self.position_m)
            self.position_m = road_length_m
        else:
            self.position_m = new_pos
        return distance_m


@dataclass
class RoadNetwork:
    """Conteneur du réseau routier, des véhicules et des feux associés."""

    roads: dict[str, Road] = field(default_factory=dict)
    vehicles: dict[str, Vehicle] = field(default_factory=dict)

    def add_road(self, road: Road) -> None:
        if road.name in self.roads:
            raise ValueError(f"La route '{road.name}' existe déjà.")
        self.roads[road.name] = road

    def get_road(self, name: str) -> Road:
        if name not in self.roads:
            raise KeyError(f"Route inconnue : '{name}'.")
        return self.roads[name]

    def set_traffic_light(self, road_name: str, traffic_light: TrafficLight) -> None:
        """Associe un feu de circulation à une route existante."""
        road = self.get_road(road_name)
        road.traffic_light = traffic_light

    def add_vehicle(self, vehicle: Vehicle) -> None:
        road = self.get_road(vehicle.road_name)
        if vehicle.vehicle_id in self.vehicles:
            raise ValueError(f"Le véhicule '{vehicle.vehicle_id}' existe déjà.")
        if vehicle.position_m < 0 or vehicle.position_m > road.length_m:
            raise ValueError("Position initiale hors limites de la route.")
        self.vehicles[vehicle.vehicle_id] = vehicle

    def vehicles_on_road(self, road_name: str) -> list[Vehicle]:
        self.get_road(road_name)
        return [v for v in self.vehicles.values() if v.road_name == road_name]

    def summary(self) -> dict[str, int]:
        return {"roads": len(self.roads), "vehicles": len(self.vehicles)}
