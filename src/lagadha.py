"""Exact mean-motion Vedanga Jyotisa engine. Epoch: conjunction at Sravistha, winter solstice."""
from fractions import Fraction as F
from math import floor, ceil
import argparse, csv, json, logging
from lagadha_logging import get_logger,configure_logging,emit,stage
from lagadha_validation import rational,integer,interval
log=get_logger('core')
D=1830; T=1860; M=62; N=1809
NAK='Dhanishtha Shatabhishaj Purva_Bhadrapada Uttara_Bhadrapada Revati Ashvini Bharani Krittika Rohini Mrigashirsha Ardra Punarvasu Pushya Ashlesha Magha Purva_Phalguni Uttara_Phalguni Hasta Chitra Svati Vishakha Anuradha Jyeshtha Mula Purva_Ashadha Uttara_Ashadha Shravana'.split()
MONTH='Magha Phalguna Chaitra Vaishakha Jyeshtha Ashadha Shravana Bhadrapada Ashvina Karttika Margashirsha Pausha'.split()
RTU='Shishira Vasanta Grishma Varsha Sharad Hemanta'.split()
# Scheduling convention: extra month after each 30 ordinary months; repeat following name.
def month_label(m):
    m=integer(m,'lunar_month_index')
    y,k=divmod(m,62)
    if k in (30,61): return 'Adhika '+MONTH[(k-(k==61))%12]
    return MONTH[(k-(k>30))%12]
def state(d):
    d=rational(d,'day'); t=d*62/61; moon=d*603/610; sun=d*9/122; m=floor(t/30); ti=floor(t)%30+1
    day=floor(d); season=floor(d/61); a=floor(d/183); x=d%366; daylight=12+2*min(x,366-x)/61
    return dict(day=str(d),yuga=floor(d/D),year=floor(d/366),day_in_yuga=str(d%D),ayana='Uttara' if a%2==0 else 'Dakshina',rtu=RTU[season%6],lunar_month_index=m,amanta=month_label(m),paksha='Shukla' if ti<=15 else 'Krishna',tithi=ti if ti<=15 else ti-15,tithi_30=ti,tithi_fraction=str(t%1),half_tithi_index=floor(t*2),moon_nak=NAK[floor(moon)%27],moon_nak_fraction=str(moon%1),sun_nak=NAK[floor(sun)%27],sun_nak_fraction=str(sun%1),elongation_deg=str(t*12%360),moon_deg_from_epoch=str(moon*F(40,3)%360),sun_deg_from_epoch=str(sun*F(40,3)%360),daylight_muhurta=str(daylight),night_muhurta=str(30-daylight))
def event(kind,i):
    rates={'tithi':F(61,62),'half_tithi':F(61,124),'parvan':F(915,62),'month':F(915,31),'moon_nak':F(610,603),'sun_nak':F(122,9),'rtu':F(61),'ayana':F(183),'year':F(366),'yuga':F(1830)}
    if kind not in rates:raise ValueError('unsupported event kind')
    return rates[kind]*integer(i,'event_index')
def anomalies(d):
    d=rational(d,'day')
    t0=floor(d*62/61); t1=floor((d+1)*62/61); n0=floor(d*603/610); n1=floor((d+1)*603/610)
    return dict(skipped_tithi=[i%30+1 for i in range(t0+1,t1)],repeated_tithi=t0==t1,repeated_nak=n0==n1)
def extras(s,e):
    # count starts in (s,e]; exact boundaries
    s,e=interval(s,e)
    return [(i,event('month',i),event('month',i+1)) for i in range(floor(F(s)*31/915)-1,ceil(F(e)*31/915)+1) if i%62 in (30,61) and s<event('month',i)<=e]
def scan(length):
    length=integer(length,'length',1,7320)
    out=[]
    for s in range(7320-length+1):
        e=s+length; starts=extras(s,e); completed=extras(s-event('month',1),e-event('month',1))
        if len(starts)==5: out.append(dict(start=s,end=e,extra_starts=len(starts),extra_ends=len(completed),start_yuga=s//D,end_yuga=e//D,internal_boundaries=sum(s<b<e for b in range(D,7320,D)),start_rtu=state(s)['rtu'],start_tithi=state(s)['tithi_30']))
    emit(log,logging.DEBUG,'scan.completed',length=length,matches=len(out))
    return out
def tests():
    assert event('tithi',1860)==event('month',62)==event('moon_nak',1809)==1830
    assert event('half_tithi',3720)==1830
    assert state(0)['moon_nak']==state(1830)['moon_nak']=='Dhanishtha'
    assert state(183)['sun_nak']=='Ashlesha'
    assert sum(len(anomalies(d)['skipped_tithi']) for d in range(D))==30
    assert sum(anomalies(d)['repeated_nak'] for d in range(D))==21
    assert not any(anomalies(d)['repeated_tithi'] for d in range(D))
    for d in range(D):
        s=state(d); assert (F(s['moon_deg_from_epoch'])-F(s['sun_deg_from_epoch']))%360==F(s['elongation_deg'])
    assert len(extras(-1,7320))==8
    assert month_label(30)=='Adhika Shravana' and month_label(61)=='Adhika Magha'
    emit(log,logging.INFO,'core.invariants.passed',civil_days=D,elongation_checks=D,skipped_tithis=30,repeated_nakshatras=21)
    print('PASS: closure, half-tithi, solstice, anomaly counts, 1830 elongation identities, intercalation labels')
def write_csv(path,rows,fieldnames=None):
    if not rows and fieldnames is None:raise ValueError('empty CSV requires explicit fieldnames')
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fieldnames or list(rows[0])); w.writeheader(); w.writerows(rows)
    emit(log,logging.INFO,'dataset.written',name=__import__('pathlib').Path(path).name,rows=len(rows))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--day');p.add_argument('--export');p.add_argument('--test',action='store_true');p.add_argument('--event',nargs=2)
    p.add_argument('--log-level',choices=['DEBUG','INFO','WARNING','ERROR','CRITICAL']);p.add_argument('--log-file')
    a=p.parse_args();configure_logging(a.log_level,a.log_file)
    try:
        if a.test:
            with stage(log,'core_invariants'):tests()
        if a.day is not None:print(json.dumps(state(a.day),indent=2))
        if a.event:print(event(a.event[0],int(a.event[1])))
        if a.export:
            from pathlib import Path
            q=Path(a.export);q.mkdir(parents=True,exist_ok=True)
            with stage(log,'calendar_export'):
                write_csv(q/'four_yuga_daily.csv',[state(d)|anomalies(d) for d in range(7320)])
                for n in (4758,4764):
                    r=scan(n);write_csv(q/f'exile_{n}.csv',r)
                    emit(log,logging.INFO,'usecase.exile_summary',length=n,matches=len(r),four_yugas=sum(x['internal_boundaries']==3 for x in r))
    except (ValueError,ZeroDivisionError,OverflowError) as exc:
        emit(log,logging.ERROR,'cli.input_error',error_type=type(exc).__name__)
        p.error(str(exc))
    return 0
if __name__=='__main__':raise SystemExit(main())
