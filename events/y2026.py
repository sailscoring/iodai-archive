"""2026 IODAI events.

Each dict is one Sail Scoring series (one group sharing a finish line). `out` is
the file slug and the stable key the deterministic ids derive from — never
rename it once a series has been imported (the seriesId would change). `sources`
files are paths under `sources/`. See README.md for the per-event process and
the year×event status tracker.

Coverage: Sprint Series, Ulsters (SLYC), Munsters (WHSC), Leinsters (HYC),
Nationals (RCYC), Connachts (GBSC) and National Training Week (LRYC), plus the
Irish Sailing Youth Nationals (an Irish Sailing event, not IODAI-run, whose
Optimist results IODAI republishes — kept here as found).

IODAI scored all of 2026 in Sailwave, so — like every earlier year — 2026 is
ingested as published (ADR-010); see `emit_as_published_config.py`. The Sprint
Series carries an `as_published` fleet list because its published pages don't
map one-to-one onto the reconstruction's sources (see its entry).
"""
from .helpers import (two_per_day, main_fleet, solo, combined,
                      IODAI, WHSC, SLYC, BYC, HYC, RCYC, GBSC, LRYC)

L = '2026/leinsters/'
N = '2026/nationals/'
C = '2026/connachts/'
T = '2026/ntw/'

