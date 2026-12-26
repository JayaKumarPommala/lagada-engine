# Lagadha pattern registry v1.0

Canonical machine-readable companion: [pattern_registry.json](data/pattern_registry.json).

42 entries: 32 Lagadha families and 10 provisional epic constraints. IDs preserved from the prior audit. Not an exhaustive catalogue; mathematical agreement does not settle philology. Baseline: `6dd9e2d2e6c4aa25a3e450e32a84dc1c5be7b50f`.

## Arithmetic

### P01 — Four month systems

- Formula: `60 : 61 : 62 : 67`
- Domain: N = months per yuga
- Units: month counts
- Source: Y31; Sastry–Sarma pp.41–42
- Implementation: src/lagadha_rules.py:yuga_constants
- Status: interpreted
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Month types differ; emendation-dependent.
- [Atlas evidence](index.html#rule-15)

### P02 — Dual correction ratio

- Formula: `1860−1830=30; 1860−1800=60; 30:60=1:2`
- Domain: Y = nonnegative whole solar years
- Units: counts; surplus tithis
- Source: Y37; derived from mean constants
- Implementation: docs/data/correction_patterns.csv
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Excess labels and proportional surplus use different baselines; neither adds civil days.
- [Atlas evidence](index.html#correction-patterns)

### P03 — Nominal parvan correction

- Formula: `P/2`
- Domain: P = nominal parvan count
- Units: tithis
- Source: R23/Y41; Sastry p.65
- Implementation: src/lagadha_rules.py:rtusesa_half_tithi
- Status: interpreted
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Nominal count, not elapsed actual parvans or inserted time.
- [Atlas evidence](index.html#rule-38)

### P07 — Thirteen-year surplus

- Formula: `156=5×30+6 tithis; 6 tithis=12 half-tithis`
- Domain: Y=13
- Units: mean lunation-equivalents; tithis
- Source: Y37 and R23/Y41 context; derived
- Implementation: docs/data/correction_patterns.csv
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Not proof of actual complete extra months or meaning of kṣapāḥ.
- [Atlas evidence](index.html#pattern-ledger)

### P09 — Civil–lunar invariant

- Formula: `61 civil days=62 mean tithis`
- Domain: integer ṛtu spans or exact proportional time
- Units: civil days; tithis
- Source: Y31 interpreted month counts; mean constants
- Implementation: src/lagadha.py:state
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Equality is elapsed duration under schematic rates.
- [Atlas evidence](index.html#core)

### P26 — Sidereal decomposition

- Formula: `d/3+d/183=124d/366`
- Domain: d elapsed civil days
- Units: rotation parts
- Source: R12/Y27 context
- Implementation: src/lagadha_rules.py:sidereal_rounding_audit
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Continuous identity; integer rounding lane distinct.
- [Atlas evidence](index.html#completion)

## Modular

### P04 — Five-year residual recurrence

- Formula: `M=floor(12Y/30); R=12Y mod 30; H=2R; H=12 iff Y mod 5=3`
- Domain: Y = nonnegative whole solar years
- Units: month-equivalents; tithis; half-tithis
- Source: Derived from P02
- Implementation: docs/data/correction_patterns.csv
- Status: exact_model
- Recurrence: 5 solar years (residual)
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: M rises by 2 every five years. M=5 and H=12 select Y=13 only within model.
- [Atlas evidence](index.html#pattern-cycle)

### P13 — Parvan ending fraction

- Formula: `A=94P mod 124`
- Domain: P elapsed integer parvans
- Units: bhāgas of civil day
- Source: Parvan ending calculation
- Implementation: src/lagadha_rules.py:parvan_end
- Status: exact_model
- Recurrence: 62 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Residues even; cycle 62 parvans.
- [Atlas evidence](index.html#rule-inventory)

### P14 — Solar bhāṃśa

- Formula: `S=11P mod 124`
- Domain: P elapsed integer parvans
- Units: sector parts
- Source: Bhāṃśa rule
- Implementation: src/lagadha_rules.py:bhamsa
- Status: exact_model
- Recurrence: 124 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Fractional sector coordinate, not absolute longitude.
- [Atlas evidence](index.html#rule-inventory)

### P15 — Lunar bhāṃśa

- Formula: `L=73P mod 124`
- Domain: P elapsed integer parvans
- Units: sector parts
- Source: Bhāṃśa rule
- Implementation: src/lagadha_rules.py:bhamsa
- Status: exact_model
- Recurrence: 124 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Fractional sector coordinate.
- [Atlas evidence](index.html#rule-inventory)

### P17 — Jāvādi reversible permutation

- Formula: `j=5i mod 27; i=11j mod 27`
- Domain: i,j normalized 0–26
- Units: nakṣatra index
- Source: R14/Y18; normalized derived inverse
- Implementation: src/lagadha_rules.py:javadi
- Status: exact_model
- Recurrence: 27 steps
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Actual API uses starting offset; gcd(5,27)=1.
- [Atlas evidence](index.html#javadi-visuva)

### P18 — Navaka rising coordinate

- Formula: `r=−25P mod 124`
- Domain: P elapsed integer parvans
- Units: rising parts
- Source: Navaka reconstruction
- Implementation: src/lagadha_rules.py:navaka
- Status: exact_model
- Recurrence: 124 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Schematic lagna, not physical ascendant.
- [Atlas evidence](index.html#completion)

### P19 — Tithi ending fraction

- Formula: `(94P−2t) mod 124`
- Domain: P integer; t=0…14 offset
- Units: civil day parts
- Source: Tithi timing computation
- Implementation: src/lagadha_rules.py:tithi_end_parts
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Use elapsed boundary convention.
- [Atlas evidence](index.html#rule-inventory)

### P20 — Seasonal remainder

- Formula: `−15P mod 62`
- Domain: P elapsed integer parvans
- Units: tithis
- Source: R23/Y41 interpreted shortcut normalized
- Implementation: src/lagadha_rules.py:seasonal_remainder
- Status: exact_model
- Recurrence: 62 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Modulo normalization needed; zero denotes exact boundary.
- [Atlas evidence](index.html#rule-38)

## Binary

### P05 — Doubled denominator and zero offset

- Formula: `N<<1=2N; U=61/(2N); Δ=6(N−61)/N`
- Domain: N positive; historical set 60,61,62,67
- Units: civil days; integer denominator
- Source: Derived from Y31 counts
- Implementation: docs/data/cross_reckoning_patterns.csv
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Fixed one-fifth-month lane only; modern shift representation.
- [Atlas evidence](index.html#pattern-binary)

### P16 — Parvan parity offset

- Formula: `L=(S+62(P&1)) mod 124`
- Domain: P elapsed integer parvans
- Units: sector parts; bit
- Source: Derived from P14–P15
- Implementation: src/lagadha_rules.py:bhamsa
- Status: exact_model
- Recurrence: 2 parvans (offset)
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: 62 is half a sector-part register, not 180° longitude; bit is modern.
- [Atlas evidence](index.html#pattern-binary)

## Metrology

### P06 — Fixed-count and fixed-duration conversion

- Formula: `L=1830/N; fixed-count duration=732Y/N; fixed duration=366Y/31; converted count=YN/155`
- Domain: Y nonnegative integer; N positive
- Units: civil days; month-equivalents
- Source: Derived from P01/P02
- Implementation: docs/data/cross_reckoning_patterns.csv
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Reinterpreting count changes duration; conversion preserves duration.
- [Atlas evidence](index.html#pattern-cross-reckoning)

### P11 — Nominal solar-day scale

- Formula: `1800 nominal solar days=1830 civil days; 1 nominal day=61/60 civil day`
- Domain: one yuga
- Units: distinct day units
- Source: Y37 interpretation
- Implementation: src/lagadha_rules.py:UNITS
- Status: interpreted
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Do not equate nominal solar days with tithis or civil days.
- [Atlas evidence](index.html#rule-37)

### P27 — Kalā–bhāga conversion

- Formula: `1 bhāga=603/124 kalās; 1 day=603 kalās=124 bhāgas`
- Domain: same civil-day duration
- Units: time subdivisions
- Source: Y14; metrology
- Implementation: src/lagadha_rules.py:UNITS
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Do not confuse day parts with sector parts.
- [Atlas evidence](index.html#rule-inventory)

### MB-P07 — Amānta–Pūrṇimānta naming

- Formula: `Two month-label conventions; no universal offset asserted`
- Domain: month/pakṣa and naming policy
- Units: calendar labels
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Keep physical event unchanged; convention explicit.
- [Atlas evidence](index.html#exile)

## Temporal

### P22 — Viṣuva recurrence

- Formula: `T=93(2n−1); D=183(2n−1)/2`
- Domain: n=1…10
- Units: elapsed tithis; civil days
- Source: R31/R33/Y23
- Implementation: src/lagadha_rules.py:visuva
- Status: exact_model
- Recurrence: not assigned
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Ideal equinoxes, ending tithi not current label.
- [Atlas evidence](index.html#javadi-visuva)

### P29 — Four-yuga exile experiment

- Formula: `13×366=4758; alternative 4764; window 7320`
- Domain: integer start with interval contained
- Units: civil days
- Source: Virāṭaparvan context; experimental model
- Implementation: src/lagadha.py:scan
- Status: experimental
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Starts and whole-month containment distinct; no historical dating claim.
- [Atlas evidence](index.html#exile)

### MB-P01 — Balarāma travel interval

- Formula: `Puṣya → 42 civil days → Śravaṇa`
- Domain: provisional textual endpoints
- Units: days; nakṣatra
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Verify primary reading, counting and interval independently.
- [Atlas evidence](index.html#exile)

### MB-P02 — War sequence

- Formula: `18-day state chain`
- Domain: provisional sequence
- Units: days; event ordering
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Not a validated absolute chronology.
- [Atlas evidence](index.html#exile)

### MB-P03 — Bhīṣma interval alternatives

- Formula: `58 / 52 / 42`
- Domain: competing chronology lanes
- Units: days; endpoints unresolved
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Do not equate alternative counts without endpoint audit.
- [Atlas evidence](index.html#exile)

### MB-P04 — Peace-mission sequence

- Formula: `Revatī → Bharaṇī → Kṛttikā → Puṣya → Uttara Phalgunī → Jyeṣṭhā`
- Domain: provisional ordered labels
- Units: nakṣatra; ordering
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Recheck each event and primary witness.
- [Atlas evidence](index.html#exile)

### MB-P05 — War-to-later lunar anomaly

- Formula: `36-year separation hypothesis`
- Domain: provisional event pair
- Units: years
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: External physical astronomy needed for actual anomaly.
- [Atlas evidence](index.html#exile)

### MB-P06 — Aśvamedha temporal chain

- Formula: `Caitra Pūrṇimā → Māgha Śukla Dvādaśī → Caitra Pūrṇimā`
- Domain: provisional sequence
- Units: month and tithi labels
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Verify calendar naming and chronology.
- [Atlas evidence](index.html#exile)

### MB-P08 — Sunrise versus intraday transition

- Formula: `Sampled label ≠ continuous entry event`
- Domain: time and sampling policy
- Units: day; nakṣatra label
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Exact boundary convention required.
- [Atlas evidence](index.html#exile)

### MB-P10 — Forest and incognito years

- Formula: `12+1=13 years`
- Domain: schematic year assumption
- Units: years; intervals
- Source: Mahābhārata exile research; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: Actual intercalation schedule and textual interpretation open.
- [Atlas evidence](index.html#exile)

## Symmetry

### P10 — Yuga closure

- Formula: `1830 days=1860 tithis=3720 half-tithis`
- Domain: one yuga
- Units: elapsed duration
- Source: Yuga constants
- Implementation: src/lagadha.py:tests
- Status: exact_model
- Recurrence: 1830 civil days
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Four-yuga extension analytical only.
- [Atlas evidence](index.html#core)

### P21 — Quarter-yuga checkpoints

- Formula: `P=31q; A=62(q&1); B=31(q&3)`
- Domain: q integer 0…4
- Units: parvans; distinct day and sector parts
- Source: Y14; interpreted
- Implementation: src/lagadha_rules.py:quarter_asterism_rule
- Status: exact_model
- Recurrence: 4 quarter indices
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: A and B use different dimensions; masks only for mod 2/4.
- [Atlas evidence](index.html#y14-quarter)

### P23 — Ayana label cycle

- Formula: `(186i mod 30)+1 = 1,7,13,19,25`
- Domain: i integer ayana index
- Units: current tithi label
- Source: Derived mean calendar
- Implementation: src/lagadha_rules.py:special_days
- Status: exact_model
- Recurrence: 5 ayanas
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Period five ayanas for label alone.
- [Atlas evidence](index.html#kalacakra)

### P24 — Season label recurrence

- Formula: `(62i mod 30)+1`
- Domain: i integer solar ṛtu index
- Units: current tithi label
- Source: Y11 interpretation; derived
- Implementation: src/lagadha_rules.py:seasonal_y11
- Status: exact_model
- Recurrence: 15 ṛtus
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Period 15 seasons for label alone.
- [Atlas evidence](index.html#kalacakra)

### P25 — Daylight reflection

- Formula: `L=12+2min(x,366−x)/61; night=30−L`
- Domain: x=d mod 366
- Units: muhūrtas
- Source: R22/Y40
- Implementation: src/lagadha_rules.py:daylight
- Status: exact_model
- Recurrence: 366 civil days
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Schematic linear model, not modern local insolation.
- [Atlas evidence](index.html#kalacakra)

## Textual

### P08 — Ādiparvan numerical correspondence

- Formula: `360:720 = 6:12 = 1:2`
- Domain: CE 1.3.63–65 research reading
- Units: counts; units require interpretation
- Source: Mahābhārata Ādiparvan research notes
- Implementation: none
- Status: open_philology
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Numerical ratio does not establish semantic equivalence.
- [Atlas evidence](index.html#exile)

### MB-P09 — Night fraction versus muhūrta

- Formula: `Competing metrological interpretations`
- Domain: primary wording unresolved
- Units: night fraction; time
- Source: Workspace Krishna session dossier; prior audit
- Implementation: none
- Status: provisional_epic
- Recurrence: not assigned
- Verification: Previously catalogued; primary witness not revalidated
- Limitations: No automatic night-to-fixed-muhūrta equivalence.
- [Atlas evidence](index.html#exile)

## Diagnostics

### P12 — Omission and repetition

- Formula: `T=floor(62d/61); M=floor(603d/610); 30 omitted labels and 21 repeats per yuga`
- Domain: d integer sunrise index
- Units: labels; transitions
- Source: Derived ideal mean motion
- Implementation: src/lagadha.py:anomalies
- Status: exact_model
- Recurrence: 61-day omission; 610-day lunar transition-count blocks
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: No removed days; epoch-dependent phase. Repeat means no new lunar sector transition.
- [Atlas evidence](index.html#audit)

### P28 — Ritual quarter-day parity

- Formula: `94P mod 124 even; <31 gives 16 cases per 62 parvans, 32 per yuga`
- Domain: P=1…124
- Units: ritual predicate; day parts
- Source: Y12 interpretation
- Implementation: src/lagadha_rules.py:ritual_parvan
- Status: exact_model
- Recurrence: 62 parvans
- Verification: Derived identity; existing engine tests or arithmetic audit; registry regression added
- Limitations: Not sunrise omission; equality 31 unattainable in model.
- [Atlas evidence](index.html#completion)

### P30 — Optional unreckoned day

- Formula: `1830 reckoned / 1831 external days per cycle`
- Domain: optional clock hypothesis
- Units: civil days
- Source: Sastry p.67 note 4
- Implementation: src/lagadha_rules.py:corrected_clock
- Status: editorial_hypothesis
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Not mandatory original rule; phase gap explicit.
- [Atlas evidence](index.html#drift)

### P31 — Mnemonic divergence

- Formula: `1497 matches; 363 differing out of 1860 states`
- Domain: P=0…123; t=0…14
- Units: comparison counts
- Source: Y20; daily bhādānakalā audit
- Implementation: src/lagadha_rules.py:audit_data
- Status: model_diagnostic
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Exact and mnemonic lanes remain separate.
- [Atlas evidence](index.html#completion)

### P32 — Bidirectional phase anchors

- Formula: `e=(e0+744Δd/61) mod 360`
- Domain: external phase anchor and signed elapsed days
- Units: degrees; civil days
- Source: External astronomy use case
- Implementation: tests/test_world_benchmarks.py
- Status: external_benchmark
- Recurrence: not assigned
- Verification: Evidence status retained; not upgraded by registry publication
- Limitations: Not a true ephemeris; different anchors yield different results.
- [Atlas evidence](index.html#world-use-cases)

