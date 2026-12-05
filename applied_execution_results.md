# 応用編（パストラバーサル検知ファザー）ステップ別実行結果まとめ

- **実行環境**: Python 3.12.16 (Linux)
- **実行日時**: 2026-12-06
- **対象脆弱性**: パストラバーサル（CWE-22 / 不完全なサニタイズ実装）

---

## Step 1: ターゲット関数の実装

- **対象ファイル**: `applied_step1_target.py`
- **目的**: 段階的なバリデーションの奥に「1回だけの `replace("../", "")`」を持つダウンロードパス解決関数を作成し、例外を出さずに危険なパスを返すことを確認する。

### 実行コマンド
```bash
python3 applied_step1_target.py
```

### 実行結果
```text
BASE_DIR = /var/www/public

  [正常な入力] 入力='report.txt'         -> 戻り値='/var/www/public/report.txt'
  [サブディレクトリ] 入力='docs/readme.txt'    -> 戻り値='/var/www/public/docs/readme.txt'
  [空文字（拒否）] 入力=''                   -> 戻り値=None
  [絶対パス（拒否）] 入力='/etc/passwd.txt'    -> 戻り値=None
  [許可外の拡張子（拒否）] 入力='image.png'          -> 戻り値=None
  [単純な ../（除去される）] 入力='../secret.txt'      -> 戻り値='/var/www/public/secret.txt'
  [二重の ....//（すり抜ける！）] 入力='....//secret.txt'   -> 戻り値='/var/www/public/../secret.txt'
```

---

## Step 2: セキュリティ・オラクルの実装

- **対象ファイル**: `applied_step2_oracle.py`
- **目的**: 例外が発生しなくても、`Path.resolve()` と `Path.is_relative_to()` によって公開ディレクトリ外への逸脱を検知できることを確認する。

### 実行コマンド
```bash
python3 applied_step2_oracle.py
```

### 実行結果
```text
許可ディレクトリ: /var/www/public

  [安全]       入力='report.txt'                 -> 正規化後=/var/www/public/report.txt
  [安全]       入力='docs/readme.txt'            -> 正規化後=/var/www/public/docs/readme.txt
  [安全]       入力='../secret.txt'              -> 正規化後=/var/www/public/secret.txt
  [脆弱性あり!] 入力='....//secret.txt'           -> 正規化後=/var/www/secret.txt
  [安全]       入力='docs/../../secret.txt'      -> 正規化後=/var/www/public/docs/secret.txt
  [脆弱性あり!] 入力='....//public_other/leak.txt' -> 正規化後=/var/www/public_other/leak.txt
```

---

## Step 3: ファザー側の拡張部品の実装

- **対象ファイル**: `applied_step3_fuzzer_parts.py`
- **目的**: 初期シード・簡易辞書（`PATH_TOKENS`）・1〜3回のスタック変異・戻り値対応カバレッジ計測が単体で動作することを確認する。

### 実行コマンド
```bash
python3 applied_step3_fuzzer_parts.py
```

### 実行結果
```text
--- 1. 簡易辞書付き mutate() の動作確認 ---
  1回目: 'report.txt' -> 'repoFt..txttx0'
  2回目: 'report.txt' -> 'report../.txct'
  3回目: 'report.txt' -> 'reportf.txt'
  4回目: 'report.txt' -> 'reprt.tZ'
  5回目: 'report.txt' -> 'r)e*ort7txt'
  6回目: 'report.txt' -> '.txtreport.txt'
  7回目: 'report.txt' -> 'repJo.txtEt.txt'

--- 2. 戻り値付き run_with_coverage() の動作確認 ---
  入力=''                 -> 行=[11, 12] / 例外=None / 戻り値=None
  入力='image.png'        -> 行=[11, 15, 16] / 例外=None / 戻り値=None
  入力='report.txt'       -> 行=[11, 15, 19, 20, 24] / 例外=None / 戻り値='/var/www/public/report.txt'
  入力='../secret.txt'    -> 行=[11, 15, 19, 20, 21, 24] / 例外=None / 戻り値='/var/www/public/secret.txt'
  入力='....//secret.txt' -> 行=[11, 15, 19, 20, 21, 24] / 例外=None / 戻り値='/var/www/public/../secret.txt'
```

### ポイント
- `'report.txt'`（行 `[11, 15, 19, 20, 24]`）から `'../secret.txt'`（行 `[11, 15, 19, 20, 21, 24]`）で、サニタイズ処理の行 `21` が新規カバレッジとして検知される。

---

## Step 4: Greybox ファザーの統合と再現性テスト

- **対象ファイル**: `applied_step4_greybox_web.py`
- **目的**: 全ステップを結合し、上限 100,000 回 × 5 回連続実行で安定してパストラバーサルを検知できるか確認する。

### 実行コマンド
```bash
python3 applied_step4_greybox_web.py
```

### 実行結果
```text
=== 1. 詳細ログ付きで1回実行 ===
[新カバレッジ]     1回目: 行=[21] シード追加='re../pott/.txt' (コーパス数=3)
[新カバレッジ]     4回目: 行=[16] シード追加='docs/re..adme.tx../t' (コーパス数=4)
[新カバレッジ]   186回目: 行=[12] シード追加='/report.txt' (コーパス数=5)
[Vulnerability!] 579回目 (0.033秒) 入力='..//repor#t.txt' -> 解決後パス=/repor#t.txt

=== 2. 再現性テスト（上限 100,000回 × 5回実行） ===
  Run 1: 発見! 入力='..//epoCt.txt'          -> /epoCt.txt | 試行=12,568回 | 時間=0.664秒
  Run 2: 発見! 入力='..//docC/readme.txt'    -> /docC/readme.txt | 試行=   982回 | 時間=0.057秒
  Run 3: 発見! 入力='....//docs/readme.txt'  -> /var/www/docs/readme.txt | 試行= 1,982回 | 時間=0.105秒
  Run 4: 発見! 入力='..//docs/../readme.txt' -> /docs/readme.txt | 試行=   368回 | 時間=0.023秒
  Run 5: 発見! 入力='..//docs/reame.txt'     -> /docs/reame.txt | 試行=    98回 | 時間=0.006秒
  -> 成功率: 5/5 | 平均試行回数: 3,199.6回 | 平均時間: 0.171秒
```

### 発見された2種類のバイパスパターン
1. **`....//` パターン**（Run 3: `'....//docs/readme.txt'` → `/var/www/docs/readme.txt`）
   - 内側の `../` だけが1回の `replace()` で除去され、外側の文字が結合して `../` が復活する。
2. **`..//` パターン**（Run 1, 2, 4, 5: `'..//...'` → `/...`）
   - 先頭の `../` が除去されると `/` 始まりの絶対パスが残り、Python の `os.path.join(BASE_DIR, "/...")` の仕様によってベースディレクトリが無視される。

---

## 完成版: 単一スクリプト版（`applied_web_fuzzer.py`）

- **対象ファイル**: `applied_web_fuzzer.py`（115行・Python標準ライブラリのみ）
- **目的**: 1ファイル単体で完結して動作することを確認する。

### 実行コマンド
```bash
python3 applied_web_fuzzer.py
```

### 実行結果
```text
[新カバレッジ]     1回目: 行=[19] シード追加='docs/r%adme.fxt'
[新カバレッジ]     8回目: 行=[22] シード追加='report../.txt'
[新カバレッジ]    65回目: 行=[17] シード追加='/repoSrt.tt'
[Vulnerability!] 34690回目 (1.690秒) 入力='..//report./.txt' -> 解決後パス=/report./.txt
```
