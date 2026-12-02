"""Package for automated matches generation procedure

RSTT consider scheduler in competition as a large notion covering both sport tournaments and live-matchmaking.
"""

from .tournament import (
    Competition,
    DoubleEliminationBracket,
    RandomRound,
    RoundRobin,
    SingleEliminationBracket,
    Snake,
    SwissBracket,
    SwissRound,
)

__all__ = [
    "Competition",
    "DoubleEliminationBracket",
    "RandomRound",
    "RoundRobin",
    "SingleEliminationBracket",
    "Snake",
    "SwissBracket",
    "SwissRound",
]
