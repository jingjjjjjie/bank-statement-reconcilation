"""Shared configuration and managed-project retry regression checks."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dashboard.services import application_settings
from reconciliation.core import settings
from reconciliation.extraction.workflow import active_config


class ApplicationSettingsTests(unittest.TestCase):
    def test_accounting_failure_is_unknown_not_zero(self):
        """A failed ledger read must not hide Settings or fabricate complete totals."""
        with patch('dashboard.services.application_settings.workspace_summary', side_effect=sqlite3.OperationalError('disk I/O error')) as reader:
            result = application_settings.usage(reader)
        self.assertIsNone(result['token_usage'])
        self.assertIn('disk I/O error', result['token_usage_error'])

    def test_shared_save_and_legacy_managed_retry(self):
        """Home saves are revision-checked and override former managed-project settings."""
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            shared = base / 'resources/review_config.json'
            shared.parent.mkdir()
            config = {**settings.DEFAULTS, 'model': ''}
            shared.write_text(json.dumps(config))
            manifest = base / 'duplicated/projects/may/duplicate-manifest.json'
            legacy = manifest.with_name('review_config.json')
            legacy.parent.mkdir(parents=True)
            legacy.write_text(json.dumps(config))
            with patch('reconciliation.core.settings.CONFIG_PATH', shared), patch(
                'reconciliation.core.settings.model_catalog', return_value=[]
            ), patch('dashboard.services.application_settings.workspace_summary', return_value={}):
                original = application_settings.snapshot()
                changed = application_settings.save({**config, 'allow_oversized_requests': True}, original['revision'])
                self.assertEqual(changed['scope'], 'application')
                self.assertEqual(settings.config_for_manifest(manifest), shared)
                index = {'manifest': str(manifest), 'config_path': str(legacy), 'config': config}
                self.assertTrue(active_config(index)['allow_oversized_requests'])
                with self.assertRaisesRegex(ValueError, 'changed elsewhere'):
                    application_settings.save(config, original['revision'])
                self.assertEqual(json.loads(legacy.read_text()), config)
                standalone = base / 'standalone/manifest.json'
                self.assertEqual(settings.config_for_manifest(standalone), standalone.with_name('review_config.json'))
