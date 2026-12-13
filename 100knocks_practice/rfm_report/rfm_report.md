---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section {
    font-family: 'Hiragino Sans', 'Noto Sans CJK JP', Meiryo, sans-serif;
    box-sizing: border-box;
    background: #ffffff;
    color: #1e293b;
    padding: 0px 72px 75px;
    font-size: 34px;
    line-height: 1.45;
    text-align: left;
    justify-content: center;
  }
  h1 {
    position: absolute;
    top: 34px;
    left: 72px;
    right: 72px;
    color: #174a87;
    font-size: 44px;
    line-height: 1.25;
    margin: 0;
    padding-bottom: 12px;
    border-bottom: 2px solid #174a87;
  }
  h2 { color: #174a87; font-size: 36px; margin: 0 0 12px; }
  p { margin: 10px 0; }
  strong { color: #c2410c; font-weight: 800; }
  table {
    display: table;
    width: 96%;
    margin: 12px auto;
    font-size: 29px;
    border-collapse: collapse;
  }
  th, td { text-align: center !important; padding: 12px 16px; vertical-align: middle; }
  table th { background: #174a87; color: #ffffff; }
  table + p { text-align: center; margin: 22px auto 0; }
  footer, section::after { color: #475569; font-size: 17px; }
  img { display: block; margin: 0 auto; object-fit: contain; }

  /* 共通メッセージ */
  section .takeaway, section .note {
    box-sizing: border-box;
    width: 96%;
    margin: 22px auto 0;
    text-align: center;
    line-height: 1.4;
  }
  section .takeaway { color: #c2410c; font-size: 32px; font-weight: 800; text-align: center; }
  section .note { color: #475569; font-size: 28px; }
  section .lead {
    color: #174a87;
    font-size: 38px;
    font-weight: 700;
    text-align: left;
    line-height: 1.4;
    margin: 0 auto 24px;
  }
  /* 行数の多い表 */
  section.compact table { font-size: 28px; margin: 5px auto; }
  section.compact th, section.compact td { padding: 5px 14px; }

  /* 表紙 */
  section.cover { justify-content: center; align-items: center; text-align: center; padding: 48px 72px; }
  section.cover h1 { position: static; border: 0; font-size: 54px; text-align: center; margin-bottom: 20px; }
  section.cover p { text-align: center; font-size: 32px; }

  /* 目次 */
  section.agenda ol {
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: repeat(3, 1fr);
    gap: 20px 32px;
    width: 96%;
    height: 430px;
    margin: 0 auto;
    padding: 0;
    list-style: none;
    counter-reset: agenda;
  }
  section.agenda li {
    display: flex; align-items: center; gap: 20px;
    padding: 0 20px; margin: 0; font-size: 34px; font-weight: 700;
    background: #f8fafc; border-left: 6px solid #174a87; border-radius: 6px;
    counter-increment: agenda;
  }
  section.agenda li::before { content: '0' counter(agenda); color: #174a87; font-size: 42px; font-weight: 800; }

  /* 箇条書き・ステップ */
  section.bullets ul, section.bullets ol, section.steps ol {
    box-sizing: border-box; width: 96%; max-width: none;
    margin: 0 auto; padding: 0; list-style: none;
    display: flex; flex-direction: column; gap: 14px;
    counter-reset: step;
  }
  section.bullets li, section.steps li {
    margin: 0; padding: 20px 15px; font-size: 34px; line-height: 1.4;
    background: #f8fafc; border-left: 0; border-radius: 4px;
  }
  section.bullets ul li { position: relative; padding-left: 30px; }
  section.bullets ul li::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0;
    width: 5px; background: #174a87; border-radius: 4px;
  }
  section.steps li { display: flex; align-items: center; gap: 24px; font-size: 33px; font-weight: 700; background: #f1f5f9; border-left: 0; }
  section.future {
  justify-content: flex-start;
  padding-top: 150px;
  }
  /* 分析の流れ：タイトル領域と項目を分離し、5項目を均等に配置 */
  section.steps { justify-content: flex-start; padding-top: 120px; }
  section.steps ol { gap: 12px; height: auto; }
  section.steps li { box-sizing: border-box; min-height: 68px; padding: 12px 20px; line-height: 1.25; }
  section.steps li, section.bullets ol li { counter-increment: step; }
  section.steps li::before, section.bullets ol li::before { content: '0' counter(step); color: #174a87; font-size: 36px; font-weight: 800; min-width: 58px; }
  /* 番号付き箇条書きは左ボーダーと番号の表示領域を分離 */
  section.bullets ol li {
    display: flex; align-items: center; gap: 20px;
    border-left: 0; padding: 1px 25px;
  }
  section.bullets ol li::before {
    display: block; flex: 0 0 58px; margin-right: 0;
  }

  /* 数値強調ページの見出しは左寄せで統一 */
  section.metric h1 { text-align: left; }

  /* 提案パートはタイトル下から配置し、中央寄りになりすぎないようにする */
  section.proposal { justify-content: flex-start; padding-top: 0px; }
  section.proposal h1 { text-align: left; }
  section.proposal table { width: 92%; margin-left: 0; margin-right: auto; }
  section.proposal .takeaway,
  section.proposal .note { width: 92%; margin-left: 0; margin-right: auto; text-align: center; }

  /* KPI */
  section.kpi { text-align: center; }
  section.kpi table { table-layout: fixed; margin: 10px auto; }
  section.kpi td { font-size: 44px; font-weight: 800; color: #174a87; padding: 16px 8px; }
  section.kpi th { font-size: 27px; }

  /* 数値強調 */
  section.metric { text-align: center; }
  section.metric h2 { font-size: 84px; margin: 0 0 24px; line-height: 1.2; text-align: center; }
  section.metric p { font-size: 30px; text-align: center; margin: 10px auto; }
  section.metric .takeaway { margin-top: 26px; }

  /* グラフ */
  section.chart { text-align: center; align-items: center; }
  section.chart h1 { font-size: 42px; text-align: left; }
  section.chart img { max-width: 100%; max-height: 410px; }
  section.chart p { width: 100%; margin: 10px auto 0; font-size: 30px; text-align: center; }

  /* 2カラム比較 */
  section.dual table { table-layout: fixed; }
  section.dual td { width: 50%; padding: 3px 24px; font-size: 32px; line-height: 1.5; }

  /* まとめ */
  section.statement { gap: 18px; }
  section.statement p {
    box-sizing: border-box; width: 96%; margin: 5 auto; padding: 20px 24px;
    font-size: 34px; line-height: 1.4; background: #f8fafc;
    border-left: 5px solid #174a87; border-radius: 4px;
  }
  section.statement p:last-child { background: none; border-left: 0; padding: 8px 0; text-align: center; font-size: 30px; color: #475569; }
footer: "RFM顧客分析｜公開学習用データ"
---

<!-- _class: cover -->
<!-- _paginate: false -->

# RFM分析による顧客特性の把握と販売促進施策の提案

Python × SQL × Customer Analytics

データサイエンス100本ノックを用いた自主学習

2026年12月｜実企業からの依頼ではありません

---

<!-- _class: agenda -->

# 目次

1. 分析の背景・目的
2. 現状の把握
3. RFM分析・顧客分類
4. 分析結果・考察
5. 改善提案
6. 今後の課題・まとめ

---

<!-- _class: bullets -->

# ① 分析の背景・目的

<p class="lead">小売事業の売上向上を想定</p>

- 顧客の購入行動を把握する
- 顧客層ごとの売上貢献度を比較する
- **販売促進の対象を選定する**

---

# 使用データ

| 項目       | 内容                      |
| ---------- | ------------------------- |
| データ     | 100本ノック / receipt.csv |
| 対象期間   | 2017/01〜2019/10          |
| 購入明細   | 104,681件                 |
| 分析基準日 | 2019/10/31                |

<p class="note">公開学習用データを使用</p>

---

<!-- _class: steps -->

# 分析の流れ

1. データ取得・前処理（SQL / pandas）
2. 基礎集計・購入行動の確認
3. RFMスコア・顧客分類（NumPy）
4. 可視化・考察（Matplotlib）
5. **販売促進施策の提案**

---

<!-- _class: kpi -->

# ② 現状：会員購入データ

| 購入会員数 | 会員累計購入金額 | 購入回数 |
| ---------- | ---------------- | -------- |
| 8,306人    | 2,116.2万円      | 32,841回 |

| 平均購入回数 | 平均経過日数 |
| ------------ | ------------ |
| 3.95回       | 306.29日     |

<p class="note">非会員を除外・購入単位を整理</p>

---

<!-- _class: chart -->

# 購入回数が1回の顧客は約33%

![height:410px](images/purchase_count_distribution.png)

**2,740人（32.99%）** が1回のみ購入

---

<!-- _class: compact -->

# 最終購入からの経過日数

| 経過日数   | 顧客数 |     構成比 |
| ---------- | -----: | ---------: |
| 0〜30日    |    943 |     11.35% |
| 31〜90日   |  1,353 |     16.29% |
| 91〜180日  |  1,399 |     16.84% |
| 181〜365日 |  1,842 |     22.18% |
| 366日以上  |  2,769 | **33.34%** |

<p class="takeaway">181日以上購入記録なし：55.51%</p>

---

<!-- _class: bullets -->

# ③ なぜRFM分析を行うのか

<p class="lead">購入回数だけでは、最近の購入状況は分からない。</p>

| 指標         | 評価する内容           |
| ------------ | ---------------------- |
| R：Recency   | 最終購入からの経過日数 |
| F：Frequency | 購入回数               |
| M：Monetary  | 累計購入金額           |

<p class="takeaway">3つの指標で顧客の特徴を把握する</p>

---

<!-- _class: compact -->

# RFMスコアの設定

| スコア |  R（日） | F（回） |      M（円） |
| -----: | -------: | ------: | -----------: |
|      5 |    0〜60 |   8以上 |    4,289以上 |
|      4 |  61〜153 |    4〜7 | 2,269〜4,288 |
|      3 | 154〜300 |       3 | 1,032〜2,268 |
|      2 | 301〜558 |       2 |   447〜1,031 |
|      1 |  559以上 |       1 |      446以下 |

<p class="note">分位点を基に1〜5で評価</p>

---

<!-- _class: compact -->

# 6種類の顧客に分類

| 顧客層       | R        | F     | M     |
| ------------ | -------- | ----- | ----- |
| 優良顧客     | 4以上    | 4以上 | 4以上 |
| 継続利用顧客 | 3以上    | 3以上 | 任意  |
| 育成対象顧客 | 4以上    | 2以下 | 任意  |
| 離脱懸念顧客 | 2以下    | 4以上 | 4以上 |
| 休眠顧客     | 2以下    | 2以下 | 2以下 |
| その他       | 上記以外 | —     | —     |

<p class="note">上から順に判定する独自の分類基準</p>

---

<!-- _class: chart -->

# ④ 休眠顧客が最大の顧客層

![height:410px](images/segment_customer_count.png)

休眠顧客：**2,004人（24.13%）**

---

<!-- _class: chart -->

# 優良顧客の累計購入金額が最大

![height:410px](images/segment_total_sales.png)

優良顧客：**約1,094.9万円**

---

<!-- _class: chart -->

# 約41%の顧客が約74%の売上を占める

![height:410px](images/segment_ratio_comparison.png)

優良・継続利用顧客の売上構成比：**73.94%**

---

<!-- _class: chart -->

# 顧客層ごとに購入行動が異なる

![height:410px](images/segment_scatter.png)

<p class="note">各点はセグメントの平均値</p>

---

<!-- _class: metric -->

# 育成対象顧客：継続購入の促進

## **850人**

平均購入回数 1.50回 ／ 平均経過日数 76.36日

顧客構成比 10.23% ／ 売上構成比 3.86%

<p class="takeaway">比較的最近購入している顧客の次回購入を促す</p>

---

<!-- _class: metric -->

# 離脱懸念顧客：再購入の促進

## **約1.64倍**

1人あたり累計購入金額の全会員平均との比較

255人 ／ 売上構成比 5.04%

<p class="takeaway">過去の購入実績を基に再購入施策を検討</p>

---

# 離脱懸念顧客の詳細

| 経過日数   | 顧客数 | 1人平均累計額 |
| ---------- | -----: | ------------: |
| 301〜365日 |   82人 |    4,399.82円 |
| 366〜730日 |  164人 |    4,079.54円 |
| 731日以上  |    9人 |    3,970.22円 |

<p class="takeaway">2年以内の246人（96.47%）を主な候補に</p>

---

# 考察：顧客層ごとに施策を変える

| 顧客層     | 特徴                 | 施策の方向性     |
| ---------- | -------------------- | ---------------- |
| 優良・継続 | 売上の約74%          | 維持・購入拡大   |
| 育成       | 最近購入・少ない回数 | 継続購入         |
| 離脱懸念   | 過去の購入実績       | 再購入           |
| 休眠       | 多人数・低い売上比率 | 費用対効果の検証 |

<p class="takeaway">育成対象顧客を第一候補とする</p>

---

<!-- _class: proposal bullets -->

# ⑤ 販売促進施策の優先順位

1. **育成対象顧客**：継続購入の促進
2. 継続利用顧客：購入回数・金額の向上
3. 離脱懸念顧客：再購入の促進
4. 優良顧客：既存の購入行動を維持

<p class="note">優良顧客の維持は並行して実施</p>

---

<!-- _class: proposal steps -->

# 提案：商品構成の改善

1. 育成・継続利用顧客への希望商品調査
2. 顧客需要に応じた商品構成の検討
3. **次回購入・継続購入の促進**

---

<!-- _class: proposal dual -->

# 提案：再購入促進と顧客維持

| 離脱懸念顧客                       | 優良顧客                         |
| ---------------------------------- | -------------------------------- |
| 経過期間に応じた再購入キャンペーン | 購入行動の変化・顧客満足度の把握 |

<p class="takeaway">再購入の促進と既存顧客の維持を並行する</p>

---

<!-- _class: proposal -->

# 施策の効果を確認する

| 対象       | 評価指標                     |
| ---------- | ---------------------------- |
| 育成・継続 | リピート率・購入回数・金額   |
| 離脱懸念   | 再購入率                     |
| 全体       | セグメント移行率・費用対効果 |

<p class="takeaway">評価期間・比較群を事前に設定する</p>

---

<!-- _class: bullets future -->

# ⑥ 今後の課題

- 初回購入日・会員登録日の確認
- 購入間隔・商品別購入傾向の分析
- コホート分析による継続状況の把握
- 施策実施後の効果検証

<p class="note">購入履歴だけでは実際の離脱理由は分からない</p>

---

<!-- _class: statement -->

# まとめ

購入行動の違いを起点にRFM分析を実施

顧客層ごとの売上貢献度・特徴を把握

**育成対象顧客の継続購入を主軸に施策を提案**

今後は追加分析と効果測定へ

---

<!-- _class: bullets -->

# 参考資料・詳細解説

- データサイエンス100本ノック（構造化データ加工編）
- デジタル庁 ダッシュボードデザインの実践ガイドブック
- policy-dashboard-assets

<p class="takeaway">詳細な分析手順・考察・出典はREADME.mdへ</p>
