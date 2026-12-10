"""Module de gestion des feux de circulation (Traffic Lights)."""

from dataclasses import dataclass

VALID_STATES = ("RED", "GREEN", "ORANGE")
NEXT_STATE = {
    "RED": "GREEN",
    "GREEN": "ORANGE",
    "ORANGE": "RED",
}


@dataclass
class TrafficLight:
    """Représente un feu de circulation contrôlant une intersection ou une route."""

    light_id: str
    state: str = "RED"
    red_duration: float = 10.0
    green_duration: float = 10.0
    orange_duration: float = 3.0
    timer: float = 0.0

    def __post_init__(self) -> None:
        if not self.light_id or not isinstance(self.light_id, str):
            raise ValueError("light_id doit être une chaîne non vide.")
        if self.state not in VALID_STATES:
            raise ValueError(f"État invalide '{self.state}'. États autorisés : {VALID_STATES}.")
        for name, val in (
            ("red_duration", self.red_duration),
            ("green_duration", self.green_duration),
            ("orange_duration", self.orange_duration),
        ):
            if val <= 0:
                raise ValueError(f"{name} doit être strictement positive (reçu {val}).")
        if self.timer < 0:
            raise ValueError("timer doit être positif ou nul.")

    def _current_duration(self) -> float:
        if self.state == "RED":
            return self.red_duration
        if self.state == "GREEN":
            return self.green_duration
        return self.orange_duration

    def change_state(self) -> str:
        """Passe à l'état suivant du cycle RED -> GREEN -> ORANGE -> RED et réinitialise timer."""
        self.state = NEXT_STATE[self.state]
        self.timer = 0.0
        return self.state

    def update(self, elapsed_time: float) -> str:
        """Met à jour timer et change automatiquement d'état si la durée courante est atteinte."""
        if elapsed_time < 0:
            raise ValueError("elapsed_time doit être positif ou nul.")
        self.timer += elapsed_time
        while self.timer >= self._current_duration():
            overflow = self.timer - self._current_duration()
            self.change_state()
            self.timer = overflow
        return self.state

    def can_pass(self) -> bool:
        """Retourne True uniquement lorsque le feu est vert (GREEN)."""
        return self.state in {"GREEN", "ORANGE"}

    def reset(self) -> None:
        """Réinitialise le feu à l'état initial RED et remet timer à zéro."""
        self.state = "RED"
        self.timer = 0.0

    def get_state(self) -> str:
        """Retourne l'état actuel du feu."""
        return self.state
