/* Recent official activities. Render source strings as text, never HTML. */
(()=>{'use strict';
const today=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Taipei',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
function validDate(s){return typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&!isNaN(Date.parse(s))&&new Date(s+'T00:00:00Z').toISOString().slice(0,10)===s;}
function visible(feed,date=today()){
 if(!feed||feed.schema_version!=='events-1.0'||!validDate(feed.data_as_of)||feed.data_as_of>date||!Array.isArray(feed.items))throw Error('活動資料格式異常');
 const ids=new Set();return feed.items.filter(x=>{const ok=x&&x.is_mock===false&&typeof x.id==='string'&&!ids.has(x.id)&&typeof x.name==='string'&&typeof x.region==='string'&&validDate(x.start)&&validDate(x.end)&&x.start<=x.end&&x.end>=date&&x.queried_on===feed.data_as_of&&x.source_url==='https://data.gov.tw/dataset/7778';if(ok)ids.add(x.id);return ok;});
}
const api={visible,validDate};if(typeof module!=='undefined'&&module.exports)module.exports=api;if(typeof document==='undefined')return;
const $=id=>document.getElementById(id);let items=[],count=12,query='',city='';
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
function render(){
 const date=today(),list=items.filter(x=>x.end>=date&&(!query||(x.name+' '+x.region).includes(query))&&(!city||x.region.startsWith(city)));
 $('events-count').textContent=list.length?`找到 ${list.length} 項活動｜顯示 ${Math.min(count,list.length)} 項`:'沒有符合的活動，試試其他關鍵字或地區。';
 $('events-list').replaceChildren();for(const item of list.slice(0,count)){
  const card=el('article',undefined,'event-card');card.dataset.eventId=item.id;
  const meta=el('div',undefined,'event-meta');meta.append(el('span',item.region),el('span',item.start<=date?'進行中':'即將開始','event-status'));
  const source=el('a','查看官方資料 ↗');source.href=item.source_url;source.target='_blank';source.rel='noopener noreferrer';
  card.append(meta,el('h3',item.name),el('p',`${item.start} — ${item.end}`,'event-dates'),el('p','公告期間，非每日節目或入場保證。','small'),source,el('p',`資料查詢 ${item.queried_on}｜${item.id}`,'event-source'));
  $('events-list').append(card);
 }
 $('events-more').hidden=count>=list.length;
}
async function load(){
 try{
  let feed,offline=false;
  if(location.protocol==='file:'){feed=window.LATEST_EVENTS;offline=true;}else{try{const r=await fetch('data/latest-events.json',{cache:'no-store'});if(!r.ok)throw Error();feed=await r.json();}catch{feed=window.LATEST_EVENTS;offline=true;}}
  items=visible(feed);const age=Math.floor((Date.parse(today())-Date.parse(feed.data_as_of))/86400000);
  $('events-updated').textContent=`資料更新 ${feed.data_as_of}｜每週一 09:00 台北時間更新${offline?'｜備份快照':''}${age>7?'｜資料超過7天，請先向主辦單位確認':''}`;
  $('events-notice').textContent=feed.notice;
  $('events-city').replaceChildren(el('option','全部地區'));$('events-city').firstChild.value='';
  [...new Set(items.map(x=>x.region.slice(0,3)))].sort().forEach(name=>{const option=el('option',name);option.value=name;$('events-city').append(option);});
  render();
 }catch{$('events-updated').textContent='活動資料暫時無法讀取';$('events-count').textContent='請稍後重新整理；目前不顯示無法確認的活動。';$('events-more').hidden=true;}
}
$('events-search').addEventListener('input',e=>{query=e.target.value.trim();count=12;render();});
$('events-city').addEventListener('change',e=>{city=e.target.value;count=12;render();});
$('events-more').addEventListener('click',()=>{count+=12;render();});
window.addEventListener('pageshow',()=>{if(items.length)render();});
setInterval(()=>{if(items.length)render();},60000);
load();
})();
