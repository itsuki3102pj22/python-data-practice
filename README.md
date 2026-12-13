# Python実務・データ分析の学習

Pythonで、Webからのデータ収集、CSV・Excelの加工と可視化、売上レポートの作成、SQLiteを使った集計と照合を学ぶリポジトリです。処理ごとの実行方法と、必要な入力ファイルを以下にまとめています。

## ディレクトリ構成

```text
sales_analysis_project/           # 課題2・3の売上分析と学習用CSV
assignment/
├── scraping/                     # 書籍情報の取得とCSV出力
├── graph_generation/             # 商品データの抽出・グラフ描画・Excel加工
└── sales_report/
    ├── sales_products/           # 商品別の売上集計とExcelレポート
    │   ├── data/                  # 商品データ
    │   └── output/                # 保存済みの出力例
    └── sales_products2/          # 店舗別売上の分析とSQLite・pandasの練習
        ├── data/                  # 店舗別の売上CSVと売上目標
        └── output/                # 保存済みのCSV・グラフ・Excel
```

## 環境準備

リポジトリのルートで実行します。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests beautifulsoup4 pandas matplotlib openpyxl pillow
```

SQLiteにはPython標準ライブラリの `sqlite3` を使用します。日本語のグラフラベルには、各スクリプトのMatplotlib設定で利用できる日本語フォントが必要です。

## 課題2 売上分析（2-1〜2-12）

[sales_analysis_project](sales_analysis_project/) では、2026年8〜10月の東京店・大阪店・名古屋店の学習用売上データをpandasで分析し、Matplotlibで可視化します。入力CSVは36明細・6列です。同じ購入IDに複数の商品明細が含まれるため、重複チェックでは全列が同じ行を検出します。

### 実行方法

上記の環境準備を済ませ、リポジトリのルートで実行します。

```sh
python sales_analysis_project/analyze_sales.py
```

同梱の [入力CSV](sales_analysis_project/data/sales_2026_08_10.csv) を読み込み、集計結果をターミナルに表示し、`sales_analysis_project/output/osaka_sales_diff.png` を保存します。グラフの日本語表示には Hiragino Sans、Yu Gothic、Meiryo、Noto Sans CJK JP のいずれかを利用できます。学習用データを再作成する場合は `python sales_analysis_project/create_sales_data.py` を実行します。このコマンドは入力CSVを上書きします。

### 分析手順

1. 件数・列数・データ型・欠損・完全重複・単価や販売数が0以下の行を確認します。
2. 日付から年月、単価と販売数から売上金額を求めます。月別売上と店舗別売上を集計し、各月の店舗別合算が月別売上と一致するか照合します。
3. 店舗ごとに前月比（当月売上と前月売上の差額 ÷ 前月売上 × 100）を計算します。初月、前月売上が0円の場合、途中の前月データがない場合は算出せず、状態を表示します。
4. 大阪店の8月と9月を商品別に比較します。販売明細のない商品・月の組み合わせは0円として扱います。寄与度は商品別増減額 ÷ 店舗全体の増減額 × 100で、店舗全体の増減額が0円の場合は未算出です。棒グラフでは増加を赤、減少を青で表示します。

### 大阪店の分析結果

| 商品 | 8月売上（円） | 9月売上（円） | 増減額（円） | 寄与度 |
| --- | ---: | ---: | ---: | ---: |
| PC | 240,000 | 0 | −240,000 | 100.84% |
| モニター | 60,000 | 56,000 | −4,000 | 1.68% |
| キーボード | 24,000 | 24,000 | 0 | 0.00% |
| マウス | 12,000 | 12,000 | 0 | 0.00% |
| USB | 0 | 6,000 | +6,000 | −2.52% |
| **合計** | **336,000** | **98,000** | **−238,000** | **100.00%** |

9月は前月比70.83%減で、最も大きく影響したのはPCの販売が2台から0台に減ったことです。PC単独の減少額が店舗全体の純減少額を上回るため、寄与度は100%を超えています。USBの増収は減少を一部補っています。10月の大阪店売上は348,000円に回復しました。

PCの販売が止まった理由を調べるには、まず8〜9月の在庫と欠品の有無を確認します。そのうえで、前年12か月のPCの売上金額・販売台数・月平均販売台数を比較し、8月のセールや新商品発売の履歴も確認します。

### Gitでの管理

課題2では、再現に使う `data/sales_2026_08_10.csv` を追跡します。生成したグラフや出力CSVを置く `sales_analysis_project/output/` と、仮想環境 `.venv/` は追跡対象外です。

## 課題3 SQLite・SQL × Pythonによる売上分析

課題2と同じ学習用CSVを使い、SQLiteへの移行とSQLによる集計を行います。環境準備後、リポジトリのルートから実行します。

```sh
python sales_analysis_project/sqlite_sales.py
```

1. 同梱のCSVをpandasで読み込み、必須列・欠損・完全重複・単価と販売数などを確認します。
2. インメモリのSQLiteに元データを読み込み、店舗・商品マスターと外部キー付き売上明細を作成します。JOINで明細を移行し、件数と売上合計が一致すればコミットし、不一致や例外が発生した場合はロールバックします。
3. SQLとpandasで店舗別・月別売上を集計して照合します。SQLの `WITH` と `RANK` で商品別売上を順位付けし、`LAG` と `PARTITION BY` で全体・店舗別の前月比を求めます。直前の暦月に売上データがない場合は前月比を算出しません。
4. 店舗別・商品別ランキング・月別の集計結果を表示し、Matplotlibで店舗別の売上推移と売上減少額をグラフにします。通常実行ではSQLiteのDBファイルやグラフ画像を保存しません。

同梱CSVでは移行前後で36件・2,454,600円が一致し、店舗別・月別売上もSQLとpandasで一致しました。大阪店は2026年9月に前月比238,000円減（70.83%減）で、10月に348,000円まで回復しています。減少の背景を調べるには、課題2の商品別内訳に加え、在庫・販促の履歴や過去の同時期の売上を確認します。

移行失敗時のロールバックを確認する関数があります。異常系テストの全ケースの実施は未確認です。

## 書籍情報の取得

練習用サイト Books to Scrape から、書名・価格・在庫・評価・商品リンクを取得します。インターネット接続が必要で、CSVは実行したディレクトリに上書き保存されます。

| スクリプト | 取得範囲 | 出力 |
| --- | --- | --- |
| `scrape_books.py` | 最初の一覧ページ | `books.csv` |
| `scrape_books_multi.py` | 最初のページから次へ進み、2ページ目の商品を取得 | `books_multi.csv` |
| `scrape_books_page.py` | 次ページのリンクをたどり、最大3ページ | `books_page.csv`（BOM付きUTF-8） |

```sh
(cd assignment/scraping && python scrape_books_page.py)
```

## 商品データの加工・可視化

`graph_generation/` で実行します。CSVを読む2本は入力をスクリプトと同じ場所に探すため、同梱サンプルを下のコマンドでコピーします。

| スクリプト | 入力と処理 |
| --- | --- |
| `read.py` | `products.csv` から商品名、単価5,000円以上の行、販売数10個以上の行、行数と列数を表示 |
| `plot_data.py` | `sales_result.csv` の先頭列を商品名のインデックスとして読み、売上金額と販売数の棒グラフを表示し、実行ディレクトリにPNGを保存 |
| `execl_read.py` | 同じ場所の `sales.xlsx` を読み、2〜6行目の売上金額とD7の合計式を追加して `sales_updated.xlsx` に保存 |

```sh
(
  cd assignment/graph_generation
  cp ../sales_report/sales_products/data/products.csv .
  cp ../sales_report/sales_products/output/sales_result.csv .
  python read.py
  python plot_data.py
  python execl_read.py
)
```

## 商品別売上レポート

`sales_products/` の `process_data.py` と `sales_analysis.py` は、スクリプトと同じ場所の `products.csv` を読みます。同梱の入力は `data/` にあります。

```sh
(
  cd assignment/sales_report/sales_products
  cp data/products.csv .
  python process_data.py
  python sales_analysis.py
)
```

| スクリプト | 処理と出力 |
| --- | --- |
| `process_data.py` | 単価×販売数を計算し、商品別の販売数と売上金額を売上順に集計。スクリプトの隣に `sales_summary.csv` を保存 |
| `sales_analysis.py` | 商品別の売上金額と販売数の棒グラフを表示し、実行ディレクトリにPNGを保存。集計・合計式・画像を含む `monthly_sales_report.xlsx` をスクリプトの隣に保存 |
| `report.py` | 同じ場所の `sales_by_product.csv` を読み、売上金額列と合計行をメモリ上で追加する練習。先頭列をインデックスとして読み込むため、入力例は `商品名,分類,単価,販売数`。実行時のファイル出力はなし |

## 店舗別売上の分析・照合

```sh
python assignment/sales_report/sales_products2/main.py
python assignment/sales_report/sales_products2/database.py
```

- `main.py` の通常実行では、`data/store_target.csv` と `data/sales_*.csv` を読み込みます。売上CSVの空ファイルと必須列（日付・店舗名・商品名・単価・販売数）を確認し、結合後の列の型を表示します。
- 売上金額の計算と値の検証、店舗別・商品別・店舗×商品別の集計、目標達成率、日別売上と最高売上日、折れ線グラフ、Excelの出力・書式設定は関数として実装済みです。現在の `main()` ではこれらの呼び出しがコメントアウトされています。`output/sales_report.xlsx` とグラフは保存済みの出力例です。
- `database.py` の通常実行では、コード内のサンプルで店舗別整合性チェックを行い、店舗行の不在、金額の欠損、差額を表示します。CSV取込、SQLiteへのINSERT・UPSERT、SQL集計、pandasでの重複処理とCSV出力は関数を個別に呼び出して試せます。詳しくは[店舗別売上の学習メモ](assignment/sales_report/sales_products2/README.md)を参照してください。

## 課題4 RFM顧客分析

`100knocks_practice/` では、データサイエンス100本ノックの公開学習用データを使い、Python・SQL・SQLite・MatplotlibでRFM顧客分析を行いました。顧客別の購入回数・最終購入からの経過日数・累計購入金額を集計し、顧客セグメントごとの売上構成比と販売促進施策を考察しています。

詳しい前処理、購入単位の定義、スコア基準、分類条件、分析結果、限界は[RFM分析プロジェクト](100knocks_practice/rfm_report/)を参照してください。元のPython学習コードは[`python/practice_01.py`](100knocks_practice/python/practice_01.py)、SQL学習コードは[`sql/practice_01.py`](100knocks_practice/sql/practice_01.py)に残しています。
