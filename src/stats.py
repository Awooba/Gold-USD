import numpy as np
import pandas as pd

from clean import CLEAN

COLS = ["xau", "fx", "sjc", "xau_vnd"]


def load():
    """Doc bang du lieu thang da lam sach o buoc 4."""
    return pd.read_csv(CLEAN / "monthly.csv", index_col="date", parse_dates=True)


def returns(df):
    """% thay doi so voi thang truoc cua tung cot."""
    return df[COLS].pct_change().dropna() * 100


def corr(x, y):
    """He so tuong quan Pearson giua 2 day so."""
    return np.corrcoef(x, y)[0, 1]


def linreg(x, y):
    """Hoi quy y = k*x + b. Tra ve k, b va R^2."""
    x, y = np.asarray(x), np.asarray(y)
    k, b = np.polyfit(x, y, 1)
    yhat = k * x + b
    r2 = 1 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2)
    return k, b, r2


def gap_by_year(df):
    """Chenh lech SJC - the gioi (%) trung binh, thap nhat, cao nhat theo nam."""
    return df.groupby(df.index.year)["gap_pct"].agg(["mean", "min", "max"]).round(1)


if __name__ == "__main__":
    df = load()
    ret = returns(df)

    print("=== CAU 1 & 2: Tuong quan theo MUC GIA ===")
    print(df[COLS].corr().round(3))

    print("\n=== CAU 1 & 2: Tuong quan theo % THAY DOI hang thang ===")
    print(ret.corr().round(3))

    print("\n=== Hoi quy theo muc gia (trieu dong/luong) ===")
    k, b, r2 = linreg(df["xau_vnd"], df["sjc"])
    print(f"sjc = {k:.3f} * xau_vnd + {b:.2f}   (R2 = {r2:.3f})")
    k, b, r2 = linreg(df["fx"] / 1000, df["sjc"])
    print(f"sjc = {k:.3f} * fx_nghin + {b:.2f}   (R2 = {r2:.3f})")

    print("\n=== Hoi quy theo % thay doi hang thang ===")
    k, b, r2 = linreg(ret["xau"], ret["sjc"])
    print(f"sjc% = {k:.3f} * xau% + {b:.3f}   (R2 = {r2:.3f})")
    k, b, r2 = linreg(ret["fx"], ret["sjc"])
    print(f"sjc% = {k:.3f} * fx% + {b:.3f}   (R2 = {r2:.3f})")

    print("\n=== CAU 3: Chenh lech SJC - the gioi theo nam (%) ===")
    print(gap_by_year(df))
    print(f"\nCao nhat: {df['gap_pct'].max()}% vao {df['gap_pct'].idxmax().date()}")
    print(f"Thap nhat: {df['gap_pct'].min()}% vao {df['gap_pct'].idxmin().date()}")