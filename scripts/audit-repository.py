"""Local best-effort pre-commit scan. Reports locations, never matched values."""
from pathlib import Path
import subprocess,json,re,hashlib,struct,zlib,sys,shutil

ROOT=Path(__file__).resolve().parent.parent
GIT=shutil.which('git') or 'C:/Program Files/Git/cmd/git.exe'
def git(*args):
    p=subprocess.run([GIT,'-C',str(ROOT),*args],capture_output=True)
    if p.returncode:raise RuntimeError('Git command failed: '+args[0])
    return p.stdout
def paths(raw):return [x.decode('utf-8') for x in raw.split(b'\0') if x]
candidates=sorted(set(paths(git('ls-files','-z'))+paths(git('ls-files','--others','--exclude-standard','-z'))))
allfiles=sorted(p for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT).parts and 'security-local' not in p.relative_to(ROOT).parts)
patterns={
 'private-key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
 'provider-token':re.compile(r'\b(?:sk-(?:proj-)?[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{30,})\b'),
 'jwt':re.compile(r'\beyJ[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}\b'),
 'credential-url':re.compile(r'https?://[^\s/:]+:[^\s/@]+@'),
 'literal-secret-assignment':re.compile(r'''(?i)\b(?:password|passwd|api[_-]?key|access[_-]?token|client[_-]?secret)\b["']?\s*[:=]\s*["']([A-Za-z0-9_+/=.@!#$%-]{10,})["']'''),
 'email-review':re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'),
 'taiwan-id-review':re.compile(r'\b[A-Z][12][0-9]{8}\b'),
 'taiwan-mobile-review':re.compile(r'(?<!\d)09\d{8}(?!\d)'),
}
def png_text(raw):
    pieces=[];i=8
    while i+12<=len(raw):
        n=struct.unpack('>I',raw[i:i+4])[0];kind=raw[i+4:i+8];payload=raw[i+8:i+8+n];i+=n+12
        if kind in [b'tEXt',b'iTXt']:pieces.append(payload.decode('utf-8',errors='replace'))
        elif kind==b'zTXt':
            try:pieces.append(zlib.decompress(payload.split(b'\0',1)[1][1:]).decode('utf-8',errors='replace'))
            except Exception:pass
    return '\n'.join(pieces)
findings=[];binary=[];inventory=[];text_count=0
for file in allfiles:
    rel=file.relative_to(ROOT).as_posix();raw=file.read_bytes();candidate=rel in candidates
    inventory.append({'path':rel,'bytes':len(raw),'candidate':candidate,'sha256':hashlib.sha256(raw).hexdigest()})
    text=None
    if raw.startswith(b'\x89PNG\r\n\x1a\n'):
        text=png_text(raw)
        if candidate:binary.append({'path':rel,'check':'PNG text metadata scanned; pixels not OCR scanned'})
    elif file.suffix.lower() in {'.jpg','.jpeg','.pptx','.mp4','.wav','.mp3'}:
        if candidate:binary.append({'path':rel,'check':'binary payload not content scanned'})
    else:
        try:text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            if raw.startswith((b'\xff\xfe',b'\xfe\xff')):
                try:text=raw.decode('utf-16')
                except UnicodeDecodeError:pass
        if text is not None:text_count+=1
    if text:
        for rule,pattern in patterns.items():
            for m in pattern.finditer(text):
                findings.append({'path':rel,'line':text.count('\n',0,m.start())+1,'rule':rule,'candidate':candidate})
tracked_ignored=paths(git('ls-files','-ci','--exclude-standard','-z'))
staged_findings=[];staged_text=0
for rel in paths(git('diff','--cached','--name-only','--diff-filter=ACMR','-z')):
    raw=git('show',':'+rel)
    try:text=raw.decode('utf-8-sig')
    except UnicodeDecodeError:continue
    staged_text+=1
    for rule,pattern in patterns.items():
        for m in pattern.finditer(text):
            staged_findings.append({'path':rel,'line':text.count('\n',0,m.start())+1,'rule':rule})
report={'candidate_count':len(candidates),'candidate_bytes':sum(x['bytes'] for x in inventory if x['candidate']),'candidate_files':candidates,'excluded_files':[x['path'] for x in inventory if not x['candidate']],'text_files_scanned':text_count,'candidate_findings':[x for x in findings if x['candidate']],'excluded_findings':[x for x in findings if not x['candidate']],'tracked_ignored':tracked_ignored,'binary_review':binary,'over_50_mib':[x['path'] for x in inventory if x['candidate'] and x['bytes']>50*1024*1024],'limitations':'Pattern scan is not proof of absence. PNG text metadata scanned, no OCR/audio transcription. Excluded archives are not recursively unpacked.'}
report['staged_text_files_scanned']=staged_text
report['staged_findings']=staged_findings
report['passed']=not report['candidate_findings'] and not staged_findings and not tracked_ignored and not report['over_50_mib']
dest=ROOT/'security-local';dest.mkdir(exist_ok=True)
(dest/'scan.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'file-inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:report[k] for k in ['passed','candidate_count','candidate_bytes','text_files_scanned','candidate_findings','staged_text_files_scanned','staged_findings','tracked_ignored','over_50_mib']},ensure_ascii=False,indent=2))
if not report['passed']:sys.exit(1)
