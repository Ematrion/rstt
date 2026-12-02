import math
from typing import Any

import rstt.utils.observer as uo
from rstt.game import Duel
from rstt.ranking.datamodel import GaussianModel
from rstt.ranking.estimator import Glicko, Glicko2
from rstt.ranking.observer import BatchGame
from rstt.ranking.ranking import Ranking, get_disamb
from rstt.ranking.rating import Glicko2Rating, GlickoRating
from rstt.stypes import RatingSystem, SPlayer


def get_ratings_for_glicko(prior: RatingSystem, data: dict[str, Any]) -> None:
    data[uo.RATING] = prior.get(data[uo.TEAMS][0][0])
    data[uo.RATINGS_OPPONENTS] = [prior.get(opponent) for opponent in data[uo.TEAMS][1]]


class BasicGlicko(Ranking):
    def __init__(
        self,
        name: str,
        mu: float = 1500.0,
        sigma: float = 350.0,
        minRD: float = 30.0,
        maxRD: float = 350.0,
        c: float = 63.2,
        q: float = math.log(10) / 400,
        lc: int = 400,
        players: list[SPlayer] | None = None,
    ):
        """Simple Glicko system

        Implement A glicko rating system as originaly `proposed <https://www.glicko.net/glicko/glicko.pdf>`_.

        .. note::
            As recommanded in the source paper, the update() method starts by adjusting each players rating before
            processing any game data (sort of a rating decay)


        Attributes
        ----------
        datamodel: :class:`rstt.ranking.datamodel.GaussianModel` (:class:`rstt.ranking.rating.GlickoRating as rating)
        estimator: :class:`rstt.ranking.estimator.Glicko` as estimator
        handler :class:`rstt.ranking.observer.BatchGame` as handler


        Parameters
        ----------
        name : str, optional
            A name to identify the ranking, by default ''
        handler : _type_, optional
            Backend as parameter, by default BatchGame()
            The original recommendation is to update the ranking by grouping matches within rating period.
            Which is what the BatchGame Observer do, (each update call represent one period). To match other glicko, use A GameByGame observer
        mu : float, optional
            Datamodel parameter, the default mu of the rating, by default 1500.0
        sigma : float, optional
           Datamodel parameter, the default sigma of the rating, by default 350.0
        players : Optional[List[SPlayer]], optional
            Players to register in the ranking, by default None
        """
        super().__init__(
            name=name,
            datamodel=GaussianModel(default=GlickoRating(mu, sigma)),
            estimator=Glicko(minRD, maxRD, c, q, lc),
            handler=BatchGame(),
            players=players,
        )
        self.handler.query = get_ratings_for_glicko
        self.handler.output_formater = lambda d, x: (
            uo.new_ratings_groups_to_ratings_dict(d, [[x]])
        )

    @get_disamb
    def __step1(self):
        # TODO: check which player iterator to use
        for player in self:
            rating = self.datamodel.get(player)
            rating.sigma = self.estimator.prePeriod_RD(rating)

    def forward(self, *args, **kwargs):
        self.__step1()
        self.handler.handle_observations(*args, infer=self.estimator, datamodel=self.datamodel, **kwargs
        )


class BasicGlicko2(Ranking):
    def __init__(
        self,
        name: str,
        mu: float = 1500,
        sigma: float = 350,
        volatility: float = 0.06,
        tau: float = 0.3,
        epsilon: float = 0.000000005,
        players: list[SPlayer] | None = None,
    ):
        """Glicko-2 system

        Implement the `glicko-2 <https://www.glicko.net/glicko/glicko2.pdf>`_ rating system as descried by Prof. Mark E. Glickman.


        Attributes
        ----------
        rating: :class:`rstt.ranking.rating.Glicko2Rating`
        datamodel: :class:`rstt.ranking.datamodel.GaussianModel`
        estimator: :class:`rstt.ranking.estimator.Glicko2` as Estimator
        handler :class:`rstt.ranking.observer.BatchGame` as Observer


        Parameters
        ----------
        name : str, optional
            A name to identify the ranking, by default ''
        handler : _type_, optional
            Backend as parameter, by default BatchGame()
            The original recommendation is to update the ranking by grouping matches within rating period.
            Which is what the BatchGame Observer do, (each update call represent one period). To match other glicko, use A GameByGame observer
        mu : float, optional
            Glicko2Rating parameter, the default mu of the rating, by default 1500.0
        sigma : float, optional
            Glicko2Rating parameter, the default sigma of the rating, by default 350.0
        volatility: float, optional
            Glicko2Rating parameter, the default volatility of rating, by default 0.06
        tau: float, optional
            Glicko2 Estimator parameter. Tau constrains the change in volatility over time. Reasonable choices are between 0.3 and 1.2, by default 0.3
        epsilon: float, optional
            Glicko2 Estimator parameter. Convergence tolerance of the Illinois algorithm used in step 5 of rating update, by default 0.000000005
        players : Optional[List[SPlayer]], optional
            Players to register in the ranking, by default None

        """
        super().__init__(
            name,
            datamodel=GaussianModel(
                default=Glicko2Rating(mu=mu, sigma=sigma, volatility=volatility)
            ),
            estimator=Glicko2(tau=tau, mu=mu, epsilon=epsilon),
            handler=BatchGame(),
            players=players,
        )
        self.handler.query = get_ratings_for_glicko
        self.handler.output_formater = lambda d, x: (
            uo.new_ratings_groups_to_ratings_dict(d, [[x]])
        )

    def _estimate_tau(self, tau: float | None = None, *args, **kwargs) -> float:
        """Estimate System Tau value


        Placeholder for tau estimator function. The returned value of this method is assigned to the estimator Glicko2 tau value during the forward() execution.
        The provided implementation let a user pass the tau value via the update() call.

        .. note::
            Glickman does not provide a detail tau estimator.

        Parameters
        ----------
        tau : float, optional
            the system constrain on rating volatility for rating updates, by default None
            If none, this method return the current tau value.

        Return
        ------
        float
            the system new tau.
        """
        # !!! Specification missing -> No system modification
        return tau if tau else self.estimator.tau

    def _adjust_unactive_player_RD(self, games: list[Duel]) -> None:
        """Adjust rating deviation of players


        Player with no game in the rating period have a rating adjustement as recommanded.
        This method is a wrapper arround Glicko2._step6 and is called by the forward method.


        Parameters
        ----------
        games : list[Duel]
            rating period
        """

        """
        NOTE: author note p.8, after step8, before example calculation
            increase RD for player who does not compete during the rating period
        """

        # find unactive players
        players = set(self.datamodel.keys())
        actives = uo.active_players(games)
        unactives = players - set(actives)

        # update rating deviation (RD / sigma)
        for player in unactives:
            # get rating
            rating = self.datamodel.get(player)
            scaled_rating = self.estimator._step2(rating)

            # update phi
            phi = self.estimator._step6(scaled_rating.sigma, scaled_rating.volatility)

            # scale back
            _, post_rd = self._step8(mu_prime=scaled_rating.mu, phi_prime=phi)
            rating.sigma = post_rd

            # push
            self.datamodel.set(player, rating)

    def forward(self, *args, **kwargs):
        """Glicko2 algorithm

        1. adjust rating of unactive player
        2. adapt system parameter tau
        3. update rating
        """

        # unactive players
        self._adjust_unactive_player_RD(*args, **kwargs)

        # adjust tau
        self.estimator._step1(self._estimate_tau(*args, **kwargs))

        # process games
        self.handler.handle_observations(
            *args, infer=self.estimator, datamodel=self.datamodel, **kwargs
        )
