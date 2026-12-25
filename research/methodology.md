# Lagadha exact arithmetic research engine

Run `python src/lagadha.py --test --export data` (Python 3.9+, standard library only). `--day 915/62` gives an exact fractional-day state; `--event half_tithi 1` gives the first half-tithi boundary. Epoch is an ideal conjunction at the beginning of Dhanishtha and winter solstice; day 0 is the reference sunrise. No absolute historical epoch is assumed. Year/yuga/month indices are zero-based; tithi labels are one-based. Angles are relative to the epoch, not modern sidereal longitudes. Daily anomalies refer to the transition from the row's sunrise to the next sunrise. The intercalation schedule is the conventional reconstruction after 30 ordinary months, with repeated following month names, not a modern sankranti algorithm.

## Sources and scope
T. S. Kuppanna Sastry, Vedanga Jyotisa (1985), introduction pp. 15–16 and p. 67 note 4 (online indexed excerpts); YVJ 11 and 14 in accessible indexed excerpts; Calendar Reform Committee, History of the Calendar, pp. 224–225. Full edition unavailable in current project mount and online PDF open failed. This is a mathematical implementation of verified constants, not a complete verse-by-verse critical edition. No Van Buitenen or Takao Hayashi used.

## Important distinctions
- 183 days = 186 tithis; 366 days = 372 tithis. The 6/12 differences are tithi counts relative to 180/360, not automatically additional civil days. A half-tithi is 61/124 day; half a civil day is 1/2 day. Twelve half-tithis = 366/62 days, not six days. Twelve half civil days = six days.
- One ordinary lunar year is 10980/31 days; its deficit against the 366-day solar year is 366/31 days. Half-year deficit against six lunations is 183/31 days. Do not add these deficits to an already complete solar year.
- The core has exactly 30 omitted tithis and 21 repeated lunar nakshatras per cycle at the fixed reference sunrise grid. No repeated tithi is possible under constant mean tithi duration. The omission phase depends on the epoch convention.
- Sastry p. 67 note 4 proposes an intercalary day after each cycle to align with observed lunar phase. This is a commentarial interpretation, not a mandatory core rule. Adding one day to the physical clock but resetting the model phase requires an explicit discontinuity; do not silently change all rates.
- Modern mean comparison (illustrative, not ancient ephemeris): 62 x 29.530588 = 1830.896456 days; 5 x 365.2422 = 1826.211 days. Four core cycles drift about -3.586 days against mean lunations and +15.156 days against tropical years. An extra day each yuga reduces lunar drift but worsens solar drift. Neither validates historical practice.

## Exile experiments
Scan integer starting days within [0,7320], with end=start+length <=7320. Count intercalary starts in (start,end] and separately completed extra months (end boundaries in that interval). This is not the number of entire extra months fully contained; use start and end boundaries if needed. CSV includes only rows with exactly five starts. 4758 = 13 x 366; 4764 is an experimental six-civil-day extension, not an established VJ rule. Three strictly internal yuga boundaries means the interval occupies positive lengths in four cycles (unless endpoint conventions change). No date-fitting or planetary claims follow.

## Not implemented / not claimed
Full recension-specific verse algorithms, historical observational reset policy, exact ritual sunrise observation, true Sun/Moon, planets, eclipses, historical epoch, modern month naming and independently attested 20-year supercycle. Half-tithi is implemented as arithmetic subdivision only, not proof of a prescribed correction. Purnimanta naming is not imposed on the original system. Experimental extension remains separate from core.
