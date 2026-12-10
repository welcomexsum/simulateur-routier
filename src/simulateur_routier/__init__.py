"""Package Python de simulation de trafic routier."""

from .models import Road, RoadNetwork, Vehicle
from .simulator import SimulationResult, TrafficSimulation
from .traffic_lights import TrafficLight

__all__ = [
    "Road",
    "RoadNetwork",
    "Vehicle",
    "TrafficLight",
    "TrafficSimulation",
    "SimulationResult",
    "__version__",
]

__version__ = "1.1.0"
