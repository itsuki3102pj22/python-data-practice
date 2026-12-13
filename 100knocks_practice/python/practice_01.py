import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = [
    "Hiragino Maru Gothis Pro",
    "Hiragino sans",
    "BIZ UDGothis",
    "MS Gothis",
]


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

df = pd.read_csv(
    DATA_DIR / "receipt.csv",
    encoding="utf-8-sig",
    dtype={"customer_id": str, "product_cd": str, "store_cd": str},
)
# print(f"{df['sales_ymd'].min()} ~ {df['sales_ymd'].max()}")

# 課題4-1：複数条件によるデータ抽出
cols = ["sales_ymd", "customer_id", "product_cd", "amount"]
data_1 = df[(df["customer_id"] == "CS018205000001") & (df["amount"] >= 1000)][cols]
# print(data_1)

# 課題4-2：AND条件とOR条件の組み合わせ
cols = ["sales_ymd", "customer_id", "product_cd", "quantity", "amount"]
data_2 = df[
    (df["customer_id"] == "CS018205000001")
    & ((df["amount"] >= 1000) | (df["quantity"] >= 5))
][cols]
# print(data_2)

# 課題4-3：範囲指定によるデータ抽出
cols = ["sales_ymd", "customer_id", "product_cd", "amount"]
data_3 = df[
    (df["customer_id"] == "CS018205000001") & (df["amount"].between(1000, 2000))
][cols]
# print(data_3)

# 課題4-7：並び替え・上位データの取得
cols = ["sales_ymd", "customer_id", "product_cd", "quantity", "amount"]
data_7 = df.sort_values("amount", ascending=False).head(10)[cols]
# print(data_7)

# 課題4-8：複数カラムによる並び替え
cols = ["sales_ymd", "customer_id", "product_cd", "quantity", "amount"]
data_8 = df.sort_values(["amount", "sales_ymd"], ascending=[False, True]).head(10)[cols]
# print(data_8)

# 課題4-10：顧客別の売上集計
exculde_ids = ["ZZ000000000000"]
cols = ["customer_id", "total_amount"]
data_10 = (
    df.groupby("customer_id", as_index=False)[["amount"]]
    .sum()
    .query("customer_id not in @exculde_ids")
    .rename(columns={"amount": "total_amount"})
    .sort_values("total_amount", ascending=False)
    .head(10)
)[cols]
# print(data_10)

# 課題4-12：複数の集計関数
exculde_ids = ["ZZ000000000000"]
cols = ["customer_id", "total_amount", "receipt_count", "avg_amount"]
data_12 = (
    df.query("customer_id not in @exculde_ids")
    .groupby("customer_id", as_index=False)
    .agg(
        total_amount=("amount", "sum"),
        receipt_count=("receipt_no", "count"),
        avg_amount=("amount", "mean"),
    )
    .sort_values("total_amount", ascending=False)
    .head(10)
    .round({"avg_amount": 2})
)[cols]
# print(data_12)

# 課題4-14 Step2：購入単位への変換
exculde_ids = ["ZZ000000000000"]
cols = ["sales_ymd", "store_cd", "receipt_no", "customer_id"]

data_4_14_1 = len(df)
# print(f"非会員除外前の明細件数: {data_14_1}")

df_member = df.query("customer_id not in @exculde_ids")
data_4_14_2 = len(df_member)
# print(f"非会員除外後の明細件数: {data_14_2}")
# print(df_member)

df_duplicate = df_member.drop_duplicates(subset=cols)
data_4_14_3 = len(df_duplicate)
# print(f"重複削除後の購入単位の件数: {data_14_3}")

# 課題4-14 Step3：顧客別の購入回数の集計
cols = ["customer_id", "purchase_count"]
data_4_14_4 = (
    df_duplicate.groupby("customer_id", as_index=False)
    .agg(purchase_count=("receipt_no", "count"))
    .sort_values("purchase_count", ascending=False)
    .head(10)
)[cols]
# print(data_4_14_4)

