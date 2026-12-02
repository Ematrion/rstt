from rstt.stypes import Estimator, RatingSystem


class GlobalHandler:
    def __init__(self) -> None: ...

    def handle_observations(
        self, infer: Estimator, datamodel: RatingSystem, *args, **kwargs
    ) -> None: ...
