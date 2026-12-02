import inspect
from collections.abc import Callable
from typing import Any

from typeguard import typechecked

from rstt import Duel
from rstt.stypes import Event, RatingSystem, SMatch, SPlayer

# --- Observation's Data --- #
PLAYER = "player"
PLAYERS = "players"
TEAM = "team"
TEAMS = "teams"
RATINGS_GROUPS = "rating_groups"
RATINGS_OPPONENTS = "ratings_opponents"
RATING = "rating"
RATING1 = "rating1"
RATING2 = "rating2"
RANKS = "ranks"
SCORES = "scores"
WEIGTS = "weights"
NEW_RATINGS = "new_ratings"


# --- CONVERTOR --- #
@typechecked
def to_list_of_games(
    game: SMatch | None = None,
    games: list[SMatch] | None = None,
    event: Event | None = None,
    events: list[Event] | None = None,
):
    observations = []
    if game:
        observations.append(game)
    if games:
        observations += games
    if event:
        observations += event.games()
    if events:
        for ev in events:
            observations += ev.games()
    # NOBUG: user responsability to not pass a given game multiple time (or allow it)
    return observations


@typechecked
def to_list_of_players(
    player: SPlayer | None = None,
    players: list[SPlayer] | None = None,
    team: SPlayer | None = None,
    teams: list[SPlayer] | None = None,
    game: SMatch | None = None,
    games: list[SMatch] | None = None,
    event: Event | None = None,
    events: list[Event] | None = None,
    # standing: Optional[Standing] = None,
    # ranking: Optional[Ranking] = None
) -> list[SPlayer]:
    observations = []
    if player:
        observations.append(player)
    if players:
        observations += players
    if team:
        observations.append(team)
    if teams:
        observations += teams
    if game:
        observations += game.players()
    if games:
        for game in games:
            observations += game.players()
    if event:
        observations += event.participants()
    if events:
        for ev in events:
            observations += ev.participants()
    # if standing:
    #    observations += standing.keys()
    # if ranking:
    #    observations += ranking.players()
    # NOBUG: user responsability to not pass a given player multiple time (or allow it)
    return observations


# --- EXTRACTOR --- #
def duel_data(duel: SMatch) -> dict[str, Any]:
    # returned value
    data: dict[str, Any] = {}

    # data_points are game summary
    data[TEAMS] = duel.teams()
    data[SCORES] = duel.scores()
    data[RANKS] = duel.ranks()
    return data


def players_records(duels: list[Duel]) -> list[dict[str, Any]]:
    # returned value
    datas = []
    for player in active_players(duels):
        # game relevant to the player
        targets = [duel for duel in duels if player in duel]

        # data_points as player 'performance summary'
        data_point = {}
        data_point[TEAMS] = [[player], [duel.opponent(player) for duel in targets]]
        data_point[SCORES] = [duel.score(player) for duel in targets]

        datas.append(data_point)
    return datas


# --- QUERY --- #
def get_ratings_groups_of_teams_from_datamodel(
    prior: RatingSystem, data: dict[str, Any]
) -> None:
    # inplace data editing
    data[RATINGS_GROUPS] = [
        [prior.get(player) for player in team] for team in data[TEAMS]
    ]


def get_rating_of_player(prior: RatingSystem, data: dict[str, Any]):
    data[RATING] = prior.get(data[PLAYER])


# --- FORMATER --- #
def new_ratings_groups_to_ratings_dict(data: dict[str, Any], output: list[list[Any]]):
    # inplace data editing
    data[NEW_RATINGS] = {}
    for team, team_ratings in zip(data[TEAMS], output):
        for player, rating in zip(team, team_ratings):
            data[NEW_RATINGS][player] = rating


def new_player_rating(data: dict[str, Any], output: Any):
    data[NEW_RATINGS] = {data[PLAYER]: output}


# --- PUSH --- #
def push_new_ratings(data: dict[str, Any], posteriori: RatingSystem):
    for player, rating in data[NEW_RATINGS].items():
        posteriori.set(player, rating)


# --- Clean Method Calls --- #
def get_function_args(func: Callable):
    return inspect.getfullargspec(func).args


def filter_valid_args(args_name: list[str], **kwargs):
    return {key: value for key, value in kwargs.items() if key in args_name}


def call_function_with_args(func: Callable, **kwargs):
    func_args = get_function_args(func)
    call_args = filter_valid_args(args_name=func_args, **kwargs)
    return func(**call_args)


# --- Others --- #
def active_players(games: list[SMatch]) -> list[SPlayer]:
    return list(
        set(
            [
                player
                for players in [game.players() for game in games]
                for player in players
            ]
        )
    )


# --- no processing --- #
def no_convertion(*args, **kwargs) -> Any:
    # !!! probably not what a user expect. BUT what does he expect ?
    # NOTE: also, this module is definitly not for users
    return (*args, *kwargs)


def no_extraction(observations: Any) -> Any:
    return observations


def no_query(prior: RatingSystem, data: Any):
    pass


def no_formating(data: Any, output: Any):
    pass


def no_push(data: Any, posteriori: RatingSystem):
    pass