# 課題4-16：購入金額と購入回数の集計結果の結合
cols = ["customer_id", "total_amount", "purchase_count"]
total_amount = df_member.groupby("customer_id", as_index=False).agg(
    total_amount=("amount", "sum")
)
purchase_count = df_duplicate.groupby("customer_id", as_index=False).agg(
    purchase_count=("receipt_no", "count")
)
merge = pd.merge(total_amount, purchase_count, how="inner", on="customer_id")
data_4_16 = (
    merge.sort_values("total_amount", ascending=False)
    .head(10)
    .reset_index(drop=True)[cols]
)
# print(f"total_amount の件数: {len(total_amount)}")
# print(f"purchase_count の件数: {len(purchase_count)}")
# print(f"merge の件数: {len(merge)}")
# print(data_4_16)

# 課題4-17：1回あたりの平均購入金額の算出
cols = ["customer_id", "total_amount", "purchase_count", "avg_purchase_amount"]
data_4_17 = (
    merge.assign(
        avg_purchase_amount=(merge["total_amount"] / merge["purchase_count"]).round(2)
    )
    .sort_values("avg_purchase_amount", ascending=False)
    .head(10)
    .reset_index(drop=True)[cols]
)
# print(data_4_17)

# 課題4-18：分析条件の変更と結果比較
cols = ["customer_id", "total_amount", "purchase_count", "avg_purchase_amount"]
# 購入回数5回以上の顧客に絞り込み
df_target = merge.query("purchase_count >= 5")
# print(f"分析対象人数: {len(df_target)}")

# 平均購入金額算出
df_avg = df_target.assign(
    avg_purchase_amount=(df_target["total_amount"] / df_target["purchase_count"]).round(
        2
    )
).sort_values("avg_purchase_amount", ascending=False)
# 最高平均購入金額で算出
max_avg = df_avg["avg_purchase_amount"].iloc[0]
# print(f"最高平均購入金額: {max_avg}")

# 上位10名
top10_avg = df_avg.head(10).reset_index(drop=True)[cols]
# print("-- 上位10人の購入傾向 --")
# print(top10_avg)

# 課題4-19：購入回数の分布・顧客構成比
cols = ["purchase_count", "customer_count"]
data_4_19 = (
    merge.groupby("purchase_count", as_index=False)
    .agg(customer_count=("customer_id", "count"))
    .sort_values("purchase_count", ascending=True)[cols]
)
# print(data_4_19)
# print(f"顧客数の合計: {data_4_19['customer_count'].sum()}")

data_4_19 = data_4_19.assign(
    customer_ratio=(data_4_19["customer_count"] / len(merge)) * 100
).round(2)
# print(data_4_19)
# print(f"顧客比率の合計: {data_4_19['customer_ratio'].sum()}")

# 課題4-20：購入回数の分布の可視化
plt.figure(figsize=(10, 5))
plt.bar(data_4_19["purchase_count"], data_4_19["customer_count"])
plt.title("購入回数別の顧客数")
plt.xlabel("購入回数")
plt.ylabel("顧客数")
plt.xticks(data_4_19["purchase_count"])
plt.tight_layout()
# plt.savefig("purchase_count_distribution.png", bbox_inches="tight")
# plt.show()

# 課題4-21：最終購入日・経過日数の算出
# print(df_member["sales_ymd"].dtype)
df_member["sales_date"] = pd.to_datetime(
    df_member["sales_ymd"].astype(str), format="%Y%m%d"
)
# print(df_member["sales_date"].dtype)
# print(df_member.head(10))

# 課題4-21 Step 2：顧客別の最終購入日の取得
cols = ["customer_id", "last_purchase_date"]
# print(df_member[["customer_id", "sales_date"]].head(10))
data_4_21_2 = (
    df_member.groupby("customer_id", as_index=False)
    .agg(last_purchase_date=("sales_date", "max"))
    .sort_values("last_purchase_date", ascending=False)[cols]
)
# print(data_4_21_2.head(10))
# print(f"{len(data_4_21_2)}")

# 課題4-21 Step 3：分析基準日の設定
reference_date = pd.to_datetime(df["sales_ymd"].max().astype(str), format="%Y%m%d")
# print(f"分析基準日: {reference_date}")

