"""External observational evidence for R34; never changes the Lagadha core."""
from datetime import datetime
from math import isfinite
def assess(record, window_minutes=None):
    kind=record.get('type')
    if kind not in ('direct_observation','published_calculation','synthetic_test'):
        raise ValueError('explicit evidence kind required')
    if not record.get('source') or not record.get('place'):
        raise ValueError('source and location required')
    if window_minutes is not None and (not isfinite(window_minutes) or window_minutes<=0):
        raise ValueError('positive finite research tolerance required')
    t=record.get('tithi_at_sunrise')
    if t is not None and (type(t) is not int or not 1<=t<=30): raise ValueError('invalid tithi')
    precision=record.get('precision_minutes',0)
    if not isfinite(precision) or precision<0: raise ValueError('invalid precision')
    def instant(key):
        if record.get(key) is None:return None
        x=datetime.fromisoformat(record[key])
        if x.utcoffset() is None: raise ValueError('offset-aware timestamps required')
        return x
    sun,moon=instant('sunrise'),instant('moonrise')
    delay=(moon-sun).total_seconds()/60 if sun is not None and moon is not None else None
    lower,upper=(delay-precision,delay+precision) if delay is not None else (None,None)
    if delay is None: ordering='unknown'
    elif upper<0: ordering='before'
    elif lower>0: ordering='after'
    else: ordering='uncertain'
    # Ancient text provides no numeric cutoff. A user may choose a test tolerance.
    if t is not None and t!=29: result='fails_caturdashi'
    elif ordering=='before': result='moon_before_sunrise'
    elif t is None or ordering=='unknown' or ordering=='uncertain': result='insufficient_evidence'
    elif window_minutes is None: result='after_sunrise_tolerance_unspecified'
    elif upper<=window_minutes: result='candidate_under_selected_tolerance'
    elif lower>window_minutes: result='outside_selected_tolerance'
    else: result='uncertain_at_selected_tolerance'
    return {'evidence_kind':kind,'delay_minutes':delay,'delay_interval_minutes':[lower,upper],
        'ordering':ordering,'result':result,'selected_tolerance_minutes':window_minutes,
        'direct_observation':kind=='direct_observation','historical_rule_confirmed':False,
        'core_modified':False}
