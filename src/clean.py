from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

OZ = 31.1035     # gram / troy ounce
LUONG = 37.5     # gram / luong


def load_raw():
    """Doc 3 file CSV tho, tra ve 3 Series co index la ngay."""
    xau = pd.read_csv(RAW / "xau.csv", index_col=0, parse_dates=True)["xau"]
    fx = pd.read_csv(RAW / "fx.csv", index_col=0, parse_dates=True)["fx"]
    sjc = pd.read_csv(RAW / "sjc.csv", index_col="date", parse_dates=True)["sell"]
    return xau, fx, sjc


def drop_spikes(s, win=7, tol=0.03):
    """Bo cac diem lech qua tol (3%) so voi trung vi cua win ngay xung quanh."""
    med = s.rolling(win, center=True, min_periods=1).median()
    bad = (s / med - 1).abs() > tol
    print(f"{s.name}: bo {bad.sum()} diem bat thuong")
    if bad.sum() > 0:
        print(s[bad])
    return s[~bad]


def build():
    xau, fx, sjc = load_raw()

    xau = drop_spikes(xau.dropna(), tol=0.08)   # vang bien dong manh that, chi bat loi rat lon
    fx = drop_spikes(fx.dropna())               # ty gia duoc quan ly chat, 3% la du

    # dua ca 3 chuoi ve moc cuoi thang
    df = pd.concat([xau.resample("ME").last(),
                    fx.resample("ME").last(),
                    sjc.resample("ME").last()], axis=1)
    df.columns = ["xau", "fx", "sjc"]
    df.index.name = "date"

    # quy doi vang the gioi sang trieu dong / luong
    df["xau_vnd"] = df["xau"] * (LUONG / OZ) * df["fx"] / 1e6
    df["gap"] = df["sjc"] - df["xau_vnd"]               # trieu dong / luong
    df["gap_pct"] = df["gap"] / df["xau_vnd"] * 100     # %

    df = df.dropna().round(2)
    df.to_csv(CLEAN / "monthly.csv")
    return df


if __name__ == "__main__":
    df = build()
    print("\nKich thuoc:", df.shape)
    print("\n5 dong dau:\n", df.head())
    print("\n5 dong cuoi:\n", df.tail())
    print("\nThong ke mo ta:\n", df.describe().round(1))