# 課題4-21 Step 4：最終購入からの経過日数の算出
cols = ["customer_id", "last_purchase_date", "recency"]
data_4_21_4 = (
    data_4_21_2.assign(
        recency=(reference_date - data_4_21_2["last_purchase_date"]).dt.days
    )
    .sort_values("recency", ascending=True)
    .reset_index(drop=True)[cols]
)
head_tail = pd.concat([data_4_21_4.head(10), data_4_21_4.tail(10)])
# print(head_tail)
# print(f"マイナス件数:", (data_4_21_4["recency"] < 0).sum())

# 課題4-21 Step 5：経過日数別の顧客分析
bins = [-1, 30, 90, 180, 365, float("inf")]
labels = ["30日以内", "31~90日以内", "91~180日以内", "181~365日以内", "366日以上"]

data_4_21_5 = data_4_21_4.assign(
    recency_group=pd.cut(data_4_21_4["recency"], bins=bins, labels=labels)
)

total_customers = len(data_4_21_5)

recency_sumary = (
    data_4_21_5.groupby("recency_group", observed=False, as_index=False)
    .agg(customer_count=("customer_id", "count"))
    .assign(
        customer_ratio=lambda df: (df["customer_count"] / total_customers * 100).round(
            2
        )
    )
)
# print(recency_sumary)
# print(f"顧客数合計:", recency_sumary["customer_count"].sum())

# 2. 課題4-22：RFM分析用データの作成
cols = [
    "customer_id",
    "last_purchase_date",
    "recency",
    "purchase_count",
    "total_amount",
]
df_rfm = pd.merge(merge, data_4_21_4, on="customer_id", how="inner")[cols]
# print(df_rfm.head(10))
# print(f"結合後の件数: {len(df_rfm)}")
# print(f"\n--- 列ごとの欠損数 ---")
# print(df_rfm.isna().sum())
# print("欠損値合計:", df_rfm.isna().sum().sum())

# Step 1：各指標の分布を確認
target_cols = ["recency", "purchase_count", "total_amount"]
summary_df = (
    df_rfm[target_cols].describe(percentiles=[0.2, 0.4, 0.5, 0.6, 0.8]).round(2)
)
# print(summary_df)

# 課題4-23 Step 2：Rスコアの算出
bins = [-1, 60, 153, 300, 558, float("inf")]
labels = [5, 4, 3, 2, 1]

recency_score = df_rfm.assign(
    r_score=pd.cut(df_rfm["recency"], bins=bins, labels=labels)
)
# print(recency_score[["customer_id", "recency", "r_score"]].head(10))

r_score_counts = recency_score["r_score"].value_counts()
# print("\n--- スコア別顧客数 ---")
# print(r_score_counts)
# print("顧客数合計:", r_score_counts.sum())

# 課題4-23 Step 3：Fスコアの算出
cols = ["customer_id", "purchase_count", "r_score", "f_score"]
bins = [0, 1, 2, 3, 7, float("inf")]
labels = [1, 2, 3, 4, 5]

frequency_score = recency_score.assign(
    f_score=pd.cut(df_rfm["purchase_count"], bins=bins, labels=labels)
)
# print(frequency_score.head(10)[cols])

f_score_counts = frequency_score["f_score"].value_counts().sort_index(ascending=True)
f_score_ratio = (f_score_counts / f_score_counts.sum() * 100).round(2)
# print("\n--- スコア別顧客数 ---")
# print(f_score_counts)
# print("\n--- スコア別構成比(%) ---")
# print(f_score_ratio)
# print("\n顧客数合計:", f_score_counts.sum())

# 課題4-23 Step 4：Mスコアの算出
cols = ["customer_id", "total_amount", "r_score", "f_score", "m_score"]
bins = [0, 446, 1031, 2268, 4288, float("inf")]

monetary_score = frequency_score.assign(
    m_score=pd.cut(df_rfm["total_amount"], bins=bins, labels=labels)
)
# print(monetary_score.head(10)[cols])

m_score_counts = monetary_score["m_score"].value_counts().sort_index(ascending=True)
m_score_ratio = (m_score_counts / m_score_counts.sum() * 100).round(2)

