import re
from pathlib import Path

BASE = 'https://conjectures.claude.com/genome-gazing'
CACHE = Path(__file__).resolve().parents[1]/'cache'/'cc'


def ids(index):
    found = re.findall(r'href="/genome-gazing/(\d+)"',index)
    if len(found)!=len(set(found)) or not found:
        raise ValueError("Invalid catalogue")
    return sorted(map(int,found))
