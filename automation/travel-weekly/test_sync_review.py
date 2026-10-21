import datetime as dt
import json
from pathlib import Path
import unittest
import uuid

import collect_weekly as c
import sync_review as s


class SyncTests(unittest.TestCase):
    def test_reject_external_path(self):
        with self.assertRaises(ValueError):s.prepare(s.ROOT.parent)

    def fixture(self):
        out=s.ROOT/'content-runs'/('sync-test-'+uuid.uuid4().hex)
        c.collect('fixture',out,dt.datetime(2026,10,21,tzinfo=c.TAIPEI))
        return out

    def test_reject_mock(self):
        with self.assertRaises(ValueError):s.prepare(self.fixture())

    def test_reject_failed_input(self):
        out=self.fixture()
        data=json.loads((out/'run.json').read_text(encoding='utf-8'))
        data.update(mode='live',is_mock=False,status='failed')
        (out/'run.json').write_text(json.dumps(data),encoding='utf-8')
        with self.assertRaises(ValueError):s.prepare(out)

    def test_pending_files_whitelist(self):
        out=self.fixture()
        data=json.loads((out/'run.json').read_text(encoding='utf-8'))
        data.update(mode='live',is_mock=False,errors=[])
        (out/'run.json').write_text(json.dumps(data),encoding='utf-8')
        _, payload=s.prepare(out)
        self.assertEqual(set(payload),{'review-queue/2026-10-21/weekly-report.md','review-queue/2026-10-21/run-summary.json'})
        self.assertNotIn('records.json',' '.join(payload))
        self.assertTrue(all('pending_review' in value for value in payload.values()))


if __name__=='__main__':unittest.main()
