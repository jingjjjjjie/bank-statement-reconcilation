"""Application settings available independently of project selection."""

import threading
import sqlite3

from reconciliation.core import settings
from reconciliation.model.workspace_usage import workspace_summary

_save_lock = threading.Lock()


def usage(reader=workspace_summary):
    """Keep unavailable accounting explicit without blocking application controls."""
    try:
        return {'token_usage': reader(), 'token_usage_error': ''}
    except (sqlite3.Error, OSError) as error:
        return {'token_usage': None, 'token_usage_error': str(error)}


def snapshot(review=None):
    """Read shared settings, retaining refresh guidance for the active shared project."""
    if review is not None and review.config_path.resolve() == settings.CONFIG_PATH.resolve():
        return {**review.settings(include_usage=False), 'scope': 'application'}
    config = settings.load_config(settings.CONFIG_PATH, check_models=False)
    return {
        'config': config, 'defaults': settings.DEFAULTS,
        'revision': settings.revision(config), 'scope': 'application',
        'requires_refresh': False,
        'models': settings.model_catalog(),
    }


def save(config, revision, review=None):
    """Save shared settings with stale-tab protection without starting project work."""
    with _save_lock:
        settings.save_config(settings.CONFIG_PATH, config, revision)
        return snapshot(review)
