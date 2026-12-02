from pathlib import Path
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent   # thu muc goc Gold-USD
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

START, END = "2015-01-01", "2026-01-01"
TICKERS = {"xau": "GC=F",    # vang the gioi, USD/ounce 
           "fx":  "VND=X"}   # ty gia USD/VND

for name, tk in TICKERS.items():
    df = yf.Ticker(tk).history(start=START, end=END)
    s = df["Close"]                                   # chi lay gia dong cua
    s.index = s.index.tz_localize(None).normalize()   # bo mui gio, chi giu ngay
    s.name = name
    s.to_csv(RAW / f"{name}.csv")
    print(f"{name}: {len(s)} dong, tu {s.index.min().date()} den {s.index.max().date()}")