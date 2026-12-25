"""Separate external physical reference check. Requires pyswisseph==2.10.3.2.
Not part of the original Lagadha engine. UTC approximated as UT for this modern example.
"""
import json, math
from datetime import datetime
from pathlib import Path
import swisseph as swe
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'docs/data/world_use_cases.json').read_text())['apollo']
p=a['physical_reference']
d=datetime.fromisoformat(a['time'].replace('Z','+00:00'))
jd=swe.julday(d.year,d.month,d.day,d.hour+d.minute/60+d.second/3600)
sun,sflag=swe.calc_ut(jd,swe.SUN,swe.FLG_MOSEPH)
moon,mflag=swe.calc_ut(jd,swe.MOON,swe.FLG_MOSEPH)
assert sflag & swe.FLG_MOSEPH and mflag & swe.FLG_MOSEPH
e=(moon[0]-sun[0])%360
assert abs(jd-p['julian_day_ut'])<1e-8
assert abs(sun[0]-p['sun_longitude_deg'])<1e-5
assert abs(moon[0]-p['moon_longitude_deg'])<1e-5
assert abs(e-p['elongation_deg'])<1e-5
assert math.floor(e/12)+1==p['tithi_30']==6
def elongation(j):
    return (swe.calc_ut(j,swe.MOON,swe.FLG_MOSEPH)[0][0]-swe.calc_ut(j,swe.SUN,swe.FLG_MOSEPH)[0][0])%360
for target,key in [(60,'tithi_start_approx'),(72,'tithi_end_approx')]:
    v=datetime.fromisoformat(p[key].replace('Z','+00:00'))
    j=swe.julday(v.year,v.month,v.day,v.hour+v.minute/60+v.second/3600)
    assert abs(elongation(j)-target)<.001
print('PASS: external Moshier physical tithi and boundary reference (not original Lagadha)')
