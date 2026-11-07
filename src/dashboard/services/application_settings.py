"""Application settings available independently of project selection."""

import threading

from reconciliation.core import settings
from reconciliation.model.workspace_usage import workspace_summary

_save_lock = threading.Lock()


def snapshot(review=None):
    """Read shared settings, retaining refresh guidance for the active shared project."""
    if review is not None and review.config_path.resolve() == settings.CONFIG_PATH.resolve():
        return {**review.settings(), 'scope': 'application'}
    config = settings.load_config(settings.CONFIG_PATH, check_models=False)
    return {
        'config': config, 'defaults': settings.DEFAULTS,
        'revision': settings.revision(config), 'scope': 'application',
        'requires_refresh': False, 'token_usage': workspace_summary(),
        'models': settings.model_catalog(),
    }


def save(config, revision, review=None):
    """Save shared settings with stale-tab protection without starting project work."""
    with _save_lock:
        settings.save_config(settings.CONFIG_PATH, config, revision)
        return snapshot(review)
