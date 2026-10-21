import datetime as dt
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import uuid
import zipfile

import collect_weekly as c


class WeeklyTests(unittest.TestCase):
    def setUp(self):
        self.source = {'id':'TEST','kind':'attraction','url':'https://media.taiwan.net.tw/test','dataset_url':'https://data.gov.tw/dataset/7777'}
        self.row = {'id':'DEMO','name':'模擬景點','region':'模擬區','kind':'attraction'}
    def normalized(self, **values):
        return c.normalize(dict(self.row, **values), self.source, '2026-10-21', True)
    def output(self):
        return Path('.build/actions-tests') / uuid.uuid4().hex
    def test_fixture_pipeline(self):
        out = self.output()
        result = c.collect('fixture',out,dt.datetime(2026,10,21,tzinfo=c.TAIPEI))
        self.assertEqual((result['raw_count'],result['unique_count'],result['duplicate_count'],result['invalid_count']), (6,3,2,1))
        self.assertEqual(result['review_status'],'pending_review')
        self.assertIn('教學模擬',(out/'weekly-report.md').read_text(encoding='utf-8'))
        self.assertTrue(all(r['is_mock'] and r['queried_on'] is None for r in json.loads((out/'records.json').read_text(encoding='utf-8'))['items']))
    def test_no_network_fixture(self):
        with patch.object(c,'get',side_effect=AssertionError('不應連網')):
            c.collect('fixture', self.output())
    def test_failed_live_no_report(self):
        out=self.output()
        with patch.object(c,'get',side_effect=c.SourceError('模擬來源拒絕')):
            result=c.collect('live',out)
        self.assertEqual(result['status'],'failed')
        self.assertEqual(result['sources_attempted'],2)
        self.assertFalse((out/'weekly-report.md').exists())
        self.assertTrue((out/'run.json').exists())
        self.assertFalse(result['is_mock'])
    def test_refuses_reuse_output(self):
        out=self.output();c.collect('fixture',out)
        with self.assertRaises(FileExistsError):c.collect('fixture',out)
    def test_html_not_zip(self):
        with self.assertRaises(c.SourceError):c.decode_zip(b'<html>Request Rejected</html>','a.json','Events')
    def test_zip_explicit_json_member(self):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:
            z.writestr('manifest.csv','not-json')
            z.writestr('EventList.json',json.dumps({'Events':[{'EventID':'TEST'}]}))
        self.assertEqual(c.decode_zip(stream.getvalue(),'EventList.json','Events')[0][0]['EventID'],'TEST')
    def test_schema_change_rejected(self):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:z.writestr('EventList.json','{"Other": []}')
        with self.assertRaises(c.SourceError):c.decode_zip(stream.getvalue(),'EventList.json','Events')
    def test_same_id_duplicate(self):
        self.assertEqual(len(c.deduplicate([self.normalized(),self.normalized()])[1]),1)
    def test_same_entity_different_id(self):
        self.assertEqual(len(c.deduplicate([self.normalized(),self.normalized(id='OTHER')])[0]),1)
    def test_id_conflict_blocked(self):
        rows,_,conflicts=c.deduplicate([self.normalized(),self.normalized(name='模擬別的景點')])
        self.assertEqual(len(conflicts),1)
        self.assertFalse(c.eligible(rows[0],dt.date(2026,10,21)))
    def test_missing_name_rejected(self):
        with self.assertRaises(ValueError):self.normalized(name='')
    def test_unknown_price_stays_null(self):
        self.assertIsNone(self.normalized(price=999)['price'])
    def test_expired_and_missing_event_excluded(self):
        for fields in [dict(event_start='2025-01-01',event_end='2025-01-02'),{}]:
            self.assertFalse(c.eligible(self.normalized(kind='event',**fields),dt.date(2026,10,21)))
    def test_reverse_date_rejected(self):
        with self.assertRaises(ValueError):self.normalized(kind='event',event_start='2026-10-30',event_end='2026-10-20')
    def test_whitelist_and_redirect_blocked(self):
        # 組合明示假值測試userinfo，避免文件掃描把測試字串當作實際帳密。
        userinfo_url = 'https://' + ':'.join(['demo','placeholder']) + '@' + 'data.gov.tw/a'
        for url in ['http://media.taiwan.net.tw/a','https://evil.invalid/a',userinfo_url]:
            with self.assertRaises(c.SourceError):c.safe_url(url)
        with self.assertRaises(c.SourceError):c.NoRedirect().redirect_request(None,None,302,'',{},'https://evil.invalid')
    def test_robots_disallow(self):
        with patch.object(c,'get',return_value=(b'User-agent: *\nDisallow: /',{})):
            with self.assertRaises(c.SourceError):c.robots_check('https://media.taiwan.net.tw/test')
    def test_no_publish_or_ai(self):
        result=c.collect('fixture',self.output())
        self.assertEqual((result['ai_call'],result['website_update'],result['publication']),('not_used','not_attempted','not_attempted'))
        self.assertEqual(result['schedule_trigger'],'not_observed')


if __name__ == '__main__':unittest.main()
