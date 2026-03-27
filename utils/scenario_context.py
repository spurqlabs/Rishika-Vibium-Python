"""
Scenario context registry.

Set once in environment.py before_scenario, then consumed by
data_reader and any other util that needs to know the active scenario.
"""

_current: dict = {
    "feature_filename": None,
    "scenario_name": None,
}


def set_scenario(feature_filename: str, scenario_name: str) -> None:
    """Called by before_scenario to register the active scenario."""
    _current["feature_filename"] = feature_filename
    _current["scenario_name"] = scenario_name


def get_feature_filename() -> str:
    if not _current["feature_filename"]:
        raise RuntimeError("Scenario context has not been set. Call set_scenario() in before_scenario.")
    return _current["feature_filename"]


def get_scenario_name() -> str:
    if not _current["scenario_name"]:
        raise RuntimeError("Scenario context has not been set. Call set_scenario() in before_scenario.")
    return _current["scenario_name"]


def clear() -> None:
    """Called by after_scenario to reset state between scenarios."""
    _current["feature_filename"] = None
    _current["scenario_name"] = None
