import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

from analyze_sales import load_sales, summarize_monthly_store
from create_sales_data import COLUMNS


# DBへ接続
def connect_db(main_db):
    connection = sqlite3.connect(main_db)
    connection.execute("PRAGMA foreign_keys = ON;")
    print(f"データベース「{main_db}」へ接続しました。")
    return connection


# DB接続解除
def close_db(connection):
    connection.close()
    print("接続を閉じました。")


# --- データベース準備 ---
# salesテーブル作成
def save_sales_to_db(base_df, main_db, table_name="sales", if_exists="replace"):
    conn = connect_db(main_db)
    try:
        base_df.to_sql(
            name=table_name,
            con=conn,
            if_exists=if_exists,
            index=False,
        )
        conn.commit()
        print(f"{table_name}テーブルへ{len(base_df)}件登録しました。")
    finally:
        close_db(conn)


# storeテーブル作成
def save_stores_to_db(connection, table_name="stores"):
    sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            store_id INTEGER PRIMARY KEY,
            store_name TEXT NOT NULL UNIQUE
        );
        """
    connection.execute(sql)
    connection.commit()
    print(f"{table_name}テーブルを作成しました。")


# salesのデータをstoresに連携
def insert_stores_from_sales(connection, table_name="stores"):
    sql = f"""
        INSERT OR IGNORE INTO {table_name} (store_name)
        SELECT DISTINCT TRIM(店舗名)
        FROM sales
        WHERE 店舗名 IS NOT NULL
            AND TRIM(店舗名) != '';
    """
    cursor = connection.execute(sql)
    connection.commit()
    print(f"{table_name}テーブルへ{cursor.rowcount}件の店舗データを登録しました。")


# productsテーブル作成
def save_products_to_db(connection, table_name="products"):
    sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL UNIQUE
        );
        """
    connection.execute(sql)
    connection.commit()
    print(f"{table_name}テーブルを作成しました。")


# salesのデータをproductsに連携
def insert_products_from_sales(connection, table_name="products"):
    sql = f"""
        INSERT OR IGNORE INTO {table_name} (product_name)
        SELECT DISTINCT TRIM(商品名)
        FROM sales
        WHERE 商品名 IS NOT NULL
            AND TRIM(商品名) != '';
    """
    cursor = connection.execute(sql)
    connection.commit()
    print(f"{table_name}テーブルへ{cursor.rowcount}件の商品データを登録しました。")


