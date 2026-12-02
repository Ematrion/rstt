"""Implement classic and usefull Ranking System"""

from .basicElo import BasicElo
from .basicGlicko import BasicGlicko, BasicGlicko2
from .basicOS import BasicOS
from .consensus import BTRanking, WinRate
from .successRanking import SuccessRanking

__all__ = [
    "BTRanking",
    "BasicElo",
    "BasicGlicko",
    "BasicGlicko2",
    "BasicOS",
    "SuccessRanking",
    "WinRate",
]
