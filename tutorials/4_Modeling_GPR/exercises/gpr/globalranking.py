from gpr import GlobalHandler, GPRElo, RegionalRatings

from rstt import Ranking
from rstt.stypes import SPlayer


class GlobalRanking(Ranking):
    def __init__(self, name: str, players: list[SPlayer] | None = None):
        super().__init__(
            name,
            datamodel=RegionalRatings(...),
            estimator=GPRElo(...),
            handler=GlobalHandler(...),
            players=players,
        )

    def forward(self, *args, **kwargs): ...