# print("\n--- スコア別顧客数 ---")
# print(m_score_counts)
# print("\n--- スコア別構成比(%) ---")
# print(m_score_ratio)
# print("\n顧客数合計:", m_score_counts.sum())

# 課題4-23 Step 5：RFMスコアの集計・確認
cols = ["customer_id", "r_score", "f_score", "m_score", "rfm_score", "rfm_code"]

monetary_score_int = monetary_score[["r_score", "f_score", "m_score"]].astype(int)
monetary_score_str = monetary_score[["r_score", "f_score", "m_score"]].astype(str)

df_rfm_final = monetary_score.assign(
    rfm_score=monetary_score_int.sum(axis=1), rfm_code=monetary_score_str.sum(axis=1)
)
# print(df_rfm_final.head(10)[cols])

rfm_min = df_rfm_final["rfm_score"].min()
rfm_max = df_rfm_final["rfm_score"].max()
# print(f"\nrfm_score 最小値: {rfm_min}, 最大値: {rfm_max}")

# print("\n--- 列ごとの欠損数 ---")
# print(df_rfm_final[cols].isna().sum())
# print("欠損値合計:", df_rfm_final[cols].isna().sum().sum())

# print(f"\nレコード数（顧客数）: {len(df_rfm_final)}")

# 課題4-24：顧客セグメント分析
cols = ["customer_id", "recency", "purchase_count", "total_amount", "rfm_code"]
df_rfm_final = df_rfm_final.assign(
    r_score=df_rfm_final["r_score"].astype(int),
    f_score=df_rfm_final["f_score"].astype(int),
    m_score=df_rfm_final["m_score"].astype(int),
)

df_at_risk = df_rfm_final.query(
    "r_score <= 2 and f_score >= 4 and m_score >= 4"
).sort_values("total_amount", ascending=False)
# print(df_at_risk.head(10)[cols])
# print(f"該当顧客数: {len(df_at_risk)}")

at_risk_ratio = round(len(df_at_risk) / len(df_rfm_final) * 100, 2)
# print(f"全顧客に占める構成比: {at_risk_ratio}%")

# 課題4-24 Step 2：離脱懸念顧客の売上への影響
# 全会員顧客の購入金額合計
total_sales = df_rfm_final["total_amount"].sum()
# print(f"全会員顧客の購入金額合計: {total_sales:,}")

# 離脱懸念顧客の購入金額合計
at_risk_sales = df_at_risk["total_amount"].sum()
# print(f"離脱懸念顧客の購入金額合計: {at_risk_sales:,}")

# 離脱懸念顧客の売上構成比
at_risk_sales_ratio = round(at_risk_sales / total_sales * 100, 2)
# print(f"離脱懸念顧客の売上構成比（%）: {at_risk_sales_ratio}")

# 全会員顧客の1人あたり平均購入金額
avg_customer_sales = round(df_rfm_final["total_amount"].mean(), 2)
# print(f"全会員顧客の1人あたり平均購入金額: {avg_customer_sales}")

# 離脱懸念顧客の1人あたり平均購入金額
avg_at_risk_sales = round(at_risk_sales / df_at_risk["customer_id"].count(), 2)
# print(f"離脱懸念顧客の1人あたり平均購入金額: {avg_at_risk_sales}")

# 課題4-24 Step 3：離脱懸念顧客の詳細分析
cols = ["recency_group", "customer_count", "customer_ratio", "total_sales", "avg_sales"]
bins = [300, 365, 730, float("inf")]
labels = ["1年以内", "1~2年", "2年超"]

at_risk_count = len(df_at_risk)

at_risk_summary = (
    df_at_risk.assign(
        recency_group=pd.cut(df_at_risk["recency"], bins=bins, labels=labels)
    )
    .groupby("recency_group", observed=False, as_index=False)
    .agg(
        customer_count=("customer_id", "count"),
        total_sales=("total_amount", "sum"),
        avg_sales=("total_amount", "mean"),
    )
    .assign(
        customer_ratio=lambda d: (d["customer_count"] / at_risk_count * 100).round(2),
        avg_sales=lambda d: d["avg_sales"].round(2),
    )[cols]
)

