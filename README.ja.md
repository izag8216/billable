<p align="center">
  <img src="docs/header.svg" alt="billable - Time Tracker + Billing Calculator" width="800">
</p>

<p align="center">
  <strong>フリーランス・個人事業主向け プロジェクト単位タイムトラッカー＋請求計算</strong>
</p>

<p align="center">
  <a href="README.md">English</a> | <strong>日本語</strong>
</p>

<p align="center">
  <a href="https://github.com/izag8216/billable"><img src="https://img.shields.io/badge/GitHub-izag8216%2Fbillable-181717?style=flat-square&logo=github" alt="GitHub"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

---

## なぜ billable?

フリーランスや個人事業主は、複数プロジェクトを異なる時間単価で並行管理します。Watson はタイムトラッキングのみで請求計算を明確に除外。timetrace や trackie も同様。**billable** がこの隙間を埋めます: 時間追跡と収益計算を1つのCLIで、クラウド不要。

## 特徴

- プロジェクト単位のタイマー（時間単価設定可能）
- 多通貨対応（JPY, USD, EUR 等）
- プロジェクト切替時の自動ストップ
- 週次・月次請求レポート（rich整形）
- CSV/JSONエクスポート（会計ソフト連携）
- SQLite完全ローカル保存 -- クラウド不要、登録不要

## インストール

```bash
pip install billable
# または
pipx install billable
```

## クイックスタート

```bash
# タイマー開始
billable start --project wiki --rate 5000

# 現在のセッション確認
billable status

# 別プロジェクトに切替（現在のセッションは自動停止）
billable switch --project game-dev --rate 3000

# 停止
billable stop --note "API統合完了"

# 月次レポート
billable report --month 2026-04

# CSV エクスポート
billable export --from 2026-04-01 --to 2026-04-30 --format csv > april.csv
```

## コマンド一覧

| コマンド | 説明 |
|---------|------|
| `billable start -p <名前> -r <単価>` | タイマー開始 |
| `billable stop [-n メモ]` | タイマー停止 |
| `billable switch -p <名前> -r <単価>` | 現在を停止→新規開始 |
| `billable status` | 実行中セッション情報 |
| `billable report [-m YYYY-MM \| --week]` | 請求レポート |
| `billable export [--from --to --format]` | セッションエクスポート |
| `billable log` | 最近のセッション一覧 |
| `billable project list` | プロジェクト一覧 |
| `billable project set-rate <名前> <単価>` | 単価変更 |

## 設定

`~/.billable/config.toml` に保存:

```toml
[defaults]
currency = "JPY"
rate = 0

[database]
path = "~/.billable/billable.db"
```

## ライセンス

MIT License - [LICENSE](LICENSE) を参照
