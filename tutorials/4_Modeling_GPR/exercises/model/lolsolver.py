from collections.abc import Callable

from rstt import LOSE, WIN, Duel, ScoreProb


class LoLSolver(ScoreProb):
    def __init__(self, func: Callable[[Duel], list[float]]):
        super().__init__(scores=[WIN, LOSE], func=func)

    def probabilities(self, duel: Duel) -> list[float]: ...