# print(at_risk_summary)
# print("顧客数合計:", at_risk_summary["customer_count"].sum())
# print(f"購入金額合計: {at_risk_summary['total_sales'].sum():,}")

# 課題4-24 Step 4：全顧客のセグメント分類
cols = ["customer_id", "r_score", "f_score", "m_score", "rfm_code", "segment"]

# 判定を設定
conditions = [
    # 優良顧客
    (df_rfm_final["r_score"] >= 4)
    & (df_rfm_final["f_score"] >= 4)
    & (df_rfm_final["m_score"] >= 4),
    # 継続利用顧客
    (df_rfm_final["r_score"] >= 3) & (df_rfm_final["f_score"] >= 3),
    # 育成対象顧客
    (df_rfm_final["r_score"] >= 4) & (df_rfm_final["f_score"] <= 2),
    # 離脱懸念顧客
    (df_rfm_final["r_score"] <= 2)
    & (df_rfm_final["f_score"] >= 4)
    & (df_rfm_final["m_score"] >= 4),
    # 休眠顧客
    (df_rfm_final["r_score"] <= 2)
    & (df_rfm_final["f_score"] <= 2)
    & (df_rfm_final["m_score"] <= 2),
]
choices = [
    "優良顧客",
    "継続利用顧客",
    "育成対象顧客",
    "離脱懸念顧客",
    "休眠顧客",
]

df_segment = df_rfm_final.assign(
    segment=np.select(conditions, choices, default="その他")
)
# print(df_segment.head(10)[cols])

segment_counts = df_segment["segment"].value_counts()
# print("\n--- セグメント別顧客数 ---")
# print(segment_counts)
# print("\n顧客数合計:", segment_counts.sum())
# print("離脱懸念顧客数:", segment_counts.get("離脱懸念顧客", 0))

# 課題4-24 Step 5：セグメント別の集計・施策検討
cols = [
    "segment",
    "customer_count",
    "customer_ratio",
    "total_sales",
    "sales_ratio",
    "avg_sales",
    "avg_purchase_count",
    "avg_recency",
]

segment_customer_count = len(df_segment["customer_id"])

segment_summary = (
    df_segment.groupby("segment", observed=False, as_index=False)
    .agg(
        customer_count=("customer_id", "count"),
        total_sales=("total_amount", "sum"),
        avg_sales=("total_amount", "mean"),
        avg_purchase_count=("purchase_count", "mean"),
        avg_recency=("recency", "mean"),
    )
    .assign(
        customer_ratio=lambda d: (
            d["customer_count"] / segment_customer_count * 100
        ).round(2),
        sales_ratio=lambda d: (
            d["total_sales"] / df_segment["total_amount"].sum() * 100
        ).round(2),
        avg_sales=lambda d: d["avg_sales"].round(2),
        avg_purchase_count=lambda d: d["avg_purchase_count"].round(2),
        avg_recency=lambda d: d["avg_recency"].round(2),
    )
    .sort_values("total_sales", ascending=False)[cols]
)
# print(segment_summary.to_string(index=False))
# print("\n--- 整合性確認 ---")
# print("顧客数合計:", segment_summary["customer_count"].sum())
# print("顧客数構成比合計:", segment_summary["customer_ratio"].sum())
# print("購入金額合計:", f"{segment_summary['total_sales'].sum():,}")
# print("売上構成比合計:", segment_summary["sales_ratio"].sum())
# print("セグメント数:", len(segment_summary))

# Step 1：セグメント別顧客数の可視化
# 顧客の多い順
df_plot = segment_summary.sort_values("customer_count", ascending=False)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(df_plot["segment"], df_plot["customer_count"], color="#4C78A8")

# 上から多い順になるよう y 軸を反転
ax.invert_yaxis()

# 各棒の横にカンマ区切りで顧客数を表示
ax.bar_label(bars, labels=[f"{v:,}人" for v in df_plot["customer_count"]], padding=4)

# タイトル・軸ラベル・余白調整
ax.set_title("セグメント別顧客数", fontsize=14, pad=12)
ax.set_xlabel("顧客数（人）", fontsize=11)
ax.set_ylabel("セグメント", fontsize=11)
ax.set_xlim(0, df_plot["customer_count"].max() * 1.15)

