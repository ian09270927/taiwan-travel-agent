"""合成資料僅測發布規則；不連網、不推送、不產生網站正式檔。"""
import datetime as dt
import json
import unittest
import uuid

import publish_latest as p


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.out=p.ROOT/'content-runs'/('publish-unit-'+uuid.uuid4().hex)
        self.out.mkdir(parents=True)
        self.today=dt.date(2026,10,21)
        self.log={'mode':'live','is_mock':False,'status':'passed_local_checks','errors':[],
            'conflict_count':0,'sources_succeeded':2,'sources_configured':2,'executed_at':'2026-10-21T09:00:00+08:00',
            'sources':[{'id':'TOURISM-EVENT','status':'fetched_and_parsed','http_status':200,'sha256':'a'*64,'url':'https://media.taiwan.net.tw/events.zip','dataset_url':'https://data.gov.tw/dataset/7778'}]}
        self.item={'id':'SYNTHETIC-TEST','kind':'event','name':'合成資料僅供單元測試','region':'測試區',
            'event_start':'2026-10-22','event_end':'2026-10-24','event_status':'EventScheduled',
            'is_mock':False,'queried_on':'2026-10-21','source_ids':['TOURISM-EVENT'],
            'source_url':'https://media.taiwan.net.tw/events.zip','dataset_url':'https://data.gov.tw/dataset/7778'}
    def feed(self,items=None):
        (self.out/'run.json').write_text(json.dumps(self.log),encoding='utf-8')
        (self.out/'records.json').write_text(json.dumps({'is_mock':False,'items':items or [self.item]}),encoding='utf-8')
        return p.build_feed(self.out,self.today)
    def test_valid_and_no_price(self):
        self.item['price']=999
        feed=self.feed()
        self.assertEqual(len(feed['items']),1)
        self.assertNotIn('price',feed['items'][0])
        self.assertEqual(set(p.payload_for(feed)),set(p.FILES))
    def test_reject_mock_run(self):
        self.log['is_mock']=True
        with self.assertRaises(ValueError):self.feed()
    def test_reject_failed_source(self):
        self.log['sources_succeeded']=1
        with self.assertRaises(ValueError):self.feed()
    def test_reject_old_query(self):
        self.log['executed_at']='2026-10-20T09:00:00+08:00'
        with self.assertRaises(ValueError):self.feed()
    def test_cancelled_never_publish(self):
        self.item['event_status']='EventCancelled'
        with self.assertRaises(ValueError):self.feed()
    def test_expired_missing_and_far_future(self):
        for start,end in [('2025-01-01','2025-01-02'),(None,None),('2027-01-01','2027-01-02')]:
            self.item.update(event_start=start,event_end=end)
            with self.assertRaises(ValueError):self.feed()
    def test_source_chain_mismatch(self):
        self.item['source_url']='https://example.invalid/fake'
        with self.assertRaises(ValueError):self.feed()
    def test_snapshot_script_escaped(self):
        self.item['name']='合成測試</script>'
        payload=p.payload_for(self.feed())
        self.assertNotIn('</script>',payload[p.FILES[1]])
        self.assertIn('\\u003c',payload[p.FILES[1]])


if __name__=='__main__':unittest.main()
