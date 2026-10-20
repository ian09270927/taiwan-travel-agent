"""Refresh source copy, offline snapshot and project entry; never modify source dates."""
from pathlib import Path
import json
site=Path(__file__).resolve().parent
root=site.parent
research_path=root/'research/travel-data.json'
if not research_path.exists():
    raise SystemExit('請在正式專案的site目錄執行；找不到研究原檔。')
research=json.loads(research_path.read_text(encoding='utf-8-sig'))
plans=json.loads((site/'data/mock-plans.json').read_text(encoding='utf-8-sig'))
if not isinstance(research.get('items'),list) or not isinstance(plans.get('plans'),list):
    raise SystemExit('JSON結構不符，停止更新。')
(site/'data/research.json').write_bytes(research_path.read_bytes())
snapshot=json.dumps({'research':research,'plans':plans},ensure_ascii=False).replace('<','\\u003c')
(site/'data/snapshot.js').write_text('/* Generated from JSON; do not edit separately. */\nwindow.TRAVEL_SNAPSHOT='+snapshot+';\n',encoding='utf-8')
html=(site/'index.html').read_text(encoding='utf-8')
(root/'index.html').write_text(html.replace('<head>','<head><base href="./site/">',1),encoding='utf-8')
print('已同步研究副本、離線資料與根目錄入口；來源日期及價格未變更。')
