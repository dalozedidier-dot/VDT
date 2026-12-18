import argparse
import json
from pathlib import Path
import numpy as np
from model import examples
from panel import simulate
from sky import spatial, paired, download, ROOT
from conjectures import audit

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--catalogs',type=Path)
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--series',type=Path)
    parser.add_argument('--out',type=Path)
    args = parser.parse_args()
    results = dict(section10=examples(), synthetic_panel=simulate(), CC286=audit(),
                   synthetic_time=paired(ROOT/'03_Synthetic/series.csv'))
    if args.download:
        if not args.catalogs:
            parser.error('--catalogs requis')
        download(args.catalogs)
    if args.catalogs:
        results['sky'] = {k:spatial('gaia' if k=='gaia3' else k,args.catalogs/(k+'.csv'))
                          for k in ('gaia','gaia3','eu','desi')}
    if args.series:
        results['user_series'] = paired(args.series)
    output = json.dumps(results,indent=2,allow_nan=False,default=lambda v:v.item())
    if args.out:
        args.out.write_text(output+'\n',encoding='utf8')
    else:
        print(output)
