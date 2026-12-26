"""Conservatively merge public bibliographic metadata from the author's Google Sites.
No Google credentials, no deletions, no submitted manuscripts imported automatically.
"""
import argparse
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = "https://sites.google.com/site/trandinhhieu1989/publication"
ROOT = Path(__file__).resolve().parent
DOI = re.compile(r'10\.\d{4,9}/[-._;()/:A-Z0-9]+', re.I)
YEAR = re.compile(r'\b(?:19|20)\d{2}\b')
UNPUBLISHED = re.compile(r'\b(submitted|under review|in preparation|in revision)\b', re.I)
ACCEPTED = re.compile(r'\b(?:early\s+accept(?:ed)?|accepted|in press)\b', re.I)
QUOTED = re.compile(r'(?:``|["“]|\x27\x27)(.+?)(?:["”]|\x27\x27)', re.S)

def clean(text):
    return ' '.join(text.replace('|', '/').split())

def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if c.isalnum())

class Lists(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.rows = []
        self.buf = None
    def handle_starttag(self, tag, attrs):
        if tag == 'ol':
            if self.depth == 0:
                self.rows.append([])
            self.depth += 1
        if tag == 'li' and self.depth == 1:
            self.buf = []
    def handle_data(self, data):
        if self.buf is not None:
            self.buf.append(data)
    def handle_endtag(self, tag):
        if tag == 'li' and self.buf is not None:
            self.rows[-1].append(clean(''.join(self.buf)))
            self.buf = None
        if tag == 'ol' and self.depth:
            self.depth -= 1

def parse(raw):
    p = Lists(); p.feed(raw)
    # The current Google Sites page has two numbered lists: journals and conferences.
    # Fail closed if its layout changes rather than deploying an incomplete list.
    groups = [g for g in p.rows if len(g) >= 5]
    if len(groups) != 2 or len(groups[0]) < 20 or len(groups[1]) < 15:
        raise ValueError('Google Sites publication layout changed; existing deployment is retained.')
    return zip(('journal', 'conference'), groups)

def merge(raw, records):
    result = [r[:] for r in records]
    for kind, citations in parse(raw):
        for citation in citations:
            if UNPUBLISHED.search(citation):
                continue
            doi_match = DOI.search(citation)
            doi = doi_match.group().rstrip('.,;)') if doi_match else ''
            match = QUOTED.search(citation)
            title = clean(match.group(1)).strip(' ,.;') if match else ''
            normalized = norm(citation)
            known = [r for r in result if (doi and r[7].lower() == doi.lower()) or
                     (title and norm(r[4]) == norm(title)) or
                     (len(norm(r[4])) >= 35 and norm(r[4]) in normalized)]
            status = 'accepted' if ACCEPTED.search(citation) else 'published'
            if len(known) == 1:
                r = known[0]
                if doi and not r[7]:
                    r[7] = doi
                if doi and status == 'published':
                    r[3] = 'published'
                continue
            if known or not title or not match or len(title) < 15:
                continue
            authors = citation[:match.start()].strip(' ,.;')
            rest = citation[match.end():].strip(' ,.;')
            years = YEAR.findall(rest)
            # Do not infer publication from a bare title or submitted work.
            if not authors or not years or not (doi or ACCEPTED.search(rest) or re.search(r'\b(?:pp?|vol)\.', rest, re.I)):
                continue
            venue = ACCEPTED.sub('', re.split(r'\b(?:vol\.|pp?\.|doi\s*:|10\.\d{4,9}/)', rest, maxsplit=1, flags=re.I)[0]).strip(' ,.;')
            if not venue:
                continue
            result.append([years[0], kind, 'no', status, title, authors, venue, doi])
    return sorted(result, key=lambda r: int(r[0]), reverse=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, help='Use a saved HTML file for testing')
    args = parser.parse_args()
    if args.html:
        raw = args.html.read_text(encoding='utf-8')
    else:
        with urlopen(Request(SOURCE, headers={'User-Agent':'DinhHieuTran-PublicationSync/1.0'}), timeout=30) as response:
            if not response.geturl().startswith('https://sites.google.com/'):
                raise ValueError('Unexpected source redirect')
            raw = response.read(3_000_000).decode('utf-8')
    path = ROOT/'publications.tsv'
    original = [line.split('|') for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    if any(len(r) != 8 for r in original):
        raise ValueError('Invalid local publication file')
    updated = merge(raw, original)
    path.write_text(''.join('|'.join(r)+'\n' for r in updated), encoding='utf-8')
    print(f'Google Sites sync: {len(original)} → {len(updated)} records; {sum(a!=b for a,b in zip(original,updated))} rows changed or reordered.')

if __name__ == '__main__':
    main()