plt.tight_layout()
plt.savefig("segment_customer_count.png", dpi=300)
plt.show()

# 課題4-25 Step 2：セグメント別売上金額の可視化
df_plot = segment_summary.sort_values("total_sales", ascending=False).assign(
    segment_man=lambda d: d["total_sales"] / 10000
)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(df_plot["segment"], df_plot["segment_man"], color="#4C78A8")

ax.invert_yaxis()

ax.bar_label(bars, labels=[f"{v:,.1f}万円" for v in df_plot["segment_man"]], padding=4)

ax.set_title("セグメント別売上金額", fontsize=14, pad=12)
ax.set_xlabel("売上金額（万円）", fontsize=11)
ax.set_ylabel("セグメント", fontsize=11)
ax.set_xlim(0, df_plot["segment_man"].max() * 1.15)

plt.tight_layout()
plt.savefig("segment_total_sales.png", dpi=300)
plt.show()

# 課題4-25 Step 3：顧客数構成比と売上構成比の比較
df_plot = segment_summary.sort_values("sales_ratio", ascending=False).reset_index(
    drop=True
)

y = np.arange(len(df_plot))
height = 0.35

fig, ax = plt.subplots(figsize=(10, 5.5))

bars_customer = ax.barh(
    y - height / 2,
    df_plot["customer_ratio"],
    height=height,
    label="顧客数構成比（%）",
    color="#4C78A8",
)
bars_sales = ax.barh(
    y + height / 2,
    df_plot["sales_ratio"],
    height=height,
    label="売上構成比（%）",
    color="#E45756",
)

ax.set_yticks(y)
ax.set_yticklabels(df_plot["segment"])
ax.invert_yaxis()

ax.bar_label(
    bars_customer,
    labels=[f"{v:.2f}%" for v in df_plot["customer_ratio"]],
    padding=3,
    fontsize=9,
)
ax.bar_label(
    bars_sales,
    labels=[f"{v:.2f}%" for v in df_plot["sales_ratio"]],
    padding=3,
    fontsize=9,
)

ax.set_title("セグメント別の顧客数・売上構成比", fontsize=14, pad=12)
ax.set_xlabel("構成比（%）", fontsize=11)
ax.set_ylabel("セグメント", fontsize=11)

max_val = max(df_plot["sales_ratio"].max(), df_plot["customer_ratio"].max())
ax.set_xlim(0, max_val * 1.18)
ax.legend()

plt.tight_layout()
plt.savefig("segment_ratio_comparison.png", dpi=300)
plt.show()

# 課題4-25 Step 4：顧客特性の散布図
segment_colors = {
    "優良顧客": "#E45756",
    "継続利用顧客": "#54A24B",
    "育成対象顧客": "#4C78A8",
    "離脱懸念顧客": "#F58518",
    "休眠顧客": "#72B7B2",
    "その他": "#9D755D",
}

# 各行の segment に応じた色のリストを作成
colors = segment_summary["segment"].map(segment_colors).fillna("#7F7F7F")

fig, ax = plt.subplots(figsize=(10, 6))

ax.scatter(
    segment_summary["avg_recency"],
    segment_summary["avg_purchase_count"],
    s=300,
    color=colors,
    edgecolors="white",
    zorder=3,
)

for _, row in segment_summary.iterrows():
    ax.annotate(
        row["segment"],
        (row["avg_recency"], row["avg_purchase_count"]),
        xytext=(5, 5),
        textcoords="offset points",
        fontsize=10,
    )

ax.set_title("セグメント別の購入行動", fontsize=14, pad=12)
ax.set_xlabel("最終購入からの平均経過日数（日）", fontsize=11)
ax.set_ylabel("平均購入回数（回）", fontsize=11)
ax.grid(True, linestyle="--", alpha=0.4, zorder=0)

ax.set_xlim(0, segment_summary["avg_recency"].max() * 1.12)
ax.set_ylim(0, segment_summary["avg_purchase_count"].max() * 1.15)

plt.tight_layout()
plt.savefig("segment_scatter.png", dpi=300)
plt.show()
