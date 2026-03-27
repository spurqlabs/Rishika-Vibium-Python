import json
import os

_CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')
_TEST_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'testData.json')

_config_cache = None
_test_data_cache = None


def get_config() -> dict:
    global _config_cache
    if _config_cache is None:
        with open(_CONFIG_PATH, 'r') as f:
            _config_cache = json.load(f)
    return _config_cache


def get_test_data() -> dict:
    global _test_data_cache
    if _test_data_cache is None:
        with open(_TEST_DATA_PATH, 'r') as f:
            _test_data_cache = json.load(f)
    return _test_data_cache


def get_base_url() -> str:
    cfg = get_config()
    return cfg['application']['baseUrl']


def get_login_url() -> str:
    cfg = get_config()
    return cfg['application']['baseUrl'] + cfg['application']['loginUrl']


def get_leave_module_url() -> str:
    cfg = get_config()
    return cfg['application']['baseUrl'] + cfg['application']['leaveModuleUrl']


def get_add_entitlement_url() -> str:
    cfg = get_config()
    return cfg['application']['baseUrl'] + cfg['application']['addEntitlementUrl']


def get_timeout(key: str = 'pageLoad') -> int:
    return get_config()['timeouts'].get(key, 30000)


def get_credentials(user_type: str = 'validUser') -> dict:
    return get_test_data()['credentials'][user_type]


def is_headless() -> bool:
    return get_config()['browser'].get('headless', False)


def get_screenshots_dir() -> str:
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    return os.path.join(base, get_config()['execution']['screenshotsDir'])


def get_reports_dir() -> str:
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    return os.path.join(base, get_config()['execution']['reportsDir'])
