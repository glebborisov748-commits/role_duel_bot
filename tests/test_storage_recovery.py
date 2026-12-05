import json
import logging
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_core import load_functions


class StorageRecoveryTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.primary = Path(work.name) / 'data.json'
        self.backup = self.primary.with_suffix('.json.bak')
        self.ns = dict(os=os, json=json, logging=logging, DATA_FILE=str(self.primary),
                       DATA_BACKUP_FILE=str(self.backup), _data_mtime=None, _primary_valid=False)
        load_functions({'load_data', '_file_mtime', '_read_json', 'save_data'}, self.ns)

    def test_save_after_recovery_preserves_readable_backup(self):
        self.primary.write_text('[]')
        self.backup.write_text('{"saved": 1}')
        data = self.ns['load_data']()
        data['saved'] += 1
        self.ns['save_data'](data)
        self.assertEqual(json.loads(self.primary.read_text()), {'saved': 2})
        self.assertEqual(json.loads(self.backup.read_text()), {'saved': 1})

    def test_interrupted_replace_leaves_primary_readable(self):
        save = self.ns['save_data']
        save({'n': 1})
        original = os.replace

        def fail_primary(source, target):
            if target == str(self.primary):
                raise OSError('simulated write failure')
            original(source, target)

        with patch.object(os, 'replace', fail_primary), self.assertRaises(OSError):
            save({'n': 2})
        self.assertEqual(self.ns['load_data'](), {'n': 1})
        self.assertEqual(set(self.primary.parent.iterdir()), {self.primary, self.backup})

    def test_unreadable_pair_prevents_empty_start(self):
        self.primary.write_bytes(b'\xff')
        self.backup.write_text('null')
        with self.assertRaises(ValueError):
            self.ns['load_data']()

    def test_external_replacement_is_preserved(self):
        self.ns['save_data']({'value': 1})
        replacement = self.primary.with_suffix('.next')
        replacement.write_text('{"value": 2}')
        replacement.replace(self.primary)
        with self.assertRaises(RuntimeError):
            self.ns['save_data']({'value': 3})
        self.assertEqual(self.ns['load_data'](), {'value': 2})
