"""Build the structured dataset from the plain-text OCR of Miller's
"Ten Thousand Dreams Interpreted" (1901).

    python3 scripts/build.py source/raw-1997-ocr.txt

Writes data/entries.jsonl, data/entries.csv, data/interpretations.jsonl and
data/interpretations.csv. Standard library only.

The OCR file is not part of the published dataset: it carries a distributor's
licence header that this project removes, as that header itself allows.
"""

import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'

# `_Headword_.` (sometimes without the full stop, sometimes with the text
# starting on the same line), optionally followed by a footnote mark `[12]`.
HEAD = re.compile(r'^_([^_]+)_\.?(?:\[(\d+)\])?\s*(.*)$')
# One headword lost its italics in the OCR: `Swimming.[219]`.
BARE_HEAD = re.compile(r"^([A-Z][A-Za-z' -]*)\.\[(\d+)\]\s*$")
FOOTNOTE = re.compile(r'^\[(\d+)\]\s+(.*)$')
LETTER = re.compile(r'^[A-Z]\.\s*$')


def clean(text: str) -> str:
    """Typographic clean-up of the 1990s plain-text conventions."""
    text = re.sub(r'\s+', ' ', text).strip()
    text = text.replace('``', '“').replace("''", '”')
    text = re.sub(r"`", '‘', text)
    text = re.sub(r"(?<=\w)'(?=\w)", '’', text)  # apostrophes inside words
    text = text.replace('--', '—')
    text = re.sub(r'_([^_]+)_', r'\1', text)  # italics markers
    text = re.sub(r'\[\d+\]', '', text)  # footnote marks; the notes are kept separately
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    return text


def slug(headword: str) -> str:
    s = unicodedata.normalize('NFKD', headword).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def body_lines(raw: str) -> list[str]:
    lines = raw.split('\n')
    start = next(i for i, l in enumerate(lines) if l.strip() == "WHAT'S IN A DREAM.")
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == 'INDEX')
    return lines, start + 1, end


def paragraphs(lines: list[str]) -> list[str]:
    out, cur = [], []
    for line in lines:
        if line.strip():
            cur.append(line)
        elif cur:
            out.append(' '.join(cur))
            cur = []
    if cur:
        out.append(' '.join(cur))
    return out


def is_epigraph(par: str) -> bool:
    # A letter heading can share the epigraph's line: `B. ``_God came to…`
    par = re.sub(r'^\s*[A-Z]\.\s+(?=``)', '', par)
    return par.lstrip().startswith('``') and "''--" in par.replace(' ', '')


def parse_entries(raw: str):
    lines, start, end = body_lines(raw)
    entries = []
    cur = None
    note_open = False
    letter = 'A'
    for line in lines[start:end]:
        s = line.rstrip()
        if LETTER.match(s.strip()):
            letter = s.strip()[0]
            if cur:
                cur['stop'] = True  # text after a letter heading is an epigraph
            continue
        m = HEAD.match(s) or BARE_HEAD.match(s)
        if m:
            note_open = False
            rest = m.group(3) if m.re is HEAD else ''
            cur = {'headword': m.group(1).strip(), 'mark': m.group(2), 'letter': None,
                   'lines': [rest] if rest else [], 'notes': [], 'stop': False}
            entries.append(cur)
            continue
        if cur is None or cur['stop']:
            continue
        f = FOOTNOTE.match(s.strip())
        if f:
            cur['notes'].append([f.group(1), f.group(2)])
            note_open = True
            continue
        if note_open and s.strip():
            cur['notes'][-1][1] += ' ' + s.strip()  # a footnote wrapped onto the next line
            continue
        note_open = False
        cur['lines'].append(s)

    out = []
    for e in entries:
        pars = [p for p in paragraphs(e['lines']) if not is_epigraph(p)]
        # a letter's epigraph can still trail the last entry of the previous letter
        pars = [clean(p) for p in pars]
        pars = [p for p in pars if p]
        first = e['headword'][0].upper()
        notes = [clean(t) for n, t in e['notes']]
        see = []
        for note in notes:
            m = re.match(r'^See (.+?)\.?$', note)
            if m and 'similar' not in m.group(1).lower():
                see += [w.strip() for w in re.split(r',| and ', m.group(1)) if w.strip()]
        out.append({
            'headword': clean(e['headword']),
            'letter': first,
            'paragraphs': pars,
            'notes': notes,
            'see_also': see,
        })
    return out


