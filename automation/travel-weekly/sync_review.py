"""僅同步本期已成功產生的待審核週報；不更動目前分支、工作樹或Git index。"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
REMOTE = 'https://github.com/ian09270927/taiwan-travel-agent.git'
BRANCH = 'codex-review'


def git(*args, env=None, allowed=(0,)):
    command = subprocess.run(['git',*args], cwd=ROOT, env=env, capture_output=True, text=True, encoding='utf-8')
    if command.returncode not in allowed:
        raise RuntimeError('Git步驟失敗：'+args[0]+'（詳細原因請人工檢查登入、網路或分支競爭；未強制覆寫）')
    return command


def prepare(run):
    run = Path(run).resolve()
    if not run.is_relative_to((ROOT/'content-runs').resolve()):
        raise ValueError('只能讀取本專案content-runs下的隔離成果')
    record = json.loads((run/'run.json').read_text(encoding='utf-8'))
    if record.get('mode') != 'live' or record.get('is_mock') is not False or record.get('status') != 'passed_local_checks' or record.get('errors') or record.get('review_status') != 'pending_review':
        raise ValueError('只允許成功的live待審核結果；失敗或模擬不推送')
    if record.get('website_update') != 'not_attempted' or record.get('publication') != 'not_attempted':
        raise ValueError('不接受混入正式發布的輸入')
    report = (run/'weekly-report.md').read_text(encoding='utf-8')
    if 'pending_review' not in report:
        raise ValueError('週報缺少待審核標示')
    date = dt.datetime.fromisoformat(record['executed_at']).astimezone(dt.timezone(dt.timedelta(hours=8))).date().isoformat()
    fields = ['schema_version','timezone','executed_at','mode','scheduler','trigger','schedule_trigger','github_cron_enabled','review_status','status','sources_configured','sources_attempted','sources_succeeded','raw_count','unique_count','duplicate_count','invalid_count','conflict_count','excluded_count','candidate_count','report_item_count','ai_call','weekly_report','website_update','publication','sources','errors','warnings']
    summary = {key:record[key] for key in fields if key in record}
    summary.update(github_sync_branch=BRANCH, github_sync_status='此為推送前內容，實際結果見Codex本機github-sync.json')
    payload = {f'review-queue/{date}/weekly-report.md':report,
        f'review-queue/{date}/run-summary.json':json.dumps(summary,ensure_ascii=False,indent=2)}
    # 不輸出命中值；此規則檢查不代替人工審閱。
    patterns = [r'-----BEGIN .*PRIVATE KEY-----',r'\bgh[pousr]_[A-Za-z0-9]{20,}',r'\bsk-[A-Za-z0-9_-]{20,}',
        r'https?://[^\s/:]+:[^\s/@]+@',r'(?i)\b(?:password|api[_-]?key|access[_-]?token)\b[\"\x27]?\s*[:=]\s*[\"\x27][^\"\x27]{8,}',
        r'\b[A-Z][12][0-9]{8}\b',r'(?<!\d)09\d{8}(?!\d)',r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b']
    for path, value in payload.items():
        if any(re.search(pattern,value) for pattern in patterns):
            raise ValueError('待同步檔案可能含敏感資訊，停止並人工檢查：'+path)
    return run, payload


def sync(run):
    run, payload = prepare(run)
    remote = git('remote','get-url','origin').stdout.strip()
    if remote.rstrip('/').removesuffix('.git') != REMOTE.removesuffix('.git'):
        raise ValueError('origin與已授權儲存庫不一致，停止推送')
    branch_exists = bool(git('ls-remote','--heads','origin','refs/heads/'+BRANCH).stdout.strip())
    git('fetch','origin',BRANCH if branch_exists else 'main')
    parent = git('rev-parse','FETCH_HEAD').stdout.strip()
    sandbox = ROOT/'.build/review-sync'/uuid.uuid4().hex
    staging = sandbox/'staging'
    staging.mkdir(parents=True)
    for name, value in payload.items():
        target = staging/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(value,encoding='utf-8')
    env = dict(os.environ, GIT_DIR=git('rev-parse','--absolute-git-dir').stdout.strip(),
        GIT_WORK_TREE=str(staging), GIT_INDEX_FILE=str(sandbox/'index'))
    git('read-tree',parent,env=env)
    git('add','--',*payload.keys(),env=env)
    changed = git('diff','--cached','--name-only',parent,env=env).stdout.splitlines()
    if not set(changed).issubset(payload):
        raise ValueError('提交範圍超出本期兩個檔案，停止')
    if not changed:
        result = {'status':'no_changes','branch':BRANCH,'publication':'not_attempted'}
    else:
        tree = git('write-tree',env=env).stdout.strip()
        commit = git('commit-tree',tree,'-p',parent,'-m','Save Codex weekly travel draft for review',env=env).stdout.strip()
        git('push','origin',commit+':refs/heads/'+BRANCH)  # 非強推；競爭更新時拒絕
        result = {'status':'pushed','branch':BRANCH,'commit':commit,'files':changed,
            'url':'https://github.com/ian09270927/taiwan-travel-agent/tree/'+BRANCH+'/'+str(Path(next(iter(payload))).parent).replace('\\','/'),
            'review_status':'pending_review','publication':'not_attempted'}
    (run/'github-sync.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    args=parser.parse_args()
    try:
        result=sync(args.run_dir)
    except (OSError,ValueError,RuntimeError,KeyError) as exc:
        result={'status':'failed','message':str(exc),'publication':'not_attempted'}
        # 僅在已存在且驗證在本專案內的工作目錄留紀錄
        run=args.run_dir.resolve()
        if run.is_relative_to((ROOT/'content-runs').resolve()) and run.is_dir():
            (run/'github-sync.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False))
        return 1
    print(json.dumps(result,ensure_ascii=False))
    return 0


if __name__=='__main__':sys.exit(main())