#  sales_detailsテーブル作成
def save_sales_details_to_db(connection, table_name="sales_details"):
    sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            sales_id INTEGER PRIMARY KEY,
            purchase_id TEXT NOT NULL,
            sale_date TEXT NOT NULL,
            store_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            unit_price INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (store_id) REFERENCES stores(store_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
            );
        """
    connection.execute(sql)
    connection.commit()
    print(f"{table_name}テーブルを作成しました。")


# 　sales_detailsにデータを追加
def insert_sales_details(connection, source_name="sales", target_name="sales_details"):
    sql = f"""
        INSERT INTO {target_name} (
        purchase_id,
        sale_date,
        store_id,
        product_id,
        unit_price,
        quantity
        )
        SELECT
            s.購入id,
            s.日付,
            st.store_id,
            p.product_id,
            s.単価,
            s.販売数
        FROM {source_name} AS s
        INNER JOIN stores AS st ON TRIM(s.店舗名) = st.store_name
        INNER JOIN products AS p ON TRIM(s.商品名) = p.product_name;
    """
    cursor = connection.execute(sql)
    row_count = (
        cursor.rowcount if cursor.rowcount is not None and cursor.rowcount >= 0 else 0
    )
    print(f"{target_name}テーブルへ{cursor.rowcount}件のデータを登録しました。")
    return row_count


# 登録データ確認（DataFrameで取得）
def check_table_data(connection, table_name="products"):
    sql = f"SELECT * FROM {table_name};"
    df = pd.read_sql_query(sql, connection)
    print(f"現在の登録件数は{len(df)}件です。")
    return df


# 登録データ確認（join使用）
def check_table_join_data(connection, table_name="sales"):
    sql = f"""
        SELECT
            s.購入id AS purchase_id,
            s.日付 AS sale_date,
            st.store_id,
            p.product_id,
            s.単価 AS unit_price,
            s.販売数 AS quantity
        FROM {table_name} AS s
        INNER JOIN stores AS st ON TRIM(s.店舗名) = st.store_name
        INNER JOIN products AS p ON TRIM(s.商品名) = p.product_name;
        """
    df = pd.read_sql_query(sql, connection)
    print(f"取得件数は{len(df)}件です。")
    return df


# 件数確認
def total_count(connection, table_name="sales"):
    sql = f"""
        SELECT COUNT(*)
        FROM {table_name};
    """
    row = connection.execute(sql).fetchone()
    return row[0] if row else 0


# 月別売上金額集計
def summarize_monthly_amount(connection):
    sql = """
        SELECT strftime('%Y-%m', 日付) AS "年月", SUM("単価" * "販売数") AS "売上金額"
        FROM sales GROUP BY "年月" ORDER BY "年月" ASC;"""
    return pd.read_sql_query(sql, connection)


# 店舗別月別集計
def monthly_store_amount(connection):
    sql = """
        SELECT strftime('%Y-%m', 日付) AS "年月", "店舗名", SUM("単価" * "販売数") AS "売上金額"
        FROM sales GROUP BY "年月", "店舗名" ORDER BY "年月" ASC;"""
    return pd.read_sql_query(sql, connection)


# 　データ削除
def delete_table_data(connection, table_name):
    sql = f"""
        DELETE FROM {table_name};
    """
    cursor = connection.execute(sql)
    row_count = (
        cursor.rowcount if cursor.rowcount is not None and cursor.rowcount >= 0 else 0
    )
    print(f"{table_name}テーブルデータを削除しました。")
    return row_count


# 店舗別月別集計比較（sqlとcsvデータの比較）
def summarize_data_compared(sql_data, csv_data):
    left = sql_data.reset_index().rename(columns={"売上金額": "sql_売上金額"})
    right = csv_data.reset_index().rename(columns={"売上金額": "csv_売上金額"})

    compared = left.merge(
        right, on=["年月", "店舗名"], how="outer", indicator=True, validate="one_to_one"
    )
    compared["差額"] = compared["sql_売上金額"] - compared["csv_売上金額"]

    is_all_both = (compared["_merge"] == "both").all()
    is_all_zero_diff = (compared["差額"] == 0).all()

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


# 移行前後の件数・売上合計が一致した場合のみcommitする
def refresh_sales_details(connection, source_name="sales", target_name="sales_details"):
    try:
        # データ削除
        delete_table_data(connection, target_name)
        # データ登録
        insert_sales_details(connection, source_name, target_name)
        # 移行前後の整合性チェック
        summary_df = check_migration_consistency(connection, source_name, target_name)

        is_consistent = (summary_df["差分"] == 0).all()

        if is_consistent:
            connection.commit()
            print("整合性のチェックを通りましたので、コミットします。")
            return True
        else:
            connection.rollback()
            print("整合性のチェックを通りませんでしたので、ロールバックします。")
            return False
    except Exception as e:
        connection.rollback()
        print(f"エラーが発生したため、ロールバックしました。:{e}")
        raise


# 売上合計取得
def total_sales_amount(connection, table_name, price_col, quantity_col):
    sql = f"""
        SELECT COALESCE(SUM({price_col} * {quantity_col}), 0)
        FROM {table_name};
    """
    row = connection.execute(sql).fetchone()
    return row[0] if row and row[0] is not None else 0


# データ移行前後の整合性チェック
def check_migration_consistency(
    connection, source_table="sales", target_table="sales_details"
):
    # 登録件数
    source_count = total_count(connection, table_name=source_table)
    target_count = total_count(connection, table_name=target_table)

    # 売上合計
    source_total = total_sales_amount(connection, source_table, "単価", "販売数")
    target_total = total_sales_amount(
        connection, target_table, "unit_price", "quantity"
    )

    summary_df = pd.DataFrame(
        [
            {
                "比較項目": "登録件数",
                source_table: source_count,
                target_table: target_count,
                "差分": source_count - target_count,
            },
            {
                "比較項目": "売上合計",
                source_table: source_total,
                target_table: target_total,
                "差分": source_total - target_total,
            },
        ]
    )

    is_all_zero_diff = (summary_df["差分"] == 0).all()

    print("--- 移行前後の整合性チェック ---")
    print(summary_df.to_string(index=False))

    if is_all_zero_diff:
        print("件数・売上合計ともに一致しています。")
    else:
        print("移行前後のデータに差異があります。")
    return summary_df


# main_dbからbackup_dbを作成
# backup_db = "backup.db"
# with sqlite3.connect(main_db) as src, sqlite3.connect(backup_db) as dst:
#     src.backup(dst)
# print(f"'{main_db}' から '{backup_db}' を作成しました。")


# ロールバックテスト用
def test_refresh_sales_details(
    connection,
    source_table="sales",
    target_table="sales_details",
    price_col="unit_price",
    quantity_col="quantity",
):
    # 処理前の件数・売上合計取得
    before_count = total_count(connection, target_table)
    before_amount = total_sales_amount(
        connection, target_table, price_col, quantity_col
    )

    # 初期値設定
    error_occurred = False
    is_refreshed = False

    # データ移行実行
    try:
        is_refreshed = refresh_sales_details(connection, source_table, target_table)
    except sqlite3.OperationalError as e:
        error_occurred = True
        print(f"想定したエラーが発生しました。: {e}")

    # 処理後の件数・売上合計取得
    after_count = total_count(connection, target_table)
    after_amount = total_sales_amount(connection, target_table, price_col, quantity_col)

    # 処理前後の比較
    is_count_rolled_back = before_count == after_count
    is_amount_rolled_back = before_amount == after_amount

    # テスト結果判定
    is_test_passed = (
        error_occurred
        and not is_refreshed
        and is_count_rolled_back
        and is_amount_rolled_back
    )

    # ⑦ 結果出力
    print("--- ロールバック確認結果 ---")
    print(f"例外発生: {error_occurred}")
    print(f"処理前件数: {before_count}")
    print(f"処理後件数: {after_count}")
    print(f"処理前売上合計: {before_amount:,}円")
    print(f"処理後売上合計: {after_amount:,}円")
    print(f"件数一致: {is_count_rolled_back}")
    print(f"売上合計一致: {is_amount_rolled_back}")

    if is_test_passed:
        print("テスト結果: PASS")
    else:
        print("テスト結果: FAIL")

    return is_test_passed

# JOINによる売上明細の取得
def get_sales_details(connection):
    sql = """
        SELECT sd.purchase_id as "購入ID",
               sd.sale_date as "日付",
               s.store_name as "店舗名",
               p.product_name as "商品名",
               sd.unit_price as "単価",
               sd.quantity as "販売数",
               (sd.unit_price * sd.quantity) as "売上金額"
        FROM sales_details as sd
        INNER JOIN stores as s on sd.store_id = s.store_id
        INNER JOIN products as p on sd.product_id = p.product_id
        ORDER BY sd.sale_date ASC;
        """
    df = pd.read_sql_query(sql, connection)
    return df

# 店舗別の売上集計
def get_store_sales(connection):
    sql = """
        SELECT s.store_name as "店舗名",
               SUM(sd.unit_price * sd.quantity) as "売上合計"
        FROM sales_details as sd
        INNER JOIN stores as s on sd.store_id = s.store_id
        GROUP BY s.store_name
        ORDER BY "売上合計" DESC;
    """
    df = pd.read_sql_query(sql, connection)
    return df

# 商品別の売上集計
def get_product_sales(connection):
    sql = """
        SELECT p.product_name as "商品名",
               SUM(sd.quantity) as "販売数",
               SUM(sd.unit_price * sd.quantity) as "売上合計"
        FROM sales_details as sd
        INNER JOIN products as p on sd.product_id = p.product_id
        GROUP BY p.product_name
        ORDER BY "売上合計" DESC;
    """
    df = pd.read_sql_query(sql, connection)
    return df

# 商品別売上ランキング
def get_product_sales_ranking(connection):
    sql = """
        WITH product_sales as (
            SELECT
                p.product_name as "商品名",
                SUM(sd.quantity) as "販売数",
                SUM(sd.unit_price * sd.quantity) as "売上合計"
            FROM sales_details as sd
            INNER JOIN products as p on sd.product_id = p.product_id
            GROUP BY p.product_name
        )
        SELECT RANK() OVER (ORDER BY "売上合計" DESC) as "順位",
               "商品名",
               "販売数",
               "売上合計"
        FROM product_sales
        ORDER BY "順位" ASC;
    """
    df = pd.read_sql_query(sql, connection)
    return df

# 月別売上と前月売上の取得から前月比の算出まで
def get_monthly_sales(connection):
    sql = """
        WITH monthly_sales as (
            SELECT
                strftime('%Y-%m', sd.sale_date) as "年月",
                SUM(sd.unit_price * sd.quantity) as "売上合計"
            FROM sales_details as sd
            GROUP BY strftime('%Y-%m', sd.sale_date)
        ),
        previous_sales as (
            SELECT
                "年月",
                "売上合計",
                CASE WHEN LAG("年月") OVER (ORDER BY "年月") = strftime('%Y-%m', "年月" || '-01', '-1 month')
                     THEN LAG("売上合計") OVER (ORDER BY "年月")
                END as "前月売上"
            FROM monthly_sales
            ORDER BY "年月" ASC
        )
        SELECT
            "年月",
            "売上合計",
            "前月売上",
            ("売上合計" - "前月売上") as "増減額",
            ROUND((("売上合計" - "前月売上") * 100.0) / "前月売上", 2) as "増減率"
        FROM previous_sales
        ORDER BY "年月" ASC;
    """
    df = pd.read_sql_query(sql, connection)
    return df

# 店舗別の前月比
def get_monthly_store_sales(connection):
    sql = """
        WITH monthly_store_sales as (
            SELECT
                strftime('%Y-%m', sd.sale_date) as "年月",
                s.store_name as "店舗名",
                SUM(sd.unit_price * sd.quantity) as "売上合計"
            FROM
                sales_details as sd
            INNER JOIN stores as s ON sd.store_id = s.store_id
            GROUP BY strftime('%Y-%m', sd.sale_date), s.store_name
        ),
        previous_sales as (
            SELECT
                "年月",
                "店舗名",
                "売上合計",
                CASE WHEN LAG("年月") OVER store_months = strftime('%Y-%m', "年月" || '-01', '-1 month')
                     THEN LAG("売上合計") OVER store_months
                END as "前月売上"
            FROM monthly_store_sales
            WINDOW store_months AS (PARTITION BY "店舗名" ORDER BY "年月")
        )
        SELECT
            "年月",
            "店舗名",
            "売上合計",
            "前月売上",
            ("売上合計" - "前月売上") as "増減額",
            ROUND((("売上合計" - "前月売上") * 100.0) / "前月売上", 2) as "増減率"
        FROM previous_sales
        ORDER BY "店舗名" ASC, "年月" ASC;
    """
    df = pd.read_sql_query(sql, connection)
    return df

# 店舗別売上推移 グラフ化
def plot_monthly_store_sales(df):
    pivot_df = df.pivot_table(index="年月", columns="店舗名", values="売上合計")
    pivot_df.plot(kind="line", marker="o", figsize=(10, 5))
    plt.title("店舗別売上推移")
    plt.xlabel("年月")
    plt.ylabel("売上合計")
    plt.legend(title="店舗名")
    plt.tight_layout()
    plt.show()

# 増減額がマイナスのデータを抽出
def get_declining_stores(df):
    declining_df = df[df["増減額"] < 0].sort_values("増減額", ascending=True)
    return declining_df

# 店舗別売上減少額 グラフ化
def plot_declining_stores(df):
    y = df["店舗名"] + "(" + df["年月"] + ")"
    width = df["増減額"] / 10000

    plt.figure(figsize=(10, 5))
    plt.barh(y, width)

    plt.gca().invert_yaxis()

    plt.title("店舗別売上減少額")
    plt.xlabel("増減額(万円)")
    plt.ylabel("店舗名(年月)")
    plt.tight_layout()
    plt.show()



# 実行手順
def main():
    base_df = load_sales()
    source_df = base_df[COLUMNS].assign(日付=base_df["日付"].dt.strftime("%Y-%m-%d"))

    connection = connect_db(":memory:")
    try:
        source_df.to_sql("sales", connection, index=False)
        save_stores_to_db(connection)
        insert_stores_from_sales(connection)
        save_products_to_db(connection)
        insert_products_from_sales(connection)
        save_sales_details_to_db(connection)
        if not refresh_sales_details(connection):
            raise ValueError("売上明細の移行結果が元データと一致しません。")

        summarize_data_compared(
            monthly_store_amount(connection), summarize_monthly_store(base_df)
        )
        print(get_store_sales(connection).to_string(index=False))
        print(get_product_sales_ranking(connection).to_string(index=False))
        print(get_monthly_sales(connection).to_string(index=False))
        df = get_monthly_store_sales(connection)
        plot_monthly_store_sales(df)
        plot_declining_stores(get_declining_stores(df))
    finally:
        close_db(connection)


if __name__ == "__main__":
    main()
