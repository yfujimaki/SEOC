"""
今日の予定アシスタント
毎朝8:00にGoogle Calendarの予定をClaude AIで分析し、デスクトップ通知で配信します。
"""

import os
import sys
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

import schedule
import time
from dotenv import load_dotenv

from google_calendar import get_todays_events
from ai_advisor import generate_daily_advice
from notifier import send_desktop_notification, print_daily_report

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_daily_check() -> None:
    """今日の予定を取得・分析して通知する"""
    timezone = os.getenv("TIMEZONE", "Asia/Tokyo")
    logger.info("今日の予定を取得中...")

    try:
        events = get_todays_events(timezone)
        logger.info(f"{len(events)}件の予定を取得しました")

        logger.info("Claude AIで分析中...")
        short_summary, full_advice = generate_daily_advice(events, timezone)

        today = datetime.now(ZoneInfo(timezone)).strftime("%m/%d")
        notification_title = f"今日の予定 ({today}) - {short_summary}"

        send_desktop_notification(notification_title, full_advice[:500])
        print_daily_report(events, short_summary, full_advice)

        logger.info("通知を送信しました")

    except FileNotFoundError as e:
        logger.error(str(e))
        send_desktop_notification("設定エラー", str(e))
        sys.exit(1)
    except Exception as e:
        logger.error(f"エラーが発生しました: {e}")
        send_desktop_notification("予定取得エラー", f"予定の取得に失敗しました: {e}")


def main() -> None:
    notify_time = os.getenv("NOTIFY_TIME", "08:00")

    if len(sys.argv) > 1 and sys.argv[1] == "--now":
        logger.info("今すぐ実行モード")
        run_daily_check()
        return

    logger.info(f"今日の予定アシスタントを起動しました。毎日 {notify_time} に通知します。")
    logger.info("今すぐ実行するには: python main.py --now")

    schedule.every().day.at(notify_time).do(run_daily_check)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
