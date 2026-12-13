import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

# パス指定
BASE_DIR = Path(__file__).resolve().parent
data_dir = BASE_DIR.parent / "data"
files = list(data_dir.glob("receipt.csv"))
main_db = data_dir / "practice.db"


# csvファイル読み込み
def read_csv(files):
    if not files:
        print("csvファイルが見つかりませんでした。")
        return pd.DataFrame()

    list_data = []
    for file in files:
        df = pd.read_csv(
            file,
            encoding="utf-8-sig",
            dtype={
                "sales_ymd": str,
                "sales_epoch": str,
                "store_cd": str,
                "receipt_no": str,
                "receipt_sub_no": str,
                "customer_id": str,
            },
        )
        list_data.append(df)

    result_df = pd.concat(list_data, ignore_index=True)
    print(f"合計{len(result_df)}件のデータを取得しました。")
    return result_df


# DBへ接続
def connect_db(main_db):
    connection = sqlite3.connect(main_db)
    print("データベース「practice_db」へ接続しました。")
    return connection


## DB接続解除
def close_db(connection):
    connection.close()
    print("接続を閉じました。")


# 登録件数確認
def count_receipt(con):
    sql = """
        SELECT COUNT(*)
        FROM receipt;
    """
    count = con.execute(sql).fetchone()[0]
    print(f"{count}件取得しました。")


# 課題4-4：SQLによる複数条件の抽出
def query_4_4(con):
    sql = """
        SELECT
            sales_ymd,
            customer_id,
            product_cd,
            amount
        FROM receipt
        WHERE customer_id = 'CS018205000001'
            AND amount >= 1000;
        """
    return pd.read_sql(sql, con)


# 課題4-5：SQLによるAND・OR条件の組み合わせ
def query_4_5(con):
    sql = """
        SELECT
            sales_ymd,
            customer_id,
            product_cd,
            quantity,
            amount
        FROM receipt
        WHERE customer_id = 'CS018205000001'
            AND (amount >= 1000 OR quantity >= 5);"""
    return pd.read_sql(sql, con)


# 課題4-6：SQLによる範囲指定
def query_4_6(con):
    sql = """
        SELECT
            sales_ymd,
            customer_id,
            product_cd,
            amount
        FROM receipt
        WHERE customer_id = 'CS018205000001'
            AND amount BETWEEN 1000 AND 2000;
        """
    return pd.read_sql(sql, con)


# 課題4-9：SQLによる複数カラムの並び替え
def query_4_9(con):
    sql = """
        SELECT
            sales_ymd,
            customer_id,
            product_cd,
            quantity,
            amount
        FROM receipt
        ORDER BY amount DESC, sales_ymd ASC
        LIMIT 10;
    """
    return pd.read_sql(sql, con)


# 課題4-11：顧客別の売上集計
def query_4_11(con):
    sql = """
        SELECT
            customer_id,
            SUM(amount) AS total_amount
        FROM receipt
        WHERE customer_id NOT IN ('ZZ000000000000')
        GROUP BY customer_id
        ORDER BY total_amount DESC
        LIMIT 10;
    """
    return pd.read_sql(sql, con)


# 課題4-13：複数の集計関数
def query_4_13(con):
    sql = """
        SELECT
            customer_id,
            SUM(amount) AS total_amount,
            COUNT(receipt_no) AS receipt_count,
            ROUND(AVG(amount), 2) AS avg_amount
        FROM receipt
        WHERE customer_id NOT IN ('ZZ000000000000')
        GROUP BY customer_id
        ORDER BY total_amount DESC
        LIMIT 10;
    """
    return pd.read_sql(sql, con)


# 課題4-15：顧客別の購入回数の算出
def query_4_15(con):
    sql_1 = """
        SELECT COUNT(*) FROM receipt;
    """
    df_1 = pd.read_sql(sql_1, con)

    sql_2 = """
        SELECT COUNT(*)
        FROM receipt
        WHERE customer_id NOT IN ('ZZ000000000000');
    """
    df_2 = pd.read_sql(sql_2, con)

    sql_3 = """
    SELECT COUNT(*) AS purchase_unit_count
        FROM (
            SELECT DISTINCT
                sales_ymd,
                store_cd,
                receipt_no,
                customer_id
            FROM receipt
            WHERE customer_id NOT IN ('ZZ000000000000')
        ) AS purchase_units;
    """
    df_3 = pd.read_sql(sql_3, con)

    sql_4 = """
        WITH purchase_units AS (
            SELECT DISTINCT
                sales_ymd,
                store_cd,
                receipt_no,
                customer_id
            FROM receipt
            WHERE customer_id NOT IN ('ZZ000000000000')
        )
        SELECT
            customer_id,
            COUNT(*) AS purchase_count
        FROM purchase_units
        GROUP BY customer_id
        ORDER BY purchase_count DESC
        LIMIT 10;
    """
    df_4 = pd.read_sql(sql_4, con)

    return {
        "sql_1": df_1,
        "sql_2": df_2,
        "sql_3": df_3,
        "sql_4": df_4,
    }


def main():
    # result_df = read_csv(files)
    # if result_df.empty:
    #     return

    con = connect_db(main_db)
    try:
        # result_df.to_sql("receipt", con, if_exists="replace", index=False)
        # count_receipt(con)
        df = query_4_15(con)
        print(f"非会員除外前の明細件数: {df['sql_1'].iloc[0, 0]}")
        print(f"非会員除外後の明細件数: {df['sql_2'].iloc[0, 0]}")
        print(f"重複削除後の購入単位の件数: {df['sql_3'].iloc[0, 0]}")
        print(f"顧客別購入回数 上位10件: {df['sql_4']}")

    finally:
        close_db(con)


if __name__ == "__main__":
    main()
