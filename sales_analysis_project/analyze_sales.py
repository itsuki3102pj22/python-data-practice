from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from create_sales_data import SALES_CSV, STORE_ORDER, check_data_quality


OUTPUT_DIR = Path(__file__).resolve().parent / "output"
plt.rcParams["font.family"] = ["sans-serif"]
plt.rcParams["font.sans-serif"] = [
    "Hiragino Sans", "Yu Gothic", "Meiryo", "Noto Sans CJK JP", "DejaVu Sans"
]


def load_sales():
    base_df = check_data_quality(pd.read_csv(SALES_CSV))
    base_df["年月"] = base_df["日付"].dt.strftime("%Y-%m")
    base_df["売上金額"] = base_df["単価"] * base_df["販売数"]
    return base_df


# 集計
# 　①月別売上
def summarize_monthly_sales(base_df):
    summarize = base_df.groupby("年月")[["売上金額"]].sum()
    groupby_month_sales = summarize.sort_index()
    return groupby_month_sales


# ②店舗別・月別売上
def summarize_monthly_store(base_df):
    base_df = base_df.copy()
    base_df["店舗名"] = pd.Categorical(
        base_df["店舗名"], categories=STORE_ORDER, ordered=True
    )
    groupby_store_month = base_df.groupby(["年月", "店舗名"], observed=True)[
        ["売上金額"]
    ].sum()
    return groupby_store_month


# ②から月別の合計売上
def summarize_store_total(groupby_store_month):
    summarize = groupby_store_month.groupby(level="年月", observed=True)[
        ["売上金額"]
    ].sum()
    monthly_store_total = summarize.sort_index()
    return monthly_store_total


# ①と②の比較
def compare_monthly_sales(groupby_month_sales, monthly_store_total):
    left = groupby_month_sales.reset_index().rename(columns={"売上金額": "月別売上"})
    right = monthly_store_total.reset_index().rename(columns={"売上金額": "店舗別合算"})

    compared = left.merge(right, on="年月", how="outer", indicator=True)
    compared["差額"] = compared["月別売上"] - compared["店舗別合算"]

    is_all_both = (compared["_merge"] == "both").all()
    is_all_zero_diff = (compared["差額"].fillna(0) == 0).all()

    if is_all_both and is_all_zero_diff:
        print("全月売上が一致しています。")
    else:
        print("差異または片側にしかない年月があります。確認してください。")
        problem_rows = compared[
            (compared["_merge"] != "both")
            | (compared["差額"] != 0)
            | (compared["差額"].isna())
        ]
        print(problem_rows)


# 店舗別前月比計算
def calc_mom_sales(groupby_store_month):
    mon_df = groupby_store_month.sort_index().copy()
    prev_sales = mon_df.groupby(level="店舗名", observed=True)["売上金額"].shift(1)
    months = pd.Series(
        pd.PeriodIndex(mon_df.index.get_level_values("年月"), freq="M"),
        index=mon_df.index,
    )
    prev_months = months.groupby(level="店舗名", observed=True).shift(1)
    mon_df["前月データなし"] = prev_months.notna() & (prev_months != months - 1)
    prev_sales = prev_sales.mask(mon_df["前月データなし"])
    mon_df["前月売上"] = prev_sales

    valid_prev = prev_sales > 0
    safe_prev = prev_sales.where(valid_prev)
    mon_df["前月比"] = (((mon_df["売上金額"] - safe_prev) / safe_prev) * 100).round(2)
    return mon_df


# 状態判定と画面表示用
def format_mom_sales(mon_df):
    display_df = mon_df.copy()

    # 判定
    raw_prev_sales = display_df["前月売上"]
    is_first_month = raw_prev_sales.isna()
    is_zero_month = raw_prev_sales == 0

    # 状態設定
    display_df["状態"] = "算出可能"
    display_df.loc[is_zero_month, "状態"] = "前月売上0"
    display_df.loc[is_first_month, "状態"] = "初月"
    display_df.loc[display_df.pop("前月データなし"), "状態"] = "前月データなし"
    return display_df


# -- 大阪店分析 --
# 大阪店のデータのみ抽出
def summarize_osaka_products(base_df):
    target_months = ["2026-08", "2026-09"]
    osaka_df = base_df[
        (base_df["店舗名"] == "大阪店") & base_df["年月"].isin(target_months)
    ]
    groupby_ym_products = osaka_df.groupby(["年月", "商品名"], observed=True)[
        ["売上金額"]
    ].sum()

    # 8月9月のデータを比較
    monthly_wide = groupby_ym_products["売上金額"].unstack(level="年月", fill_value=0)
    comp_df = monthly_wide.reindex(columns=target_months, fill_value=0)

    # 増減額設定
    comp_df["増減額"] = comp_df["2026-09"] - comp_df["2026-08"]
    sorted_comp_df = comp_df.sort_values(by="増減額", ascending=True)

    # 寄与度設定
    total_diff = sorted_comp_df["増減額"].sum()
    if total_diff != 0:
        sorted_comp_df["寄与度(%)"] = (
            (sorted_comp_df["増減額"] / total_diff) * 100
        ).round(2)
        sorted_comp_df.loc[sorted_comp_df["増減額"] == 0, "寄与度(%)"] = 0.0
    else:
        sorted_comp_df["寄与度(%)"] = float("nan")

    return sorted_comp_df

# グラフ化(大阪店)
def bar_osaka_summarize(sorted_comp_df):
    # 合計行がある場合は除外する
    plot_df = sorted_comp_df.drop(index="合計", errors="ignore")

    # 軸設定
    products = plot_df.index.astype(str)
    diffs = plot_df["増減額"]

    # 色設定
    colors = ["red" if val > 0 else "blue" for val in diffs]

    # グラフ化
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(products, diffs, color=colors)
    ax.axhline(0, linewidth=0.8)
    ax.set_title("大阪店の商品別売上増減額（2026年8月→9月）")
    ax.set_xlabel("商品名")
    ax.set_ylabel("増減額（円）")
    ax.tick_params(axis="x", rotation=45)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_DIR / "osaka_sales_diff.png", bbox_inches="tight")
    plt.close(fig)


# 表示データに合計追加
def prev_total(sorted_comp_df):
    sorted_comp_df = sorted_comp_df.drop(index="合計", errors="ignore")
    # 合計行追加
    sales_columns = ["2026-08", "2026-09", "増減額"]
    totals = sorted_comp_df[sales_columns].sum()
    totals["寄与度(%)"] = 100.0 if totals["増減額"] != 0 else float("nan")
    sorted_comp_df.loc["合計"] = totals
    return sorted_comp_df


# 実行手順
def main():
    base_df = load_sales()
    monthly_sales = summarize_monthly_sales(base_df)
    store_sales = summarize_monthly_store(base_df)

    print("--- 月別売上 ---")
    print(monthly_sales)
    print("\n--- 店舗別・月別売上と前月比（%） ---")
    print(format_mom_sales(calc_mom_sales(store_sales)).to_string())
    compare_monthly_sales(monthly_sales, summarize_store_total(store_sales))

    print("\n--- 大阪店の商品別売上（8月・9月） ---")
    sorted_comp_df = summarize_osaka_products(base_df)
    print(prev_total(sorted_comp_df).to_string())
    bar_osaka_summarize(sorted_comp_df)
    print(f"グラフを保存しました: {OUTPUT_DIR / 'osaka_sales_diff.png'}")


if __name__ == "__main__":
    main()
