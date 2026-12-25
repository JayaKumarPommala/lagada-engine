"""Validate, regenerate all data, and stage the public site."""
from pathlib import Path
from fractions import Fraction as F
import subprocess, sys, json, shutil, hashlib
root=Path(__file__).resolve().parents[1]
def run(*args):
    subprocess.run([sys.executable,*args],cwd=root,check=True)
run('src/lagadha.py','--test','--export','data')
run('-m','unittest','discover','-s','tests')
units={'tithi':F(61,62),'half_tithi':F(61,124),'half_civil_day':F(1,2),'parvan':F(915,62),'synodic_month':F(915,31),'solar_month':F(61,2),'rtu':F(61),'ayana':F(183),'year':F(366),'moon_nak':F(610,603),'yuga':F(1830)}
assert units['tithi']*62==61
assert units['half_tithi']*12==F(366,62)
assert units['half_civil_day']*12==6
assert units['synodic_month']*62==1830
assert units['rtu']*6==366
assert units['ayana']*2==366
assert units['year']*5==1830
data={'units_days':{k:str(v) for k,v in units.items()},'seasons':[{'name':n,'start_day':i*61,'end_day':(i+1)*61,'tithis':62} for i,n in enumerate(['Shishira','Vasanta','Grishma','Varsha','Sharad','Hemanta'])],'ayana_days':183,'year_days':366,'year_tithis':372,'yuga_days':1830,'yuga_tithis':1860,'epoch':'ideal winter solstice conjunction at Dhanishtha','four_yuga_status':'experimental window'}
(root/'data/foundation.json').write_text(json.dumps(data,indent=2)+'\n')
out=root/'public'
if out.exists(): shutil.rmtree(out)
out.mkdir()
for name in ['docs','data','src','research','tests']:
    shutil.copytree(root/name,out/name,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(root/'data',out/'docs'/'data',dirs_exist_ok=True)
# Publish research content only; omit implementation files from the public artifact.
for name in ['src','tests','research']:
    shutil.rmtree(out/name,ignore_errors=True)
(out/'index.html').write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=docs/"><a href="docs/">Open research atlas</a>')
manifest={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Site built; files:',len(manifest))
