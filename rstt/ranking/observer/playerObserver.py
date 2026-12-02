"""Player based Observers"""

import rstt.utils.observer as uo

from .obs import ObsTemplate


class PlayerChecker(ObsTemplate):
    def __init__(self):
        """Update Procedure based on Player's data

        Iterate over a list of SPlayer, each triggering a estimator.rate()
        call and the new ratings are instantly pushed in the datamodel.
        The assumption is that the player instance itself contains all
        the necessary informations to compute a rating.

        .. caution::
            Prior ratings, stored in the datamodel, are ignored and not passed to the estimator.
            The output of the estimator.rate defines the post ratings,
            which can introduce inconsistency in rating type for the datamodel.

        Observations
        ------------
        player : SMatch, optional
            a game justifying a ranking update, by default None
        players : list[SMatch], optional
            a list of games, by default None
        team : Event, optional
            the observer uses Event.games() to extract the observations, by defualt None
        teams : list[Event], optional
            a list of Event, by default None
        event : Event, optional
            the observer uses Event.games() to extract the observations, by defualt None
        events: list[Event], optional
            a list of Event, by default None

        Datamodel
        ---------
        Rating: any
            Game based observers make no assumption on ratings type.

        Estimator.rate
        ------------
        player: SPlayer
        """
        super().__init__()
        self.convertor = uo.to_list_of_players
        self.extractor = lambda players: [{uo.PLAYER: player} for player in players]
        self.query = uo.no_query
        self.output_formater = uo.new_player_rating
        self.push = uo.push_new_ratings
