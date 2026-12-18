"""Documentary screening only. No sequences or experimental instructions."""
import csv
import hashlib
import html
import re
from collections import Counter
from pathlib import Path
from collect import CACHE, ids

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    'H1': ('growth|growth rate','lag|recovery time|resumption|delay','prior|previous|history'),
    'H2': ('trace|memory|inherited|ancestral|history','predict|predicted|prediction|predictive','survival|persistence|continuity|maintenance'),
    'H3': ('regime|prior|history|previous','deficit|loss|cost','later|future|subsequent'),
    'H4': ('intervention|perturbation|manipulation','control|controls|randomized','effect|response|outcome'),
    'H5': ('feedback|hysteresis|bistability','forcing|relaxation|external','time series|trajectory|trajectories'),
    'H6': ('panel|multiple conditions|multiple environments','threshold|coverage','prediction|predictive|predict|validation'),
    'H7': ('recovery|regain|renewal|restoration','loss|lost|deficit','subsequent|future|later'),
}


def mask(text, key):
    return ''.join('1' if re.search(r'\b(?:'+term+r')\b',text,re.I) else '0'
                   for term in RULES[key])


def extract(page):
    parts = re.split(r'<h2>(.*?)</h2>',page,flags=re.S)
    sections = dict(zip(parts[1::2],parts[2::2]))
    values = {}
    for key in ['Summary','Supporting evidence','Potential follow-ups']:
        clean = html.unescape(re.sub('<[^>]+>',' ',sections[key]))
        values[key] = ' '.join(clean.split())
        if not values[key]:
            raise ValueError(key)
    return values,sections


def audit(folder=CACHE):
    index = ids((folder/'index.html').read_text('utf8'))
    if len(index)!=270:
        raise ValueError('Snapshot changed')
    records = []
    for i in index:
        raw = (folder/f'{i}.html').read_bytes()
        chunks, headers = extract(raw.decode())
        actual = chunks['Summary']+' '+chunks['Supporting evidence']
        proposed = chunks['Potential follow-ups']
        row = dict(id=i,sha256=hashlib.sha256(raw).hexdigest(),
                   references=len(re.findall(r'<p>\s*\d+\.',headers['References'])),
                   data_entries=headers['Data'].count('<h3>'),
                   limitation=int(bool(re.search(r'\blimitations?\b',actual,re.I))),
                   uncertainty=int(bool(re.search(r'\b(confidence interval|credible interval|bootstrap|permutation|permutations)\b',actual,re.I))),
                   words=len(actual.split()), outcome=int('Outcome' in headers),
                   experimental_heading=int('Experimental evidence' in headers))
        for k in RULES:
            row[k] = mask(actual,k)
            row[k+'_proposed'] = mask(proposed,k)
            row[k+'_summary'] = mask(chunks['Summary'],k)
        records.append(row)
    if len(set(r['sha256'] for r in records))!=270:
        raise ValueError('Duplicate document')
    return records


def summary(rows):
    out = {'n':len(rows),'outcome':sum(int(r['outcome']) for r in rows),
           'experimental_heading':sum(int(r['experimental_heading']) for r in rows)}
    for column in ('references','data_entries','limitation','uncertainty'):
        out[column] = sum(int(r[column]) for r in rows)
    for k in RULES:
        c = Counter(r[k].count('1') for r in rows)
        out[k] = dict(groups=[c[j] for j in range(4)],
                      summary_only=sum(r[k+'_summary']=='111' for r in rows),
                      additional_if_proposals_included=sum(
                          r[k]!='111' and all('1' in pair for pair in zip(r[k],r[k+'_proposed']))
                          for r in rows))
    return out


if __name__=='__main__':
    rows = audit()
    with (ROOT/'06_Results/catalogue.csv').open('w',newline='',encoding='utf8') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(summary(rows))
