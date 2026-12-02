import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

URL = "https://webgia.com/gia-vang/sjc/{}.html"
HEAD = {"User-Agent": "Mozilla/5.0"}
WAIT = 1.0      # nghi 1 giay giua 2 lan tai, tranh lam phien trang web
MAX_BACK = 10   # lui toi da 10 ngay de tim ngay co giao dich


def to_num(x):
    """'164.000 (-5000)' -> 164.0 ; '35.550' -> 35.55 (trieu dong/luong)"""
    return float(str(x).split()[0])


def get_day(day):
    """Tra ve (buy, sell) cua lan dieu chinh cuoi ngay, hoac None neu khong co."""
    res = requests.get(URL.format(day.strftime("%d-%m-%Y")), headers=HEAD, timeout=20)
    if res.status_code != 200:
        return None
    try:
        tabs = pd.read_html(StringIO(res.text))
    except ValueError:
        return None
    for t in tabs:
        if "Mua" in " ".join(map(str, t.columns)):              # day la bang SJC
            t = t[pd.to_numeric(t.iloc[:, 0], errors="coerce").notna()]  # bo dong chu
            if len(t) == 0:
                return None
            last = t.iloc[-1]                                    # lan dieu chinh cuoi
            return to_num(last.iloc[2]), to_num(last.iloc[3])    # cot Mua vao, Ban ra
    return None


months = pd.date_range("2015-01-31", "2025-12-31", freq="ME")   # ngay cuoi moi thang
rows = []

for m in months:
    for k in range(MAX_BACK):
        day = m - pd.Timedelta(days=k)
        got = get_day(day)
        time.sleep(WAIT)
        if got:
            rows.append({"date": day, "buy": got[0], "sell": got[1]})
            print(day.date(), got)
            break
    else:
        print("!! Khong tim thay du lieu thang", m.strftime("%m/%Y"))

df = pd.DataFrame(rows)
df.to_csv(RAW / "sjc.csv", index=False)
print(f"\nXong: {len(df)}/{len(months)} thang -> data/raw/sjc.csv")