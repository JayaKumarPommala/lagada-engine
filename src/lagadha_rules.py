"""Sastry–Sarma (1985), sections II–V. Exact and historical-shortcut lanes.
Historical readings are not silently substituted for the exact mean-motion core.
Indices: elapsed parvans P and tithis t are zero-based; visuva ordinal is one-based.
"""
from fractions import Fraction as F
from math import floor
from lagadha import state, event, NAK, extras

UNITS={'civil_day':F(1),'bhaga':F(1,124),'kala':F(1,603),
       'kastha':F(1,603*124),'matra':F(1,603*124*10),
       'gurvaksara':F(1,603*124*5),'nadika':F(1,60),
       'muhurta':F(1,30),'tithi':F(61,62),'half_tithi':F(61,124),
       'parvan':F(915,62),'lunation':F(915,31),'solar_month':F(61,2),
       'rtu':F(61),'ayana':F(183),'year':F(366),'yuga':F(1830),
       'sidereal_day':F(366,367),'lunar_nak':F(610,603),'solar_nak':F(122,9)}
DEITIES='Agni Prajapati Soma Rudra Aditi Brihaspati Sarpas Pitrs Bhaga Aryaman Savitr Tvastr Vayu Indragni Mitra Indra Nirriti Apas Vishvedevas Vishnu Vasus Varuna Aja_Ekapad Ahirbudhnya Pushan Ashvins Yama'.split()
DEITY=dict(zip(NAK[7:]+NAK[:7],DEITIES))
YEARS=['Samvatsara','Parivatsara','Idavatsara','Anuvatsara','Idvatsara']
def metrology(value,unit,target):
    return F(value)*UNITS[unit]/UNITS[target]
def parvarasi(y,m,p):
    """R4/Y13; ordinary elapsed months convention, not adhika month input."""
    if not (0<=y<=5 and 0<=m<12 and p in (0,1)): raise ValueError('ordinary calendar coordinates')
    b=24*y+2*m+p
    if b>120: raise ValueError('outside yuga')
    return b+2*(b//60)
def parvan_end(P):
    d=event('parvan',P)
    return {'day':floor(d),'bhaga':(94*P)%124,'instant':d}
def bhamsa(P):
    q,r=divmod(P,12)
    s=(8*q+11*r)%124
    return s,(s+62*(P%2))%124
def navaka(P):
    q,r=divmod(P,9)
    h=(q+7*r+62*(q%2)+62*(P%2))%124
    rise=(h-94*P)%124
    return {'hour_angle_parts':h,'rising_parts':rise,'schematic_lagna_sectors':F(27*rise,124)}
def javadi(b):
    """R14–15/Y17–18; residue 0 represents item 27."""
    i=(b-1)%27
    return NAK[(5+5*i)%27]
def exact_positions(P,t=0):
    d=event('tithi',15*P+t)
    sun=F(135,1830)*d; moon=F(1809,1830)*d
    return {'instant':d,'sun_sector':sun,'moon_sector':moon,
            'sun_nak':NAK[floor(sun)%27],'moon_nak':NAK[floor(moon)%27],
            'sun_amsa':124*(sun%1),'moon_amsa':124*(moon%1)}
def bhadanakala(P):
    """R11/Y19 emended rule; returns clock fraction, with exact day separately."""
    b=bhamsa(P)[1]; q,r=divmod(b,8)
    d=exact_positions(P)['instant']; moon=exact_positions(P)['moon_sector']
    start=d-(moon%1)*UNITS['lunar_nak']
    return {'shortcut_kala':(19*q-73*r)%603,'exact_start':start,
            'exact_day':floor(start),'exact_kala':603*(start%1)}
def tithi_nak(P,t):
    """Y20 mnemonic approximate; exact lane is authoritative for this model."""
    x=exact_positions(P,t)
    return {'mnemonic':javadi(bhamsa(P)[1]+11*t),'exact':x['moon_nak'],
            'exact_amsa':x['moon_amsa'],'nominal_advance_error_amsa':F(17*t,5)}
def daily_bhadana(P,t):
    b=bhadanakala(P); x=exact_positions(P,t)
    start=x['instant']-(x['moon_sector']%1)*UNITS['lunar_nak']
    return {'shortcut_kala':(b['shortcut_kala']+7*t)%603,
            'exact_start':start,'exact_kala':603*(start%1)}
def tithi_end_parts(P,t):
    return (94*P-2*t)%124
def solar_nak_start(P,t):
    x=exact_positions(P,t)
    return x['instant']-x['sun_amsa']/9*UNITS['tithi']
def sidereal_correction(d):
    """R12/Y27. Explicit floor approximation, not an extra civil day."""
    d=F(d)
    return {'exact_parts':124*d/366,'shortcut_parts':floor(d/3)+floor(d/183)}
def seasonal_remainder(P):
    return (-15*P)%62
def daylight(d):
    d=F(d)%366
    return 12+2*min(d,366-d)/61
def viṣuva(n):
    """R31/33, Y23: nth midpoint of ayana; tithi END, not current tithi."""
    if not 1<=n<=10: raise ValueError('ordinal 1..10')
    t=93*(2*n-1); p,r=divmod(t,15)
    return {'ordinal':n,'day':event('tithi',t),'elapsed_tithi':t,
            'completed_parvans':p,'tithi_after_parvan':r,'ending_tithi_30':(t-1)%30+1}
def special_days():
    return {'ayana':[{'ordinal':i+1,**state(183*i)} for i in range(10)],
            'rtu':[{'ordinal':i+1,**state(61*i)} for i in range(30)],
            'visuva':[viṣuva(i) for i in range(1,11)]}
def syzygy_omission_indicator(P):
    """Y12 quarter-day criterion; distinct from fixed-sunrise omission."""
    return parvan_end(P)['bhaga']<31
def complete_extra_months(s,e):
    """Closed containment of whole lunations; endpoint policy explicit."""
    s,e=F(s),F(e)
    return [(i,a,b) for i,a,b in extras(s-UNITS['lunation'],e) if s<=a and b<=e]
def upavasatha(tithi_30,moonrise_after_sunrise):
    """R34 observational predicate; no local horizon model or timing invented."""
    if moonrise_after_sunrise is None: return None
    return tithi_30==29 and bool(moonrise_after_sunrise)
def corrected_clock(d,extra_day_per_yuga=False):
    """Sastry p67 interpretation only: insert non-reckoned day, don't change rates."""
    d=F(d)
    if not extra_day_per_yuga: return d
    q,r=divmod(d,1831)
    if r>=1830: return None
    return 1830*q+r
