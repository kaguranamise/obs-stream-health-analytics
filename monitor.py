# -*- coding: utf-8 -*-
import time
import sys
import argparse

# obsws-pythonライブラリをインポート（実際の接続時に使用）
try:
    # pyrefly: ignore [missing-import]
    import obsws_python as obs
except ImportError:
    obs = None

from config import (
    OBS_HOST,
    OBS_PORT,
    OBS_PASSWORD,
    MONITOR_INTERVAL,
    THRESHOLD_DROP_PERCENT,
    THRESHOLD_MIN_FPS,
    THRESHOLD_MIN_BITRATE_KBPS
)
from utils.log_writer import log_health_error

def get_obs_stream_status_mock(step: int) -> dict:
    """
    テスト用のモックデータを生成する関数。
    """
    if step < 3:
        # 正常な配信状態
        return {
            "outputActive": True,
            "outputDuration": step * 2,
            "outputCongestion": 0.0,
            "outputBytes": 1500000 * step,
            "outputSkippedFrames": 0,
            "outputTotalFrames": step * 120,
            "current_bitrate_kbps": 6000,
            "fps": 60.0
        }
    elif step == 3:
        # ドロップフレームが発生している状態
        return {
            "outputActive": True,
            "outputDuration": 6,
            "outputCongestion": 0.2,
            "outputBytes": 4500000,
            "outputSkippedFrames": 10,  # 10 / 360 = 2.78% ドロップ（閾値 0.5% 超）
            "outputTotalFrames": 360,
            "current_bitrate_kbps": 5800,
            "fps": 59.8
        }
    elif step == 4:
        # ビットレートとFPSが低下している状態
        return {
            "outputActive": True,
            "outputDuration": 8,
            "outputCongestion": 0.9,
            "outputBytes": 4800000,
            "outputSkippedFrames": 12,
            "outputTotalFrames": 480,
            "current_bitrate_kbps": 1800,  # 閾値 3000kbps 未満
            "fps": 48.5  # 閾値 55.0fps 未満
        }
    else:
        # 配信停止中
        return {
            "outputActive": False,
            "outputDuration": 0,
            "outputCongestion": 0.0,
            "outputBytes": 0,
            "outputSkippedFrames": 0,
            "outputTotalFrames": 0,
            "current_bitrate_kbps": 0,
            "fps": 0.0
        }

def check_health(status: dict):
    """
    配信ステータスをチェックし、異常判定を行う。
    """
    if not status.get("outputActive", False):
        print("配信はアクティブではありません。")
        return

    total_frames = status.get("outputTotalFrames", 0)
    skipped_frames = status.get("outputSkippedFrames", 0)
    bitrate = status.get("current_bitrate_kbps", 0)
    fps = status.get("fps", 0.0)

    # ドロップフレーム率の計算
    drop_percentage = 0.0
    if total_frames > 0:
        drop_percentage = (skipped_frames / total_frames) * 100

    metrics = {
        "dropped_frames": skipped_frames,
        "total_frames": total_frames,
        "drop_percentage": round(drop_percentage, 2),
        "current_bitrate_kbps": bitrate,
        "fps": round(fps, 2)
    }

    # ドロップフレーム率のチェック
    if drop_percentage > THRESHOLD_DROP_PERCENT:
        log_health_error(
            error_type="dropped_frames",
            severity="warning",
            metrics=metrics,
            description=f"ドロップフレームを検知しました: {drop_percentage:.2f}% (閾値: {THRESHOLD_DROP_PERCENT}%)"
        )

    # ビットレートのチェック
    if bitrate < THRESHOLD_MIN_BITRATE_KBPS:
        log_health_error(
            error_type="low_bitrate",
            severity="critical",
            metrics=metrics,
            description=f"ビットレートの著しい低下を検知しました: {bitrate} kbps (閾値: {THRESHOLD_MIN_BITRATE_KBPS} kbps)"
        )

    # FPSのチェック
    if fps < THRESHOLD_MIN_FPS:
        log_health_error(
            error_type="low_fps",
            severity="warning",
            metrics=metrics,
            description=f"FPSの低下を検知しました: {fps:.1f} fps (閾値: {THRESHOLD_MIN_FPS} fps)"
        )

def run_mock_mode():
    """
    モックデータを使用したテスト実行モード。
    """
    print("=== モックモードで監視を開始します ===")
    for step in range(1, 6):
        print(f"\n--- 監視ステップ {step} ---")
        status = get_obs_stream_status_mock(step)
        check_health(status)
        time.sleep(1)
    print("\n=== モックモードでの監視が終了しました ===")

def run_live_mode():
    """
    実際の OBS WebSocket に接続して監視を行うモード。
    """
    if obs is None:
        print("エラー: obsws-python がインストールされていません。")
        print("pip install -r requirements.txt を実行してください。")
        sys.exit(1)

    print(f"OBS WebSocket ({OBS_HOST}:{OBS_PORT}) に接続しています...")
    try:
        # OBS WebSocket 5.x 接続クライアントの初期化
        client = obs.ReqClient(host=OBS_HOST, port=OBS_PORT, password=OBS_PASSWORD)
        print("接続完了。監視を開始します（Ctrl+C で終了）...")
    except Exception as e:
        print(f"接続に失敗しました: {e}")
        print("OBS Studioが起動しており、WebSocketサーバーが有効になっているか確認してください。")
        sys.exit(1)

    try:
        while True:
            # 配信ステータスを取得 (OBS WebSocket 5.x GetStreamStatus API)
            response = client.get_stream_status()
            
            # レスポンスデータを安全にパース
            status = {
                "outputActive": getattr(response, "output_active", False),
                "outputDuration": getattr(response, "output_duration", 0),
                "outputCongestion": getattr(response, "output_congestion", 0.0),
                "outputBytes": getattr(response, "output_bytes", 0),
                "outputSkippedFrames": getattr(response, "output_skipped_frames", 0),
                "outputTotalFrames": getattr(response, "output_total_frames", 0),
                # ビットレート（bpsをkbpsに変換）
                "current_bitrate_kbps": int(getattr(response, "output_bitrate", 0) / 1000) if getattr(response, "output_bitrate", 0) else 0,
            }

            # 5.x での追加の統計（FPSなど）の取得
            try:
                stats_response = client.get_stats()
                status["fps"] = getattr(stats_response, "active_fps", 60.0)
            except Exception:
                status["fps"] = 60.0  # 取得失敗時はデフォルトで60とする

            check_health(status)
            time.sleep(MONITOR_INTERVAL)
    except KeyboardInterrupt:
        print("\n監視を停止しました。")
    except Exception as e:
        print(f"\n監視中にエラーが発生しました: {e}")
    finally:
        # クライアントの終了処理（必要に応じて追加）
        pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OBS Stream Health Monitor")
    parser.add_argument("--mock", action="store_true", help="OBSに接続せずモックデータで動作確認を行います。")
    args = parser.parse_args()

    if args.mock:
        run_mock_mode()
    else:
        run_live_mode()
