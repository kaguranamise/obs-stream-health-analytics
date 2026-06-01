# OBS Stream Health Monitor

[English](#english) | [日本語](#日本語-japanese)

---

## English

A Python-based tool designed to monitor the streaming health of OBS Studio in real time. It automatically generates structured JSON logs that are optimized for analysis by LLMs (e.g., Codex/GPT) when stream anomalies are detected.

### Key Features
- Monitors OBS Studio stream status (bitrate, dropped frames, FPS) at regular intervals.
- Evaluates stream health based on defined thresholds.
- Outputs structured JSON logs (`logs/health_errors.json`) containing timestamps, error types, and detailed metrics when an anomaly is detected.
- Includes a **Mock Mode** to test the tool's behavior and JSON logging without running or connecting to OBS Studio.

### Project Structure
```text
obs-stream-health-analytics/
├── config.py                 # Connection settings and threshold configuration
├── monitor.py                # Main monitoring and validation logic
├── requirements.txt          # Dependency package definitions
├── .gitignore                # Git ignore configuration
└── utils/
    └── log_writer.py         # Structured JSON log writing utility
```

### Installation

1. Clone or download the repository.
2. Install dependency packages:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

Edit [config.py](config.py) directly or set environment variables to adjust connection settings and thresholds.

#### Environment Variables
- `OBS_HOST`: OBS WebSocket server hostname (Default: `localhost`)
- `OBS_PORT`: OBS WebSocket server port (Default: `4455`)
- `OBS_PASSWORD`: OBS WebSocket server password

### Usage

#### 1. Running in Test (Mock) Mode
Tests the application behavior and JSON logging using simulated metrics without running OBS Studio.
```bash
python monitor.py --mock
```

#### 2. Running in Live (Production) Mode
Run the tool while OBS Studio is running and actively streaming.
```bash
python monitor.py
```
Logs will be appended to `logs/health_errors.json` whenever stream anomalies occur.

---

## 日本語 (Japanese)

OBS Studio の配信健全性をリアルタイムに監視し、異常検知時に LLM（Codex/GPT）が解析しやすい構造化 JSON ログを自動生成する Python ツールです。

### 主な機能
- OBS Studio の配信ステータス（ビットレート、ドロップフレーム数、FPS）を定期的に取得して監視
- 閾値判定による配信健全性の評価
- 異常検知時にタイムスタンプ、エラーの種類、詳細なメトリクスを含むクリーンな JSON ログ（`logs/health_errors.json`）を出力
- OBS Studio が動作していなくても挙動をテストできる**モックモード**を搭載

---

### ディレクトリ構造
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

### インストール方法

1. リポジトリをクローンまたはダウンロードします。
2. 依存パッケージをインストールします：
   ```bash
   pip install -r requirements.txt
   ```

---

### 設定方法

[config.py](config.py) を直接編集するか、環境変数を設定して OBS Studio との接続設定および判定しきい値を調整します。

#### 環境変数
- `OBS_HOST`: OBS WebSocket サーバーのホスト名 (デフォルト: `localhost`)
- `OBS_PORT`: OBS WebSocket サーバーのポート番号 (デフォルト: `4455`)
- `OBS_PASSWORD`: OBS WebSocket サーバーのパスワード

---

### 使用方法

#### 1. テスト（モックモード）での実行
OBS Studio を起動・接続することなく、ダミーデータを使用して動作および JSON ログ出力をテストします。
```bash
python monitor.py --mock
```

#### 2. 本番（実機監視モード）での実行
OBS Studio を起動し、配信中の状態で実行します。
```bash
python monitor.py
```
実行後、異常が検知されると自動的に `logs/health_errors.json` に構造化データが蓄積されます。
