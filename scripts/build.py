"""Validate, regenerate all data, and stage the public site."""
from pathlib import Path
from fractions import Fraction as F
import subprocess, sys, json, shutil, hashlib, os, logging
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
os.environ.setdefault('LAGADHA_LOG_FILE',str(root/'logs'/'lagadha.jsonl'))
from lagadha_logging import configure_logging,get_logger,emit,stage
configure_logging();log=get_logger('build')
def run(*args):
    with stage(log,' '.join(args)):subprocess.run([sys.executable,*args],cwd=root,check=True)
def main():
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
    # Produce a research-only rule dataset using the same functions tested above.
    sys.path.insert(0,str(root/'src'))
    import lagadha_rules as rules
    def serial(x):
        if isinstance(x,F): return str(x)
        raise TypeError(type(x))
    rule_data={'units_days':rules.UNITS,'deities':rules.DEITY,'special_days':rules.special_days(),'parvans':[{'P':p,'ending':rules.parvan_end(p),'bhamsa':rules.bhamsa(p),'navaka':rules.navaka(p),'bhadana':rules.bhadanakala(p),'seasonal_remainder':rules.seasonal_remainder(p),'omission_indicator':rules.syzygy_omission_indicator(p)} for p in range(125)],'tithi_rules':[{'P':p,'t':t,'exact':rules.exact_positions(p,t),'nak':rules.tithi_nak(p,t),'bhadana':rules.daily_bhadana(p,t),'ending_parts':rules.tithi_end_parts(p,t),'solar_start':rules.solar_nak_start(p,t)} for p in range(124) for t in range(15)]}
    for target in [out/'docs'/'data'/'rules.json',out/'data'/'rules.json']:
        target.write_text(json.dumps(rule_data,default=serial,ensure_ascii=False,indent=2)+'\n')
    # Expanded audit: all numeric outputs are generated, not hard-coded charts.
    audit={'constants':rules.yuga_constants(),'difficult_readings':{'Y11':[rules.seasonal_y11(i) for i in range(1,31)],'Y14':rules.y14_quarter_table(),'Y30':rules.y30_relations(),'R12_Y27':[rules.sidereal_rounding_audit(d) for d in range(367)]},'textual_half_tithi':[rules.rtusesa_half_tithi(p) for p in range(125)],'entry_commentary_comparison':[rules.parvan_entry_audit(p) for p in range(1,125)],'daylight_examples':[rules.daylight_example_audit(p) for p in (54,93)],'quarter_asterism':[rules.quarter_asterism_rule(p) for p in range(125)],'lunar_season_boundaries':[{'day':rules.UNITS['lunar_rtu']*i,**rules.lunar_season_state(rules.UNITS['lunar_rtu']*i)} for i in range(402)],'mnemonic_register':rules.mnemonic_register(),'parvan_entry':[rules.nak_entry_classification(p) for p in range(1,125)],'ritual_parvan':[rules.ritual_parvan(p) for p in range(1,125)],'seasonal':[rules.seasonal_shortcut(p) for p in range(125)],'tithi_comparison':rules.audit_data(),'clepsydra':rules.clepsydra(),'sidereal':[{'day':d,**rules.sidereal_correction(d)} for d in range(367)]}
    (out/'docs'/'data'/'audit.json').write_text(json.dumps(audit,default=serial,ensure_ascii=False,indent=2)+'\n')
    import csv
    for length in (4758,4764):
        target=out/'docs'/'data'/f'exile_complete_{length}.csv'
        with target.open('w',newline='') as f:
            w=csv.writer(f); w.writerow(['start','end','extra_starts','complete_extra_months','internal_boundaries'])
            for s in range(7320-length+1):
                e=s+length
                whole=rules.complete_extra_months(s,e)
                if len(whole)==5: w.writerow([s,e,len(rules.extras(s,e)),len(whole),sum(s<i<e for i in (1830,3660,5490))])
    manifest={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Site built; files:',len(manifest))
    emit(log,logging.INFO,'build.completed',files=len(manifest))
if __name__=='__main__':
    with stage(log,'research_site_build'):main()
