# -*- coding: utf-8 -*-
import os

# OBS WebSocket 5.x 接続設定
# 環境変数から設定を読み込みます。未設定の場合はデフォルト値を使用します。
OBS_HOST = os.environ.get("OBS_HOST", "localhost")
OBS_PORT = int(os.environ.get("OBS_PORT", 4455))
OBS_PASSWORD = os.environ.get("OBS_PASSWORD", "your_password_here")

# 監視設定
MONITOR_INTERVAL = 2  # 監視の実行間隔（秒）
LOG_FILE_PATH = os.path.join("logs", "health_errors.json")

# 健全性判定しきい値
THRESHOLD_DROP_PERCENT = 0.5   # ドロップフレーム率（%）。これを超えると警告
THRESHOLD_MIN_FPS = 55.0        # FPS。これより低くなると警告
THRESHOLD_MIN_BITRATE_KBPS = 3000  # ビットレート（kbps）。これより低くなると重大警告
