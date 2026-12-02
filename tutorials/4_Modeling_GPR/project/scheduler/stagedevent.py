from rstt import BetterWin, Competition, Duel, SuccessRanking, DoubleEliminationBracket
from rstt.ranking.ranking import Ranking
from rstt.stypes import SPlayer, Solver


class StagedEvent(Competition):
    def __init__(
        self,
        name: str,
        seeding: Ranking,
        stages: list[type[Competition]],
        stage_names: list[str],
        solver: Solver = BetterWin(),
        cashprize: dict[int, float] | None = None,
    ):
        super().__init__(name, seeding, solver, cashprize)

        # params
        self.tournaments = stages
        self.stage_names = stage_names

        # logic
        self.stages: list[Competition] | None = None
        self.current: int | None = None
        self.round_games: list[Duel] | None = None
        self.live_ranking = seeding

    # abstract method override
    def generate_games(self) -> list[Duel]:
        self.round_games = self.stages[self.current].generate_games()
        return self.round_games

    def _end_of_stage(self) -> bool:
        return len(self.stages) == len(self.tournaments) and all(
            [stage.over() for stage in self.stages]
        )

    def _standing(self) -> dict[SPlayer, int]:
        return self.stages[-1].standing()

    # optional override
    def _initialise(self) -> None:
        self.stages = []
        self.current = 0
        self._new_stage()

    def _update(self) -> None:
        stage = self.stages[self.current]
        stage.edit(self.round_games)
        self.round_games = None
        if not stage.live():
            stage.trophies()
            self.current += 1
            if self.current < len(self.tournaments):
                self._new_stage()

    # specific
    def _new_stage(self):
        tournament = self.tournaments[self.current]
        stage_name = f"{self.name()}{self.stage_names[self.current]}"
        stage = tournament(
            name=stage_name, seeding=self.live_ranking, solver=self.solver
        )
        stage.registration(self.qualification())
        stage.start()
        self.stages.append(stage)
        self._fix_deb()

    def qualification(self) -> list[SPlayer]:
        return self.participants()

    def _fix_deb(self):
        if isinstance(self.stages[self.current], DoubleEliminationBracket):
            self.played_matches += self.stages[self.current].games(by_rounds=True)


class StagedEventV2(StagedEvent):
    def __init__(
        self,
        name: str,
        seeding: Ranking,
        stages: list[Competition],
        stage_names: list[str],
        solver: Solver = BetterWin(),
        cashprize: dict[int, float] | None = None,
    ):
        super().__init__(name, seeding, stages, stage_names, solver, cashprize)

        # qualif/ elimination
        self.invited: list[list[SPlayer]] = None
        self.qualified: list[list[int]] = None
        self.live_ranking = SuccessRanking(
            f"{self.name()} - Ranking", window_range=len(self.tournaments), tops=1
        )

    # override
    def _standing(self) -> dict[SPlayer, int]:
        return {team: self.live_ranking[team] + 1 for team in self.participants()}

    def _update(self) -> None:
        stage = self.stages[self.current]
        stage.edit(self.round_games)
        self.round_games = None
        if not stage.live():
            stage.trophies()
            self.current += 1

            # update ranking
            self.update_live_ranking(stage)

            # next stage
            if self.current < len(self.tournaments):
                self._new_stage()

    def registration(self, invited: list[list[SPlayer]], qualified: list[list[int]]):
        self.invited = invited
        self.qualified = qualified
        participants = []
        for invitation in invited:
            participants += invitation

        # make sure all participants are tracked by the ranking and the super class
        self.live_ranking.add(participants)
        return super().registration(participants)

    def qualification(self) -> list[SPlayer]:
        if self.qualified[self.current]:
            return (
                self.invited[self.current]
                + self.live_ranking[self.qualified[self.current]]
            )
        else:
            return self.invited[self.current]

    def update_live_ranking(self, stage: Competition) -> None:
        nb = len(self.participants())
        total = nb ** (self.current + 1)
        points = {i: total - i for i in range(1, nb + 1)}
        self.live_ranking.update(event=stage, relevance=points)
