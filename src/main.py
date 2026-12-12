import matplotlib.pyplot as plt
import pandas as pd

import clean
import plot
from stats import load, returns, linreg, gap_by_year, COLS

NAMES = {"xau": "Vang TG (USD/oz)", "fx": "Ty gia USD/VND",
         "sjc": "Vang SJC (tr/luong)", "xau_vnd": "Vang TG quy doi (tr/luong)"}


def line():
    print("-" * 60)


def ask_year(msg, lo, hi):
    """Hoi nam cho den khi nguoi dung nhap dung so trong khoang [lo, hi]."""
    while True:
        s = input(msg).strip()
        try:
            y = int(s)
        except ValueError:
            print("  -> Vui long nhap mot so nguyen, vi du 2020")
            continue
        if lo <= y <= hi:
            return y
        print(f"  -> Nam phai nam trong khoang {lo}-{hi}")


def show_overview(df):
    line()
    print(f"So thang: {len(df)}  |  Tu {df.index[0]:%m/%Y} den {df.index[-1]:%m/%Y}")
    print("\n5 thang gan nhat:")
    print(df.tail())
    print("\nThong ke mo ta:")
    print(df.describe().round(1))


def show_corr(df):
    ret = returns(df)
    line()
    print("Tuong quan theo MUC GIA (de bi tuong quan gia do cung xu huong):")
    print(df[COLS].corr().round(3))
    print("\nTuong quan theo % THAY DOI hang thang (dang tin hon):")
    print(ret.corr().round(3))


def show_reg(df):
    ret = returns(df)
    line()
    for col in ["xau", "fx"]:
        k, b, r2 = linreg(ret[col], ret["sjc"])
        print(f"sjc% = {k:.3f} * {col}% + {b:.3f}   R2 = {r2:.3f}")
        print(f"  -> {NAMES[col]} tang 1% thi SJC tang trung binh {k:.2f}%,"
              f" giai thich {r2 * 100:.0f}% bien dong\n")


def show_gap(df):
    line()
    print("Chenh lech SJC so voi the gioi (%), theo nam:")
    print(gap_by_year(df))
    print(f"\nCao nhat: {df['gap_pct'].max()}% ({df['gap_pct'].idxmax():%m/%Y})")
    print(f"Thap nhat: {df['gap_pct'].min()}% ({df['gap_pct'].idxmin():%m/%Y})")


def show_month(df):
    line()
    s = input("Nhap thang can xem (MM/YYYY), vi du 09/2022: ").strip()
    try:
        d = pd.to_datetime(s, format="%m/%Y")
    except ValueError:
        print("  -> Sai dinh dang, can MM/YYYY")
        return
    row = df[df.index.to_period("M") == d.to_period("M")]
    if row.empty:
        print("  -> Khong co du lieu cho thang nay")
        return
    r = row.iloc[0]
    for col in ["sjc", "xau_vnd", "xau", "fx"]:
        print(f"  {NAMES[col]:<28}: {r[col]:,.2f}")
    print(f"  {'Chenh lech':<28}: {r['gap']:.2f} trieu ({r['gap_pct']:.1f}%)")


def show_period(df):
    line()
    y0, y1 = df.index[0].year, df.index[-1].year
    a = ask_year(f"Tu nam ({y0}-{y1}): ", y0, y1)
    b = ask_year(f"Den nam ({a}-{y1}): ", a, y1)
    sub = df.loc[str(a):str(b)]
    ret = returns(sub)
    print(f"\nGiai doan {a}-{b}: {len(sub)} thang")
    print(f"  SJC: {sub['sjc'].iloc[0]:.1f} -> {sub['sjc'].iloc[-1]:.1f} trieu/luong")
    print(f"  Chenh lech trung binh: {sub['gap_pct'].mean():.1f}%")
    if len(ret) >= 3:
        print(f"  r(SJC%, vang TG%) = {ret['sjc'].corr(ret['xau']):.2f}")
        print(f"  r(SJC%, ty gia%)  = {ret['sjc'].corr(ret['fx']):.2f}")


def show_charts(df):
    line()
    ret = returns(df)
    plot.plot_prices(df)
    plot.plot_gap(df)
    plot.plot_scatter(ret)
    plot.plot_corr(ret)
    print("Dong cac cua so bieu do de quay lai menu.")
    plt.show()
    plt.close("all")


def rebuild(df):
    line()
    print("Lam sach lai du lieu tu data/raw ...")
    clean.build()
    print("Xong. Du lieu moi se duoc dung tu lan chon tiep theo.")


MENU = {
    "1": ("Tong quan du lieu", show_overview),
    "2": ("Tuong quan (cau hoi 1 & 2)", show_corr),
    "3": ("Hoi quy tuyen tinh", show_reg),
    "4": ("Chenh lech SJC - the gioi theo nam (cau hoi 3)", show_gap),
    "5": ("Tra cuu mot thang", show_month),
    "6": ("Phan tich mot giai doan tu chon", show_period),
    "7": ("Ve bieu do", show_charts),
    "8": ("Lam sach lai du lieu tu file tho", rebuild),
}


def main():
    print("=" * 60)
    print(" TY GIA USD/VND & GIA VANG TAI VIET NAM (2015-2025)")
    print("=" * 60)
    while True:
        print()
        for key, (title, _) in MENU.items():
            print(f"  {key}. {title}")
        print("  0. Thoat")
        choice = input("Chon chuc nang: ").strip()
        if choice == "0":
            print("Tam biet!")
            break
        if choice not in MENU:
            print("  -> Lua chon khong hop le, vui long chon lai")
            continue
        df = load()                      # doc lai moi lan de luon dung du lieu moi nhat
        MENU[choice][1](df)


if __name__ == "__main__":
    main()