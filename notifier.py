"""デスクトップ通知モジュール"""

import subprocess
import sys


def send_desktop_notification(title: str, message: str) -> None:
    """デスクトップ通知を送信する（Linux/Mac対応）"""
    platform = sys.platform

    if platform == "linux":
        _notify_linux(title, message)
    elif platform == "darwin":
        _notify_mac(title, message)
    else:
        print(f"\n{'='*50}")
        print(f"[通知] {title}")
        print(f"{'='*50}")
        print(message)
        print(f"{'='*50}\n")


def _notify_linux(title: str, message: str) -> None:
    """Linux (notify-send) で通知を送信する"""
    try:
        subprocess.run(
            ["notify-send", "--urgency=normal", "--expire-time=0", title, message],
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        try:
            from plyer import notification
            notification.notify(
                title=title,
                message=message[:256],
                app_name="今日の予定アシスタント",
                timeout=0,
            )
        except ImportError:
            print(f"\n[{title}]\n{message}\n")


def _notify_mac(title: str, message: str) -> None:
    """macOS で通知を送信する"""
    safe_message = message.replace('"', '\\"').replace("'", "\\'")
    safe_title = title.replace('"', '\\"').replace("'", "\\'")
    script = f'display notification "{safe_message}" with title "{safe_title}"'
    try:
        subprocess.run(["osascript", "-e", script], check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"\n[{title}]\n{message}\n")


def print_daily_report(events: list[dict], short_summary: str, full_advice: str) -> None:
    """ターミナルに今日のレポートを表示する"""
    print("\n" + "="*60)
    print("  今日の予定アシスタント")
    print("="*60)

    if events:
        print("\n【今日のスケジュール】")
        for event in events:
            print(f"  {event['time']:>14}  {event['summary']}")
            if event.get("location"):
                print(f"  {'':>14}  📍 {event['location']}")
    else:
        print("\n今日の予定はありません。")

    print(f"\n【AIアドバイス】\n{full_advice}")
    print("="*60 + "\n")
