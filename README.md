# OBS Stream Health Monitor

OBS Studio の配信健全性をリアルタイムに監視し、異常検知時に LLM（Codex/GPT）が解析しやすい構造化 JSON ログを自動生成する Python ツールです。

## 主な機能
- OBS Studio の配信ステータス（ビットレート、ドロップフレーム数、FPS）を定期的に取得して監視
- 閾値判定による配信健全性の評価
- 異常検知時にタイムスタンプ、エラーの種類、詳細なメトリクスを含むクリーンな JSON ログ（`logs/health_errors.json`）を出力
- OBS Studio が動作していなくても挙動をテストできる**モックモード**を搭載

---

## ディレクトリ構造
```text
obs-stream-health-analytics/
├── config.py                 # 接続情報やしきい値の設定
├── monitor.py                # 監視および判定メインロジック
├── requirements.txt          # 依存パッケージ定義
├── .gitignore                # Git管理除外設定
└── utils/
    └── log_writer.py         # 構造化JSONログ書き込み処理
```

---

## インストール方法

1. リポジトリをクローンまたはダウンロードします。
2. 依存パッケージをインストールします：
   ```bash
   pip install -r requirements.txt
   ```

---

## 設定方法

[config.py](config.py) を直接編集するか、環境変数を設定して OBS Studio との接続設定および判定しきい値を調整します。

### 環境変数
- `OBS_HOST`: OBS WebSocket サーバーのホスト名 (デフォルト: `localhost`)
- `OBS_PORT`: OBS WebSocket サーバーのポート番号 (デフォルト: `4455`)
- `OBS_PASSWORD`: OBS WebSocket サーバーのパスワード

---

## 使用方法

### 1. テスト（モックモード）での実行
OBS Studio を起動・接続することなく、ダミーデータを使用して動作および JSON ログ出力をテストします。
```bash
python monitor.py --mock
```

### 2. 本番（実機監視モード）での実行
OBS Studio を起動し、配信中の状態で実行します。
```bash
python monitor.py
```
実行後、異常が検知されると自動的に `logs/health_errors.json` に構造化データが蓄積されます。
