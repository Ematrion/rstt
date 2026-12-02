"""Modules defining SPlayer

SPlayer is the notion of competitors facing each others. They are elemts of :class:`rstt.ranking.ranking.Ranking`, and participants in :class:`rstt.stypes.SMatch`
"""

from .basicplayer import BasicPlayer
from .gaussian import GaussianPlayer
from .player import Player
from .playerTVS import (
    CyclePlayer,
    ExponentialPlayer,
    JumpPlayer,
    LogisticPlayer,
    PlayerTVS,
)

__all__ = [
    "BasicPlayer",
    "CyclePlayer",
    "ExponentialPlayer",
    "GaussianPlayer",
    "JumpPlayer",
    "LogisticPlayer",
    "Player",
    "PlayerTVS",
]