SERIES = [
    # --- Sprint Series (NYC → MYC → MBSC), 12 races, Senior + Junior ----------
    # Published combined-fleet (all boats scored together). The reconstruction
    # re-scores Senior and Junior as separate fleets (as 2025 was scored); the
    # as-published ingest shows the pages as IODAI published them (below).
    dict(
        out='iodai-sprint-series-2026', event_url='https://iodai.com/iodai-sprint-series-2026/',
        name='IODAI Sprint Series 2026',
        venue='NYC / MYC / MBSC', start='2026-02-07', end='2026-03-28',
        **IODAI,
        subdivision=True, boat_class=False, primary='helm',
        discards=[(4, 1), (8, 2), (12, 3)],
        nslots=12,
        validate_combined=True,  # 2026 publishes ONE combined-fleet page
        sources=[dict(file='2026/sprint-series/2026Sprint SeriesOverall.htm',
                      fleet_from_col=True, slot0=0)],
        fleet_order=['Senior', 'Junior'],
        date=lambda i: (['2026-02-07'] * 4 + ['2026-03-07'] * 4 + ['2026-03-28'] * 4)[i],
        # As published: the event page links the combined Overall standing and
        # Seniors / Juniors pages, which are filtered views of that one scoring
        # (the Juniors' "1st" carries combined points). The Overall standing is
        # the scoring pool, so it is structural and the two views are carried
        # display-only (app ADR-010 §6b) — every table IODAI linked, each
        # sailor one competitor with one place.
        as_published=[
            dict(file='2026/sprint-series/2026Sprint SeriesOverall.htm', fleet='Overall'),
            dict(file='2026/sprint-series/2026Sprint SeriesOverallSM.htm', fleet='Senior',
                 display_only=True),
            dict(file='2026/sprint-series/2026Sprint SeriesOverallJM.htm', fleet='Junior',
                 display_only=True),
        ],
    ),

    # --- Ulsters @ Strangford Lough YC (17–18 May) — 3 series -----------------
    dict(
        out='iodai-ulsters-2026-main-fleet', event_url='https://iodai.com/2026-ulster-championships/',
        name='IODAI Ulsters 2026 — Main Fleet',
        venue='Strangford Lough Yacht Club', start='2026-05-17', end='2026-05-18',
        **SLYC, **IODAI,
        subdivision=True, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/ulsters/2026ULSTERSSLYCSM.htm', fleet='Senior', slot0=0),
                 dict(file='2026/ulsters/2026ULSTERSSLYCJM.htm', fleet='Junior', slot0=0)],
        fleet_order=['Senior', 'Junior'],
        date=lambda i: two_per_day(i, ['2026-05-17', '2026-05-18', '2026-05-18']),
    ),
    dict(
        out='iodai-ulsters-2026-regatta-racing', event_url='https://iodai.com/2026-ulster-championships/',
        name='IODAI Ulsters 2026 — Regatta Racing',
        venue='Strangford Lough Yacht Club', start='2026-05-17', end='2026-05-18',
        **SLYC, **IODAI,
        subdivision=False, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/ulsters/2026ULSTERSRR.htm', fleet='Regatta Racing', slot0=0)],
        fleet_order=['Regatta Racing'],
        date=lambda i: two_per_day(i, ['2026-05-17', '2026-05-18', '2026-05-18']),
    ),
    dict(
        out='iodai-ulsters-2026-regatta-coached', event_url='https://iodai.com/2026-ulster-championships/',
        name='IODAI Ulsters 2026 — Regatta Coached',
        venue='Strangford Lough Yacht Club', start='2026-05-17', end='2026-05-18',
        **SLYC, **IODAI,
        subdivision=False, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/ulsters/2026ULSTERSRC.htm', fleet='Regatta Coached', slot0=0)],
        fleet_order=['Regatta Coached'],
        date=lambda i: two_per_day(i, ['2026-05-17', '2026-05-18', '2026-05-18']),
    ),

    # --- Munsters @ Waterford Harbour SC (13–14 June) — 3 series --------------
    dict(
        out='iodai-munsters-2026-main-fleet', event_url='https://iodai.com/2026-munster-championships/',
        name='IODAI Munsters 2026 — Main Fleet',
        venue='Waterford Harbour Sailing Club', start='2026-06-13', end='2026-06-14',
        **WHSC, **IODAI,
        subdivision=True, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/munsters/2026MUNSTERSWHSCSM.htm', fleet='Senior', slot0=0),
                 dict(file='2026/munsters/2026MUNSTERSWHSCJM.htm', fleet='Junior', slot0=0)],
        fleet_order=['Senior', 'Junior'],
        date=lambda i: two_per_day(i, ['2026-06-13', '2026-06-14']),
    ),
    dict(
        out='iodai-munsters-2026-regatta-racing', event_url='https://iodai.com/2026-munster-championships/',
        name='IODAI Munsters 2026 — Regatta Racing',
        venue='Waterford Harbour Sailing Club', start='2026-06-13', end='2026-06-14',
        **WHSC, **IODAI,
        subdivision=False, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/munsters/2026MunstersWHSCRR.htm', fleet='Regatta Racing', slot0=0)],
        fleet_order=['Regatta Racing'],
        date=lambda i: two_per_day(i, ['2026-06-13', '2026-06-14']),
    ),
    dict(
        out='iodai-munsters-2026-regatta-coached', event_url='https://iodai.com/2026-munster-championships/',
        name='IODAI Munsters 2026 — Regatta Coached',
        venue='Waterford Harbour Sailing Club', start='2026-06-13', end='2026-06-14',
        **WHSC, **IODAI,
        subdivision=False, boat_class=False, primary='helm',
        discards=[(4, 1)],
        nslots=8,
        sources=[dict(file='2026/munsters/2026MunstersWHSCRC.htm', fleet='Regatta Coached', slot0=0)],
        fleet_order=['Regatta Coached'],
        date=lambda i: two_per_day(i, ['2026-06-13', '2026-06-14']),
    ),

    # --- Irish Sailing Youth Nationals @ Ballyholme YC (Optimist) ------------
    # Not IODAI-run; included because IODAI republishes its Optimist results and
    # the same sailors appear, which the cross-series identity work will want.
    dict(
        out='irish-sailing-youth-nationals-2026-optimist', event_url='https://iodai.com/2026-irish-sailing-youth-national-championships/',
        name='Irish Sailing Youth Nationals 2026 (Optimist)',
        venue='Ballyholme Yacht Club', start='2026-04-11', end='2026-04-13',
        **BYC, **IODAI,
        subdivision=False, boat_class=True, primary='helm',
        discards=[(4, 1)],
        nslots=6,
        sources=[dict(file='2026/youth-nationals/YNBYC2026.htm', fleet='Optimist', slot0=0)],
        fleet_order=['Optimist'],
        date=lambda i: two_per_day(i, ['2026-04-11', '2026-04-12', '2026-04-13']),
    ),

    # --- Leinsters @ Howth YC (18–19 July) — 3 series -------------------------
    # Main fleets R1 on the 18th, R2–R4 on the 19th; the regatta fleets raced
    # the 19th only (their series still span the event window, as every year's
    # regatta series do).
    main_fleet('iodai-leinsters-2026-main-fleet', 'IODAI Leinsters 2026 — Main Fleet',
               'Howth Yacht Club', ['2026-07-18', '2026-07-19'], nslots=4,
               senior=L + '2026LEINSTERSHYCSM.htm', junior=L + '2026LEINSTERSHYCJM.htm',
               **HYC, event_url='https://iodai.com/2026-leinster-championships/'),
    dict(solo('iodai-leinsters-2026-regatta-racing', 'IODAI Leinsters 2026 — Regatta Racing',
              'Howth Yacht Club', ['2026-07-18', '2026-07-19'], nslots=4,
              file=L + '2026LeinstersHYCRR.htm', fleet='Regatta Racing',
              **HYC, event_url='https://iodai.com/2026-leinster-championships/'),
         date=lambda i: '2026-07-19'),
    dict(solo('iodai-leinsters-2026-regatta-coached', 'IODAI Leinsters 2026 — Regatta Coached',
              'Howth Yacht Club', ['2026-07-18', '2026-07-19'], nslots=4,
              file=L + '2026LeinstersHYCRC.htm', fleet='Regatta Coached',
              **HYC, event_url='https://iodai.com/2026-leinster-championships/'),
         date=lambda i: '2026-07-19'),

    # --- Nationals @ Royal Cork YC (13–16 Aug) — 3 series ---------------------
    # Senior 10 races, Junior 9, Regatta Racing 10, Regatta Coached 11; every
    # fleet took a second discard (parentheses on the published pages).
    main_fleet('iodai-nationals-2026-main-fleet', 'IODAI Nationals 2026 — Main Fleet',
               'Royal Cork Yacht Club',
               ['2026-08-13', '2026-08-14', '2026-08-15', '2026-08-16'], nslots=10,
               senior=N + '2026NationalsRCYCSM.htm', junior=N + '2026NationalsRCYCJM.htm',
               discards=[(4, 1), (9, 2)],
               **RCYC, event_url='https://iodai.com/2026-irish-optimist-national-championships/'),
    solo('iodai-nationals-2026-regatta-racing', 'IODAI Nationals 2026 — Regatta Racing',
         'Royal Cork Yacht Club',
         ['2026-08-13', '2026-08-14', '2026-08-15', '2026-08-16'], nslots=10,
         file=N + '2026NationalsRCYCRR.htm', fleet='Regatta Racing',
         discards=[(4, 1), (9, 2)],
         **RCYC, event_url='https://iodai.com/2026-irish-optimist-national-championships/'),
    solo('iodai-nationals-2026-regatta-coached', 'IODAI Nationals 2026 — Regatta Coached',
         'Royal Cork Yacht Club',
         ['2026-08-13', '2026-08-14', '2026-08-15', '2026-08-16'], nslots=11,
         file=N + '2026NationalsRCYCRC.htm', fleet='Regatta Coached',
         discards=[(4, 1), (9, 2)],
         **RCYC, event_url='https://iodai.com/2026-irish-optimist-national-championships/'),

    # --- Connachts @ Galway Bay SC (12–13 Sept) — 3 series --------------------
    # Main fleets sailed all six races on the 12th (race headers); the regatta
    # pages carry no race dates. Suspects (Senior): 1698 and 1649 carry ZFP
    # cells (18.1, 12.1) the race tables give no finish place for; under
    # ZFP's 20%-of-37 (7.4) rule each would need a fractional place, so the
    # published nett can't be reproduced.
    main_fleet('iodai-connachts-2026-main-fleet', 'IODAI Connachts 2026 — Main Fleet',
               'Galway Bay Sailing Club', ['2026-09-12', '2026-09-13'], nslots=6,
               senior=C + '2026ConnachtsGBSCSM.htm', junior=C + '2026ConnachtsGBSCJM.htm',
               suspect=['1698', '1649'], **GBSC, event_url='https://iodai.com/2026-connacht-championships/'),
    solo('iodai-connachts-2026-regatta-racing', 'IODAI Connachts 2026 — Regatta Racing',
         'Galway Bay Sailing Club', ['2026-09-12', '2026-09-13'], nslots=4,
         file=C + '2026ConnachtsGBSCRR.htm', fleet='Regatta Racing',
         **GBSC, event_url='https://iodai.com/2026-connacht-championships/'),
    solo('iodai-connachts-2026-regatta-coached', 'IODAI Connachts 2026 — Regatta Coached',
         'Galway Bay Sailing Club', ['2026-09-12', '2026-09-13'], nslots=5,
         file=C + '2026ConnachtsGBSCRC.htm', fleet='Regatta Coached',
         **GBSC, event_url='https://iodai.com/2026-connacht-championships/'),

    # --- National Training Week @ Lough Ree YC (31 Oct) -----------------------
    # One combined Halloween-regatta start (the HALLOWEEN page, 76 entries =
    # Senior 16 + Junior 60); the Halloween Cup and Crosbie Cup are prizes
    # decided within it. The SM / JM / CROSBIE pages are views of the same
    # races and are skipped as duplicates, as in 2021–2025 (README "National
    # Training Week"). No Regatta Coached page was published.
    combined('iodai-ntw-2026-halloween-regatta',
             'IODAI National Training Week 2026 — Halloween Regatta & Crosbie Cup',
             'Lough Ree Yacht Club', ['2026-10-31'], nslots=4,
             files=[T + 'NTW2026LRYCHALLOWEEN.htm'], fleet='Combined',
             **LRYC, event_url='https://iodai.com/ntw-2026-halloween-regatta-crosbie-cup/'),
    solo('iodai-ntw-2026-regatta-racing',
         'IODAI National Training Week 2026 — Regatta Racing',
         'Lough Ree Yacht Club', ['2026-10-31'], nslots=4,
         file=T + 'NTW2026LRYCRR.htm', fleet='Regatta Racing',
         **LRYC, event_url='https://iodai.com/ntw-2026-halloween-regatta-crosbie-cup/'),
]
