"""唯讀公開資料 → 可追溯待審核週報。僅標準函式庫，無 AI、Git 寫入或發布。"""
import argparse
import datetime as dt
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import zipfile

HERE = Path(__file__).resolve().parent
TAIPEI = dt.timezone(dt.timedelta(hours=8))
AGENT = 'TaiwanTravelReviewDemo/1.0'
MAX_DOWNLOAD = 12 * 1024 * 1024
MAX_JSON = 40 * 1024 * 1024
ALLOWED = {'media.taiwan.net.tw', 'data.gov.tw'}


class SourceError(Exception):
    pass


def safe_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != 'https' or p.hostname not in ALLOWED or p.username or p.password or p.port not in (None, 443):
        raise SourceError('URL 不在固定 HTTPS 來源白名單')
    return url


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise SourceError('來源重新導向，須人工確認新網址；未追蹤或繞過')


def get(url, limit):
    safe_url(url)
    request = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': '*/*'})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=25) as response:
        body = response.read(limit + 1)
        if len(body) > limit:
            raise SourceError('來源超過下載大小限制')
        return body, {'http_status':response.status, 'content_type':response.headers.get('Content-Type', '')}


def robots_check(url):
    origin = 'https://' + urllib.parse.urlsplit(url).netloc
    try:
        raw, _ = get(origin + '/robots.txt', 256 * 1024)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 410):
            return 'robots 不存在（404/410）；僅使用已開放授權的指定下載端點'
        raise SourceError('robots HTTP 錯誤，停止擷取：' + str(exc.code)) from exc
    text = raw.decode('utf-8-sig')
    if '<html' in text.lower() or 'request rejected' in text.lower():
        raise SourceError('robots 回傳拒絕頁／非規則內容，停止擷取')
    robot = urllib.robotparser.RobotFileParser()
    robot.parse(text.splitlines())
    if not robot.can_fetch(AGENT, url):
        raise SourceError('robots 禁止此下載路徑')
    return 'robots 允許此公開下載路徑'


def decode_zip(raw, member, root_key):
    if not raw.startswith(b'PK\x03\x04'):
        raise SourceError('預期 ZIP，實際為拒絕頁或其他格式；未繞過、未改用模擬')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        info = archive.getinfo(member)  # 不假定第一個檔案是JSON，也不解壓到磁碟
        if info.file_size > MAX_JSON or info.flag_bits & 1:
            raise SourceError('JSON 過大或加密，不讀取')
        with archive.open(info) as stream:
            body = stream.read(MAX_JSON + 1)
        if len(body) > MAX_JSON:
            raise SourceError('JSON 解壓大小超限')
    obj = json.loads(body.decode('utf-8-sig'))
    if not isinstance(obj, dict) or not isinstance(obj.get(root_key), list) or not obj[root_key]:
        raise SourceError('官方 JSON 結構異動或空集合，停止此來源')
    return obj[root_key], obj.get('UpdateTime')


def text(value):
    # 防止來源字串成為Markdown HTML／連結或Actions命令；只保存必要文字摘要
    value = html.unescape(re.sub(r'<[^>]+>', ' ', str(value or '')))
    value = ' '.join(value.split())
    return value[:220]


def date_only(value):
    if not value:
        return None
    parsed = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if parsed.tzinfo:
        parsed = parsed.astimezone(TAIPEI)
    return parsed.date().isoformat()


def normalize(row, source, queried_on, mock=False):
    if not isinstance(row, dict):
        raise ValueError('資料非物件')
    kind = source['kind'] if not mock else row.get('kind')
    if kind not in ('event', 'attraction'):
        raise ValueError('未知資料類型')
    prefix = 'Event' if kind == 'event' else 'Attraction'
    rid = text(row.get('id') if mock else row.get(prefix + 'ID'))
    name = text(row.get('name') if mock else row.get(prefix + 'Name'))
    address = row.get('PostalAddress') or {}
    if not isinstance(address, dict):
        raise ValueError('地址結構異動')
    region = text(row.get('region') if mock else str(address.get('City') or '') + str(address.get('Town') or ''))
    if not rid or not name or not region:
        raise ValueError('缺少識別碼、名稱或地區')
    start = date_only(row.get('event_start') if mock else row.get('StartDateTime')) if kind == 'event' else None
    end = date_only(row.get('event_end') if mock else row.get('EndDateTime')) if kind == 'event' else None
    if start and end and start > end:
        raise ValueError('活動起訖日期反向')
    return {'id':rid, 'name':name, 'region':region, 'kind':kind,
        'description':text(row.get('Description')),
        'event_start':start, 'event_end':end, 'event_status':row.get('EventStatus'), 'source_updated_at':row.get('UpdateTime'),
        'source_ids':[source['id']], 'source_url':None if mock else source['url'],
        'dataset_url':None if mock else source['dataset_url'], 'queried_on':None if mock else queried_on,
        'is_mock':mock, 'verification_status':'模擬資料' if mock else '待確認',
        'price':None, 'opening_hours':None, 'transport_schedule':None,
        'pending_confirmation':['人工比對來源與實際可參加條件','價格、出遊日開放與交通','客群適合度與動線']}


def key(value):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', value)).casefold()


def deduplicate(records):
    unique, duplicates, conflicts = [], [], []
    ids, entities = {}, {}
    def signature(r):
        return (r['kind'], key(r['name']), key(r['region']), r['event_start'], r['event_end'])
    for row in records:
        identity = (row['kind'], row['id'])
        sig = signature(row)
        old = ids.get(identity)
        if old and signature(old) != sig:
            old['conflict'] = True
            old['pending_confirmation'].append('同ID內容衝突，禁止推薦')
            conflicts.append({'id':row['id'], 'reason':'同ID名稱、地區或日期衝突，保留首筆並阻擋該筆推薦'})
            continue
        old = old or entities.get(sig)
        if old:
            old['source_ids'] = sorted(set(old['source_ids'] + row['source_ids']))
            duplicates.append({'dropped_id':row['id'], 'kept_id':old['id'], 'reason':'相同ID或名稱／地區／日期鍵'})
            ids[identity] = old
        else:
            unique.append(row)
            ids[identity] = row
            entities[sig] = row
    return unique, duplicates, conflicts


def eligible(row, today):
    if row.get('conflict'):
        return False
    if row['kind'] == 'event':
        return bool(row['event_start'] and row['event_end'] and row['event_end'] >= today.isoformat())
    return True


def md(value):
    return html.escape(str(value), quote=False).replace('|', '｜').replace('[', '［').replace(']', '］').replace('`', '｀')


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def collect(mode, out, now=None):
    now = now or dt.datetime.now(TAIPEI)
    today = now.date()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)  # 防止混入上次成功的週報
    config = json.loads((HERE/'sources.json').read_text(encoding='utf-8'))
    result = {'schema_version':'weekly-review-1.0', 'timezone':'Asia/Taipei',
        'scheduler':os.environ.get('TRAVEL_SCHEDULER', 'github_manual' if os.environ.get('GITHUB_EVENT_NAME') else 'local_manual'),
        'github_cron_enabled':False, 'executed_at':now.isoformat(), 'mode':mode,
        'trigger':os.environ.get('TRAVEL_TRIGGER', os.environ.get('GITHUB_EVENT_NAME', 'local_manual')),
        'run_id':os.environ.get('GITHUB_RUN_ID'), 'git_ref':os.environ.get('GITHUB_REF'), 'git_sha':os.environ.get('GITHUB_SHA'),
        'review_status':'pending_review', 'schedule_trigger':'observed' if os.environ.get('TRAVEL_TRIGGER') == 'codex_scheduled' else 'not_observed',
        'ai_call':'not_used', 'website_update':'not_attempted', 'publication':'not_attempted',
        'sources_configured':len(config['sources']) if mode == 'live' else 1, 'sources_attempted':0,
        'sources_succeeded':0, 'raw_count':0, 'invalid_count':0, 'sources':[], 'errors':[], 'warnings':[],
        'is_mock':mode == 'fixture'}
    records = []
    if mode == 'fixture':
        fixture = json.loads((HERE/'fixture.json').read_text(encoding='utf-8'))
        groups = [({'id':'FIXTURE', 'kind':'attraction'}, fixture['items'])]
        result['warnings'].append(fixture['label'] + '；未使用網路來源，無官方查詢日')
        result.update(sources_attempted=1, sources_succeeded=1)
        result['sources'].append({'id':'FIXTURE','status':'fixture_loaded','network_fetch':'not_used','sha256':hashlib.sha256((HERE/'fixture.json').read_bytes()).hexdigest()})
    else:
        groups = []
        for source in config['sources']:
            log = {'id':source['id'],'url':source['url'],'dataset_url':source['dataset_url'],'queried_on':today.isoformat(),'status':'failed'}
            result['sources_attempted'] += 1
            try:
                # 授權資訊每次重查；不把初次人工檢視當成永久授權檢查
                metadata, _ = get(source['dataset_url'], 2 * 1024 * 1024)
                page = metadata.decode('utf-8')
                if config['license_name'] not in page or source['url'] not in page:
                    raise SourceError('資料集授權或下載連結改變，需人工重新確認')
                log['license'] = config['license_name']
                log['robots'] = robots_check(source['url'])
                payload, headers = get(source['url'], MAX_DOWNLOAD)
                log.update(headers)
                rows, updated = decode_zip(payload, source['member'], source['root_key'])
                log.update(status='fetched_and_parsed', sha256=hashlib.sha256(payload).hexdigest(), bytes=len(payload), raw_count=len(rows), source_updated_at=updated)
                result['sources_succeeded'] += 1
                groups.append((source, rows))
            except (OSError, ValueError, SourceError, zipfile.BadZipFile, KeyError, RuntimeError) as exc:
                result['errors'].append({'source_id':source['id'],'stage':'fetch_or_parse','type':type(exc).__name__,'message':str(exc)[:240]})
            result['sources'].append(log)
    for source, rows in groups:
        result['raw_count'] += len(rows)
        for index, row in enumerate(rows):
            try:
                records.append(normalize(row, source, today.isoformat(), mode == 'fixture'))
            except (ValueError, TypeError, KeyError, AttributeError) as exc:
                result['invalid_count'] += 1
                result['errors'].append({'source_id':source['id'],'row_index':index,'stage':'normalize','message':str(exc)[:160]})
    unique, duplicates, conflicts = deduplicate(records)
    candidates = sorted((r for r in unique if eligible(r, today)), key=lambda r:(r['kind'], r['id']))
    selected = [r for kind in ('attraction','event') for r in [x for x in candidates if x['kind'] == kind][:6]]
    result.update(unique_count=len(unique), duplicate_count=len(duplicates), conflict_count=len(conflicts),
        excluded_count=len(unique)-len(candidates), candidate_count=len(candidates), report_item_count=len(selected),
        duplicates=duplicates, conflicts=conflicts)
    # 真實來源任一失敗或任何壞筆／衝突，保留紀錄並讓工作失敗；不產出看似成功週報
    blocked = not selected or (mode == 'live' and (result['errors'] or conflicts or result['sources_succeeded'] != result['sources_configured']))
    result['data_fetch'] = 'fixture_only' if mode == 'fixture' else ('failed_or_partial' if blocked else 'succeeded')
    result['weekly_report'] = 'blocked' if blocked else 'pending_review_generated'
    result['status'] = 'failed' if blocked else 'passed_local_checks'
    write_json(out/'records.json', {'is_mock':mode=='fixture','review_status':'pending_review','items':unique})
    write_json(out/'run.json', result)
    summary = '# 旅遊週報執行紀錄\n\n' + ('**教學模擬：非真實旅遊資料。**\n\n' if mode=='fixture' else '')
    summary += f"時區：Asia/Taipei；週期排程由Codex管理，GitHub僅手動測試。模式：{mode}。\n\n"
    summary += '\n'.join(f'- {k}：{result[k]}' for k in ['status','schedule_trigger','sources_configured','sources_attempted','sources_succeeded','raw_count','unique_count','duplicate_count','invalid_count','conflict_count','excluded_count','report_item_count','data_fetch','ai_call','weekly_report','website_update','publication'])
    summary += f"\n- errors：{len(result['errors'])}（詳見run.json，不含原始電話或圖片）\n"
    (out/'summary.md').write_text(summary, encoding='utf-8')
    if not blocked:
        monday = today - dt.timedelta(days=today.weekday())
        report = '# 台灣旅遊情報週報｜待審核草稿\n\n'
        report += '**教學模擬，非真實景點、活動、正式商品或報價。**\n\n' if mode=='fixture' else '**公開開放資料自動摘錄，尚未人工查證，不可直接發布或當可售商品。**\n\n'
        report += f'報導期間：{monday}～{monday+dt.timedelta(days=6)}（編輯週別，非完整週監測）。執行：{now.isoformat()}；review_status=pending_review。\n\n'
        report += '## 1. 本週研究摘要\n\n'+f"來源成功 {result['sources_succeeded']}/{result['sources_configured']}；原始 {result['raw_count']} 筆，去重移除 {len(duplicates)} 筆，無效 {result['invalid_count']} 筆，唯一 {len(unique)} 筆；以下僅列 {len(selected)} 筆候選，非熱門排行。\n\n"
        for r in selected:
            dates = f"；公告期間 {r['event_start']}～{r['event_end']}（非每日節目保證）" if r['kind']=='event' else ''
            report += f"- **{md(r['name'])}**（{md(r['id'])}）｜{md(r['region'])}{dates}。"
            report += ('資料：教學模擬；無官方查詢日。' if mode=='fixture' else f"來源 [{md(r['source_ids'][0])}]({r['dataset_url']})；[原始下載]({r['source_url']})；查詢 {r['queried_on']}。") + '狀態：待人工審核。\n'
        for title, advice in [('親子旅遊推薦','先問孩子年齡與興趣，再確認設施適用條件。'),('情侶旅遊推薦','先問兩人共同主題與日期，再比較候選。'),('熟齡旅遊推薦','先問步行、階梯、休息及接送需求；不可推定無障礙。')]:
            report += f'\n## {title}\n\n建議／企劃判斷：{advice}本流程沒有足夠證據自動認定任何候選適合此客群，推薦名單待編輯確認。\n'
        report += '\n## 三個行銷切入點（建議）\n\n1. 興趣提問卡。\n2. 共同旅遊主題選單。\n3. 步行與休息需求訪談。\n\n以上為建議，沒有市場統計或成效保證。\n\n## FAQ\n\n價格、開放時間及交通班次均待確認，null不表示免費、休館或無交通。活動整體期間不表示每日有節目。取得本稿不代表已報價、訂位或收件。\n\n## 資料來源與待確認事項\n\n來源、查詢日、授權、內容雜湊與錯誤見run.json；原始ID見records.json。不下載圖片或影音；輸出不保留原始電話欄位，也不收集客戶個資。真實資料依政府資料開放授權條款-第1版使用，來源機關：交通部觀光署；不暗示官方背書。所有候選須人工核對原文、時效、客群與營運條件；任何錯誤阻擋發布。\n'
        (out/'weekly-report.md').write_text(report, encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['fixture','live'], required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = collect(args.mode, args.out)
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({'status':'failed','stage':'initialization','type':type(exc).__name__,'message':'設定或輸出路徑錯誤；未產出成功週報'},ensure_ascii=False))
        return 1
    print(json.dumps({k:result[k] for k in ['status','mode','raw_count','unique_count','duplicate_count','invalid_count','sources_succeeded','weekly_report']},ensure_ascii=False))
    return int(result['status']=='failed')


if __name__ == '__main__':
    sys.exit(main())
