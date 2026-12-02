import requests
import pandas as pd
from io import StringIO

URL = "https://webgia.com/gia-vang/sjc/{}.html"
HEAD = {"User-Agent": "Mozilla/5.0"}   # tu gioi thieu nhu mot trinh duyet

for d in ["16-12-2016", "02-02-2026", "20-09-2026"]:   # 2016, 2026, ngay Chu nhat
    res = requests.get(URL.format(d), headers=HEAD, timeout=20)
    print(f"\n===== {d} | HTTP {res.status_code} =====")
    try:
        tabs = pd.read_html(StringIO(res.text))
        print("So bang:", len(tabs))
        for i, t in enumerate(tabs):
            print(f"--- Bang {i} ---")
            print(t.head(8))
    except ValueError:
        print("Khong tim thay bang nao")