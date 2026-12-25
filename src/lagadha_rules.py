"""Sastry–Sarma (1985), sections II–V. Exact and historical-shortcut lanes.
Historical readings are not silently substituted for the exact mean-motion core.
Indices: elapsed parvans P and tithis t are zero-based; visuva ordinal is one-based.
"""
from fractions import Fraction as F
from math import floor
from lagadha import state, event, NAK, extras
from lagadha_validation import rational,integer,interval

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
    if unit not in UNITS or target not in UNITS:raise ValueError('unsupported metrology unit')
    return rational(value)*UNITS[unit]/UNITS[target]
def parvarasi(y,m,p):
    """R4/Y13; ordinary elapsed months convention, not adhika month input."""
    integer(y,'year',0,5);integer(m,'month',0,11);integer(p,'fortnight',0,1)
    b=24*y+2*m+p
    if b>120: raise ValueError('outside yuga')
    return b+2*(b//60)
def parvan_end(P):
    d=event('parvan',P)
    return {'day':floor(d),'bhaga':(94*P)%124,'instant':d}
def bhamsa(P):
    P=integer(P,'parvan')
    q,r=divmod(P,12)
    s=(8*q+11*r)%124
    return s,(s+62*(P%2))%124
def navaka(P):
    P=integer(P,'parvan')
    q,r=divmod(P,9)
    h=(q+7*r+62*(q%2)+62*(P%2))%124
    rise=(h-94*P)%124
    return {'hour_angle_parts':h,'rising_parts':rise,'schematic_lagna_sectors':F(27*rise,124)}
def javadi(b):
    """R14–15/Y17–18; residue 0 represents item 27."""
    b=integer(b,'bhamsa')
    i=(b-1)%27
    return NAK[(5+5*i)%27]
def exact_positions(P,t=0):
    P=integer(P,'parvan');t=integer(t,'tithi_offset',0,14)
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
    P=integer(P,'parvan');t=integer(t,'tithi_offset',0,14)
    return (94*P-2*t)%124
def solar_nak_start(P,t):
    x=exact_positions(P,t)
    return x['instant']-x['sun_amsa']/9*UNITS['tithi']
def sidereal_correction(d):
    """R12/Y27. Rounded-third plus step reconstruction; not an extra civil day."""
    d=rational(d,'day')
    return {'exact_parts':124*d/366,'shortcut_parts':floor(d/3+F(1,2))+floor(d/183)}
def seasonal_remainder(P):
    return (-15*integer(P,'parvan'))%62
def daylight(d):
    d=rational(d,'day')%366
    return 12+2*min(d,366-d)/61
def visuva(n):
    """R31/33, Y23: nth midpoint of ayana; tithi END, not current tithi."""
    integer(n,'visuva_ordinal',1,10)
    t=93*(2*n-1); p,r=divmod(t,15)
    return {'ordinal':n,'day':event('tithi',t),'elapsed_tithi':t,
            'completed_parvans':p,'tithi_after_parvan':r,'ending_tithi_30':(t-1)%30+1}
def special_days():
    return {'ayana':[{'ordinal':i+1,**state(183*i)} for i in range(10)],
            'rtu':[{'ordinal':i+1,**state(61*i)} for i in range(30)],
            'visuva':[visuva(i) for i in range(1,11)]}
def syzygy_omission_indicator(P):
    """Y12 quarter-day criterion; distinct from fixed-sunrise omission."""
    P=integer(P,'parvan',0)
    if P==0:return None  # epoch is not a completed parvan
    return ritual_parvan(P)['omit']
def complete_extra_months(s,e):
    """Closed containment of whole lunations; endpoint policy explicit."""
    s,e=interval(s,e)
    return [(i,a,b) for i,a,b in extras(s-UNITS['lunation'],e) if s<=a and b<=e]
def upavasatha(tithi_30,moonrise_after_sunrise):
    """R34 observational predicate; no local horizon model or timing invented."""
    integer(tithi_30,'tithi',1,30)
    if moonrise_after_sunrise is not None and type(moonrise_after_sunrise) is not bool:raise ValueError('moonrise relation must be bool or None')
    if tithi_30!=29:return False
    return moonrise_after_sunrise
def corrected_clock(d,extra_day_per_yuga=False):
    """Sastry p67 interpretation only: insert non-reckoned day, don't change rates."""
    d=rational(d,'day')
    if not extra_day_per_yuga: return d
    q,r=divmod(d,1831)
    if r>=1830: return None
    return 1830*q+r

# Backward-compatible spelling; the ASCII API is preferred.
viṣuva=visuva
SYMBOLS='Jau Drā Gaḥ Khe Śve Hiḥ Ro Śā Cit Mū Śa Nyaḥ Sū Mā Dhāḥ Naḥ Re Mṛ Ghāḥ Svā Paḥ Jaḥ Kṛ Syaḥ Ha Jye Sthāḥ'.split()
UGRA={'Ardra','Chitra','Vishakha','Shravana','Ashvini'}
KRURA={'Magha','Svati','Jyeshtha','Mula','Bharani'}
UNITS.update({'savana_month':F(30),'sidereal_lunar_month':F(1830,67),'solar_day_360':F(61,60),'lunar_ayana':F(915,67),'lunar_rtu':F(305,67),'pada_of_day':F(1,4),'pada_of_kala':F(1,603*4)})
def proportional(known_quantity,known_result,target_quantity):
    """R24/Y42, pp.40–41."""
    q=rational(known_quantity,'known_quantity')
    if not q:raise ValueError('known quantity cannot be zero')
    return rational(known_result)*rational(target_quantity)/q
def mnemonic_register():
    return [{'index':i,'symbol':SYMBOLS[i-1],'nakshatra':javadi(i),'deity':DEITY[javadi(i)],'classification':'ugra' if javadi(i) in UGRA else 'krura' if javadi(i) in KRURA else 'not listed in Y36'} for i in range(1,28)]
def nak_entry_classification(P):
    """R15/Y17, pp.56–57: sufficient conditions, not biconditionals.
    The second criterion follows Sastry's emendation of the corrupt ending.
    """
    x=exact_positions(P); b=bhamsa(P)[1]; d=x['instant']
    a=parvan_end(P)['bhaga']; start=bhadanakala(P)['exact_start']
    return {'P':P,'nak_parts':b,'day_parts':a,
            'text_tithi_guarantee':b<=62,
            'text_previous_day_guarantee':b>a,
            'exact_in_ending_tithi':d-UNITS['tithi']<=start<d,
            'exact_day_offset':floor(start)-floor(d),
            'start_at_boundary':start==d}
def ritual_parvan(P):
    """Y12, pp.48–49. Equality 31 is not resolved by Sastry's wording.
    P=0 is an epoch, not a completed parvan. Never use as sunrise kshaya.
    """
    integer(P,'completed_parvan',1)
    a=parvan_end(P)['bhaga']
    return {'P':P,'parts':a,'quarter':a//31+1,
            'omit':True if a<31 else False if a>31 else None,
            'boundary_31':a==31}
def next_ritual_omission(P):
    for n in range(max(1,P),max(1,P)+125):
        if ritual_parvan(n)['omit'] is True: return n
    raise AssertionError('cycle must contain first-quarter endings')
def seasonal_shortcut(P):
    """R23/Y41 p65: each four-parvan block is short by two tithis."""
    q,r=divmod(P,4); raw=2*q-15*r
    return {'nominal_completed_seasons':q,'accumulated_half_tithis':F(4*q,2),
            'unreduced_remaining':raw,'remaining_mod_62':raw%62}
def solar_entry_shortcut(P,t):
    """Y26 p63: Sastry's simplified complement; retain fractional parts."""
    x=exact_positions(P,t); b=x['sun_amsa']; q,r=divmod(b,9)
    partial=F(2*r,9); total=2*q+partial
    days=(b+total)/11
    start=x['instant']+total/124-days
    return {'quotient':q,'remainder':r,'partial_complement':partial,'total_complement':total,'days_back':days,'start':start}
def adhika_parvarasi(slot,fortnight):
    """Explicit elapsed parvan at start of an intercalary fortnight."""
    integer(slot,'adhika_slot',1,2);integer(fortnight,'fortnight',0,1)
    return (60 if slot==1 else 122)+fortnight
def year_name(n):
    integer(n,'year_ordinal',1,5)
    return ['Samvatsara','Parivatsara','Idavatsara','Anuvatsara','Id_Udvatsara'][n-1]
def clepsydra():
    """Y24 and Sastry p37: relative volume in adhaka, not SI calibration."""
    return {'adhaka_water_palas':50,'drona_adhaka':4,'kudava_adhaka':F(1,16),'nadika_adhaka':F(61,16),'nadika_water_palas':F(1525,8),'daily_daylight_increment_prastha':1,'daily_daylight_increment_nadika':F(4,61)}
def upavasatha_observation(tithi_30,moonrise_relation=None,magha_first_day=False):
    """R34 p66–67: explicit observational categories, no invented threshold."""
    if moonrise_relation not in (None,'just_after','before','other'): raise ValueError('unknown relation')
    integer(tithi_30,'tithi',1,30)
    return {'eligible':False if tithi_30!=29 else None if moonrise_relation is None else moonrise_relation=='just_after',
            'ud_drsta':None if moonrise_relation is None else moonrise_relation=='before',
            'magha_link': 'Shravana/Sravishtha transition; Sastry note 4 proposes optional intercalary day' if magha_first_day else None,
            'observation_required':moonrise_relation is None}
def yuga_constants():
    return {'civil_days':1830,'solar_years':5,'savana_months':61,'synodic_months':62,'lunar_sidereal_months':67,'solar_months':60,'parvans':124,'tithis':1860,'sidereal_risings':1835,'lunar_risings':1768,'lunar_nakshatra_traversals':1809,'solar_nakshatra_traversals':135,'lunar_ayanas':134,'lunar_rtus':402,'solar_rtus':30,'solar_ayanas':10,'schematic_lagnas':49545}
def audit_data():
    """Every tithi-boundary state once, P=0..123, t=0..14."""
    rows=[]
    for p in range(124):
        for t in range(15):
            x=exact_positions(p,t); a=tithi_nak(p,t); b=daily_bhadana(p,t)
            n=15*p+t
            rows.append({'P':p,'t':t,'elapsed_tithis':n,'current_tithi_30':n%30+1,'ending_tithi_30':(n-1)%30+1 if n else None,'mnemonic':a['mnemonic'],'exact':a['exact'],'nak_match':a['mnemonic']==a['exact'],'entry_match':b['shortcut_kala']==b['exact_kala']})
    return rows

def solar_sector_rule(P,t=0):
    """Y25, p62: keep the whole parvan term saparva."""
    return F(P)+F(11*P+9*t,124)
def quarter_asterism_rule(P):
    """Y14, p52: quarter-yuga checkpoints and exact kala/bhaga conversion."""
    d=event('parvan',P)
    return {'P':P,'day_parts':124*(d%1),'lunar_parts':bhamsa(P)[1],
            'quarter_yuga':P%31==0,'elapsed_lunar_sectors':F(1809*P,124),
            'kala_per_day_part':F(603,124)}
def lunar_season_state(d):
    """Nominal lunar ayana/rtu, not terrestrial seasons, R19/Y30."""
    d=rational(d,'day')
    a=floor(d/UNITS['lunar_ayana']); s=floor(d/UNITS['lunar_rtu'])
    return {'elapsed_lunar_ayanas':a,'elapsed_lunar_rtus':s,
            'lunar_ayana':('northward' if a%2==0 else 'southward'),
            'lunar_rtu_index':s%6+1}

def rtusesa_half_tithi(P):
    """R23/Y41, Sastry p65. Accumulation, NOT insertion of extra civil time."""
    q,j=divmod(P,4)
    return {'elapsed_parvans':P,'raw_half_tithi_accumulation':F(P,2),
            'nominal_four_parvan_blocks':q,'block_deficit_tithis':2*q,
            'remaining_parvans':j,'season_remaining_tithis':(-15*P)%62,
            'civil_time_inserted':0}

def parvan_entry_audit(P):
    """Compare source sufficient conditions, commentary inference, and exact boundaries."""
    d=event('parvan',P); b=bhamsa(P)[1]; start=bhadanakala(P)['exact_start']
    threshold=UNITS['tithi']*124/UNITS['lunar_nak']
    return {'P':P,'elapsed_nak_parts':b,'exact_threshold_parts':threshold,
            'ending_tithi_start':d-UNITS['tithi'],'parvan_end':d,
            'nak_entry':start,'entry_in_ending_tithi':d-UNITS['tithi']<=start<d,
            'entry_previous_civil_day':floor(start)<floor(d),
            'commentary_converse_claim':b>62,
            'converse_disagrees':b>62 and d-UNITS['tithi']<=start<d}

def daylight_example_audit(P):
    """Compare exact conversion with the printed integer-day example at P=54."""
    d=event('parvan',P)
    x=min(d%366,366-d%366)
    return {'P':P,'seasonal_day_argument':x,'exact_daylight_muhurta':daylight(d),
            'integer_day_argument':floor(x),'integer_daylight_muhurta':12+F(2*floor(x),61)}

def seasonal_y11(n):
    """Ordinal 1..30. Exact grid corroborates Sastry pp47–48; grammar emended."""
    integer(n,'season_ordinal',1,30)
    t=62*(n-1)
    return {'ordinal':n,'half_yuga':(n-1)//15+1,'ordinal_in_half':(n-1)%15+1,
            'day':F(t)*UNITS['tithi'],'elapsed_tithis':t,
            'current_tithi_30':t%30+1,'ending_tithi_30':(t-1)%30+1 if t else None,
            'state':state(F(t)*UNITS['tithi'])}

def y14_quarter_table():
    """Printed p52 checkpoints; day and sector parts are distinct quantities."""
    return [quarter_asterism_rule(p) for p in (0,31,62,93,124)]

def y30_relations():
    """Printed pp38,41; numerical pada=31, not a physical unit conversion."""
    pada=31
    return {'solar_nakshatra_traversals':135,'lunar_ayanas':135-1,
            'numerical_pada':pada,'parvans':4*pada,'kasthas_per_kala':4*pada}

def sidereal_rounding_audit(d):
    """R12/Y27: compare exact rotation and explicit modern rounding choices."""
    d=rational(d,'day')
    if not 0<=d<=366: raise ValueError('elapsed day within year')
    exact=F(124)*d/366
    correction=floor(d/183)
    floor_lane=floor(d/3)+correction
    round_lane=floor(d/3+F(1,2))+correction
    return {'day':d,'exact_parts':exact,'floor_third_plus_step':floor_lane,
            'rounded_third_plus_step':round_lane,'rounded_exact':floor(exact+F(1,2)),
            'floor_error':floor_lane-exact,'round_error':round_lane-exact,
            'continuous_identity':d/3+d/183}