def key(name: str) -> str:
    """Compare headwords without case, spaces, hyphens and apostrophes: `Bag-Pipe` = `Bagpipe`."""
    return re.sub(r'[^a-z]', '', name.lower())


def parse_index(raw: str) -> tuple[dict[str, int], list[tuple[str, int]]]:
    """Headword (lower case) → page of the 1901 edition, from the book's index."""
    lines = raw.split('\n')
    start = next(i for i, l in enumerate(lines) if l.strip() == 'INDEX')
    end = next((i for i in range(start, len(lines)) if lines[i].startswith('End of')), len(lines))
    rows, buf = [], ''
    for l in lines[start + 1:end]:
        if not l.strip() or l.strip() in ('PAGE', 'DREAMS'):
            continue
        buf = (buf + ' ' + l.strip()) if buf else l.strip()
        m = re.search(r'(?:\s?\.)+\s*(\d+(?:-\d+)?)\s*$', buf)
        if m:
            rows.append((buf[:m.start()].strip(), m.group(1)))
            buf = ''
    pages, lines_out = {}, []
    for names, page in rows:
        names = re.sub(r'^[A-Z]\.\s+', '', names)
        if '-' in page:
            continue  # the preface
        lines_out.append((key(names), int(page)))
        for name in re.split(r'[,;]', names):
            name = name.strip().rstrip('.').strip()
            if name:
                pages.setdefault(key(name), int(page))
    return pages, lines_out


def find_page(headword: str, pages: dict[str, int], rows: list[tuple[str, int]]):
    k = key(headword.split(',')[0])
    if k in pages:
        return pages[k]
    # The OCR of the index sometimes drops commas (`Devotion Devil`) or the
    # plural differs (`Kegs`): look for the word inside an index line.
    for variant in (k, k + 's', k.rstrip('s')):
        hits = [page for names, page in rows if variant and variant in names]
        if len(hits) == 1:
            return hits[0]
    return None


def main(src: str) -> None:
    raw = Path(src).read_text(encoding='utf-8', errors='replace').replace('\r\n', '\n')
    entries = parse_entries(raw)
    pages, rows = parse_index(raw)

    ids = {}
    for e in entries:
        base = slug(e['headword']) or 'entry'
        n = ids.get(base, 0) + 1
        ids[base] = n
        e['id'] = base if n == 1 else f'{base}-{n}'
        e['page'] = find_page(e['headword'], pages, rows)

    DATA.mkdir(exist_ok=True)
    fields = ['id', 'headword', 'letter', 'page', 'text', 'paragraph_count', 'see_also', 'notes']
    with open(DATA / 'entries.jsonl', 'w', encoding='utf-8') as fj, \
         open(DATA / 'entries.csv', 'w', encoding='utf-8', newline='') as fc:
        w = csv.DictWriter(fc, fieldnames=fields)
        w.writeheader()
        for e in entries:
            row = {
                'id': e['id'], 'headword': e['headword'], 'letter': e['letter'], 'page': e['page'],
                'text': '\n\n'.join(e['paragraphs']), 'paragraph_count': len(e['paragraphs']),
                'see_also': e['see_also'], 'notes': e['notes'],
            }
            fj.write(json.dumps({**row, 'paragraphs': e['paragraphs']}, ensure_ascii=False) + '\n')
            w.writerow({**row, 'see_also': '; '.join(e['see_also']), 'notes': ' | '.join(e['notes'])})

    ifields = ['id', 'entry_id', 'headword', 'position', 'text']
    total = 0
    with open(DATA / 'interpretations.jsonl', 'w', encoding='utf-8') as fj, \
         open(DATA / 'interpretations.csv', 'w', encoding='utf-8', newline='') as fc:
        w = csv.DictWriter(fc, fieldnames=ifields)
        w.writeheader()
        for e in entries:
            for i, p in enumerate(e['paragraphs'], 1):
                row = {'id': f"{e['id']}#{i}", 'entry_id': e['id'], 'headword': e['headword'],
                       'position': i, 'text': p}
                fj.write(json.dumps(row, ensure_ascii=False) + '\n')
                w.writerow(row)
                total += 1

    with_page = sum(1 for e in entries if e['page'])
    print(f'entries: {len(entries)}  interpretations: {total}  with page: {with_page}  '
          f'with see_also: {sum(1 for e in entries if e["see_also"])}  empty: '
          f'{sum(1 for e in entries if not e["paragraphs"])}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'source' / 'raw-1997-ocr.txt'))
