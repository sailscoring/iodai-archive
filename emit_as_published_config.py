"""Emit `as-published.config.json` from the event definitions (ADR-010,
sailscoring#283) — the input to the app repo's `pnpm archive-generate`.

The event modules under `events/` already encode the whole mapping — which
capture files compose which series, names, venues, dates, logos — so this is
a dump, not new knowledge. Series ids come from `manifest.json`'s pinned
slug→UUID map (the ids already live in the production workspace, so the
as-published ingest updates those series in place via `--convert`).

Scope: **2026 and earlier** — every season IODAI scored in Sailwave. Series
from CUTOFF_YEAR on are expected to be scored in-app (full-fidelity, per the
ADR) and are never ingested here. 2026 was full-fidelity until November 2026
(reconstructed and imported while the season ran); its eight live series are
converted in place by one `as-published push --convert` — see README.

    python3 emit_as_published_config.py
"""

import glob
import importlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CUTOFF_YEAR = 2027  # exclusive: series from this year on are full-fidelity

# Known series-kind suffixes on the archive slugs; stripping one yields the
# event's shared published slug (three series publish into one event page).
KIND_SUFFIXES = ('-main-fleet', '-regatta-racing', '-regatta-coached', '-regatta')

# Event-folder display labels (app ADR-011), pinned where title-casing the
# URL segment would mangle or truncate the event's name. Segments absent here
# derive correctly ('leinsters' -> 'Leinsters', 'sprint-series' ->
# 'Sprint Series') and need no pin. Every series sharing an event folder
# emits the same label — pins are re-asserted last-writer-wins per ingest.
EVENT_LABELS = {
    'ntw': 'National Training Week',
    'trials': 'Optimist Trials',
    'youth-nationals': 'Irish Sailing Youth Nationals',
}

# Category = the event family, IODAI's natural grouping that persists across
# years: it feeds the public picker's cross-season filter ("every Munsters")
# and the in-app filing of the archived corpus. Trials covers both the IODAI
# Optimist Trials and the Irish Sailing Youth Nationals that took over the
# team-selection role.
EVENT_CATEGORIES = {
    'munsters': 'Munsters',
    'ulsters': 'Ulsters',
    'connachts': 'Connachts',
    'leinsters': 'Leinsters',
    'nationals': 'Nationals',
    'ntw': 'NTW',
    'trials': 'Trials',
    'youth-nationals': 'Trials',
    'sprint-series': 'Sprint Series',
}


def kebab(name: str) -> str:
    out = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    return out or 'fleet'


def humanize_segment(segment: str) -> str:
    """The app's derived folder label (humanizeSlug): title-cased words."""
    return ' '.join(w[:1].upper() + w[1:] for w in segment.split('-') if w)


def published_slug(out: str) -> str:
    for suffix in KIND_SUFFIXES:
        if out.endswith(suffix):
            return out[: -len(suffix)]
    # Full-slug specials: the Sprint Series is its own page; the (non-IODAI)
    # Youth Nationals strips the class qualifier.
    if out.endswith('-optimist'):
        return out[: -len('-optimist')]
    return out


def series_year(s) -> int:
    m = re.search(r'(\d{4})', s.get('start') or '') or re.search(r'-(\d{4})(?:-|$)', s['out'])
    return int(m.group(1)) if m else 0


def fleets_for(s):
    fleets = []
    used = set()
    # `as_published` overrides the reconstruction's sources where the published
    # pages don't map one-to-one onto them (2026 Sprint: one combined standing
    # plus per-fleet views of it). An entry with display_only=True is a second
    # presentation of racing another page already ranks (app ADR-010 §6b): it
    # publishes and renders, but its rows join the structural fleet's
    # competitors and earn no place.
    for src in s.get('as_published') or s['sources']:
        if src.get('fleet_from_col'):
            # One published table carrying a Fleet column (the Sprint Series
            # pages): as published, that's a single page.
            name, sub = 'Overall', 'overall'
        else:
            name = src['fleet']
            sub = kebab(name)
        n = 2
        base = sub
        while sub in used:
            sub = f'{base}-{n}'
            n += 1
        used.add(sub)
        fleets.append({
            'name': name,
            'subPath': sub,
            'file': 'sources/' + src['file'],
            # Carry per-race detail tables wherever the capture published
            # them (2018+ Sailwave exports mostly; older pages have none).
            'includeRaces': True,
            **({'displayOnly': True} if src.get('display_only') else {}),
        })
    return fleets


