# -*- coding: utf-8 -*-
import os
import json
from datetime import datetime
from config import LOG_FILE_PATH

def log_health_error(error_type: str, severity: str, metrics: dict, description: str):
    """
    配信健全性の異常ログを構造化データとして保存する。
    LLMが解析しやすいように一貫したスキーマを保持する。
    
    引数:
        error_type (str): エラーの種類 (例: 'dropped_frames', 'low_bitrate', 'low_fps')
        severity (str): 深刻度 (例: 'warning', 'critical')
        metrics (dict): 現在のメトリクス（ドロップフレーム数、総フレーム数、FPS、ビットレートなど）
        description (str): エラーの詳細説明（人間用のメッセージ）
    """
    # ログ出力先ディレクトリの自動作成
    log_dir = os.path.dirname(LOG_FILE_PATH)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    # ログデータ構造体の作成（ISO 8601 UTCタイムスタンプ）
    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "error_type": error_type,
        "severity": severity,
        "metrics": metrics,
        "description": description
    }

    logs = []
    # 既存のログが存在する場合は読み込む
    if os.path.exists(LOG_FILE_PATH):
        try:
            with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
                logs = json.load(f)
        except json.JSONDecodeError:
            # 破損しているなどの場合は新規リストとして初期化
            logs = []

    # ログの追記
    logs.append(log_entry)

    # インデントを揃えてファイルへ保存（LLMが読み込みやすいよう整形）
    with open(LOG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    # コンソール出力（監視中の視認性向上）
    print(f"[{log_entry['timestamp']}] [{severity.upper()}] {error_type}: {description}")
