import json
import os
from utils.scenario_context import get_feature_filename, get_scenario_name

_TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'test_data')

_file_cache: dict = {}


def _load_feature_data(feature_name: str) -> dict:
    """Load and cache the JSON file matching the feature file name."""
    if feature_name not in _file_cache:
        file_path = os.path.join(_TEST_DATA_DIR, f'{feature_name}.json')
        if not os.path.exists(file_path):
            raise FileNotFoundError(
                f"Test data file not found: {file_path}\n"
                f"Expected: test_data/{feature_name}.json"
            )
        with open(file_path, 'r') as f:
            _file_cache[feature_name] = json.load(f)
    return _file_cache[feature_name]


def get_test_data() -> dict:
    """
    Return test data for the currently running scenario.

    Derives the data file from scenario_context:
      feature_filename  →  e.g. 'leave_module.feature'
                        →  loads  test_data/leave_module.json
      scenario_name     →  key inside that JSON file
    """
    feature_filename = get_feature_filename()
    scenario_name = get_scenario_name()

    base_name = os.path.splitext(os.path.basename(feature_filename))[0]
    feature_data = _load_feature_data(base_name)

    if scenario_name not in feature_data:
        raise KeyError(
            f"No test data found for scenario: '{scenario_name}'\n"
            f"Add an entry in test_data/{base_name}.json"
        )

    return feature_data[scenario_name]