def main() -> int:
    manifest = json.load(open('manifest.json'))
    slug_to_id = manifest['series']
    try:
        adopted = json.load(open('adopted-series-ids.json'))
    except FileNotFoundError:
        adopted = {}

    # Pinned public slugs + per-fleet sub-paths, dumped from the production
    # workspace's live publications (sailscoring ADR-010: URL stability is
    # data, never derived). Series absent here were never published in prod
    # and keep the derived defaults.
    try:
        pins = json.load(open('published-slugs.json'))
    except FileNotFoundError:
        pins = {}
        print('! published-slugs.json missing — using derived slugs '
              '(fine for a fresh workspace, NOT for the prod migration)',
              file=sys.stderr)

    entries = []
    skipped_current = 0
    for path in sorted(glob.glob('events/y*.py')):
        mod = importlib.import_module('events.' + os.path.basename(path)[:-3])
        for s in mod.SERIES:
            if series_year(s) >= CUTOFF_YEAR:
                skipped_current += 1
                continue
            out = s['out']
            # manifest.json carries the ids of series referenced by the
            # identity manifest; adopted-series-ids.json is the explicit pin
            # file — including ids minted for brand-new archive series that
            # the ingest will create (compile.py --mint-missing).
            sid = slug_to_id.get(out) or adopted.get(out)
            if not sid:
                print(f'  ! {out}: no pinned id (manifest.json / '
                      f'adopted-series-ids.json) — skipped; mint one with '
                      f'compile.py --mint-missing', file=sys.stderr)
                continue
            pin = pins.get(out)
            if not pin:
                # Never published in prod (two coached regatta fleets). Join
                # the event slug its sibling series are pinned to, so the new
                # page lands beside them rather than on a derived slug.
                event = published_slug(out)
                sibling = next(
                    (p for k, p in pins.items()
                     if k != out and published_slug(k) == event),
                    None,
                )
                if sibling:
                    pin = {'slug': sibling['slug'], 'subPaths': {}}
                    print(f"  · {out}: unpublished in prod — joining sibling "
                          f"slug '{sibling['slug']}'", file=sys.stderr)
            fleets = fleets_for(s)
            if pin:
                for fleet in fleets:
                    pinned_sub = pin['subPaths'].get(fleet['name'])
                    if pinned_sub:
                        fleet['subPath'] = pinned_sub
                    else:
                        print(f"  ! {out}: fleet '{fleet['name']}' has no "
                              f"pinned sub-path — keeping derived "
                              f"'{fleet['subPath']}'", file=sys.stderr)
            # Year-grouped publication scheme (July 2026 rework): one shared
            # slug per year, each event's pages at {event}/{fleet} beneath it
            # (/p/iodai/2019/leinsters/senior). The event segment is the old
            # event slug minus its year prefix; the fleet leaf keeps the
            # pinned sub-path, so pages keep their names, just re-rooted.
            event_slug = pin['slug'] if pin else published_slug(out)
            m = re.match(r'^(\d{4})-(.+)$', event_slug)
            if not m:
                print(f'  ! {out}: slug {event_slug!r} has no year prefix — skipped',
                      file=sys.stderr)
                continue
            year_slug, event = m.group(1), m.group(2)
            for fleet in fleets:
                fleet['subPath'] = f"{event}/{fleet['subPath']}"
            entry = {
                'key': out,
                'id': sid,
                'publishedSlug': year_slug,
                'name': s['name'],
                'source': 'sailwave',
                'fleets': fleets,
            }
            # Pin the event folder's display label where derivation would
            # mangle it (app ADR-011). Seasons derive from the year slugs, so
            # no season pin; category is the cross-year event family.
            label = EVENT_LABELS.get(event)
            if label is not None and label != humanize_segment(event):
                entry['folders'] = [{'path': event, 'label': label}]
            family = EVENT_CATEGORIES.get(event)
            if family is not None:
                entry['category'] = family
            if s.get('venue'):
                entry['venue'] = s['venue']
            if s.get('start'):
                entry['startDate'] = s['start']
            if s.get('end'):
                entry['endDate'] = s['end']
            if s.get('event_url'):
                entry['eventUrl'] = s['event_url']
            if s.get('venue_url'):
                entry['venueUrl'] = s['venue_url']
            if s.get('venue_logo'):
                entry['venueLogoUrl'] = s['venue_logo']
            if s.get('event_logo'):
                entry['eventLogoUrl'] = s['event_logo']
            entries.append(entry)

    # Page paths are a per-year namespace shared by every event — a
    # collision would make the ingest reject the corpus.
    seen = set()
    for entry in entries:
        for fleet in entry['fleets']:
            k = (entry['publishedSlug'], fleet['subPath'])
            if k in seen:
                print(f"  ! duplicate page path: /p/iodai/{k[0]}/{k[1]} ({entry['key']})",
                      file=sys.stderr)
                return 1
            seen.add(k)

    config = {
        'version': 1,
        'out': 'as-published',
        'identities': 'manifest.json',
        'series': entries,
    }
    with open('as-published.config.json', 'w') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(f'as-published.config.json: {len(entries)} series '
          f'({skipped_current} series from {CUTOFF_YEAR} on left full-fidelity)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
