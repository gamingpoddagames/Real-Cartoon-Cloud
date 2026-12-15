"""Render each newly submitted screenplay independently, without per-story code."""
import hashlib,json,os,pathlib,re,subprocess,sys,tempfile,traceback
import story_machine as M
from story_input import parse_text,load_script
ROOT=pathlib.Path(__file__).resolve().parent
REPO=ROOT.parent
OUT=ROOT/'studio_output'
def choose():
 raw=os.environ.get('SCREENPLAY','').strip()
 if raw:
  p=OUT/'submitted_screenplay.txt';p.write_text(raw,encoding='utf8');return [p]
 before=os.environ.get('BEFORE','')
 if re.fullmatch(r'[0-9a-f]{40}',before) and before!='0'*40:
  result=subprocess.run(['git','diff','--name-only','--diff-filter=AM',before,'HEAD','--','living_world/scripts/'],cwd=REPO,text=True,capture_output=True)
  if result.returncode==0:
   paths=[]
   for name in result.stdout.splitlines():
    p=(REPO/name).resolve()
    if p.parent==ROOT/'scripts' and p.suffix in ('.json','.txt') and p.is_file():paths.append(p)
   if paths:return sorted(set(paths))
 # Engine updates run a known regression story. Not a publishing queue.
 return [ROOT/'scripts'/'prose_smoke.txt', ROOT/'scripts'/'bus_bag.json']
def selftest():
 import copy
 a=load_script(ROOT/'scripts'/'bus_bag.json')
 M.compile_script(copy.deepcopy(a))
 M.compile_script(load_script(ROOT/'scripts'/'village_text.txt'))
 invalid=copy.deepcopy(a)
 invalid['scenes'][1]['actors'][2]['seat']=0
 try:M.compile_script(invalid)
 except ValueError:pass
 else:raise AssertionError('Duplicate seat was accepted')
 invalid=copy.deepcopy(a)
 invalid['scenes'][0]['actors'][0]['action']='fly'
 try:M.compile_script(invalid)
 except ValueError:pass
 else:raise AssertionError('Unsupported action was accepted')
 try:parse_text('අද රුවන් කඩේට ගියා.')
 except ValueError:pass
 else:raise AssertionError('Unstaged prose was accepted')
 print('Input, duplicate seat, unknown motion and incomplete story tests passed')
def run():
 OUT.mkdir(parents=True,exist_ok=True)
 summary=[];seen=set()
 for p in choose():
  digest=hashlib.sha256(p.read_bytes()).hexdigest()
  if digest in seen:continue
  seen.add(digest)
  dest=OUT/(re.sub(r'[^A-Za-z0-9_-]','_',p.stem)+'_'+digest[:10])
  dest.mkdir(parents=True,exist_ok=True)
  record={'script':p.name,'sha256':digest,'output':dest.name,'status':'failed','publish_allowed':False}
  try:
   # Each story gets its own output and no stale file can be reused.
   subprocess.run([sys.executable,str(ROOT/'story_machine.py'),str(p),'--output',str(dest)],check=True)
   quality=json.loads((dest/'quality.json').read_text())
   if quality.get('technical_checks')!='passed' or not (dest/'Story_Sinhala.mp4').is_file():raise RuntimeError('Missing verified render')
   record['visual_quality']=quality.get('visual_quality','not_checked')
   record['status']='rendered_for_review' if record['visual_quality']=='pass' else 'visual_review_required'
  except Exception as e:
   record['error']=str(e)
   (dest/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
  summary.append(record)
  (OUT/'queue_report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
 if not summary or any(r['status']=='failed' for r in summary):raise SystemExit(1)
if __name__=='__main__':
 if '--selftest' in sys.argv:selftest()
 else:run()
