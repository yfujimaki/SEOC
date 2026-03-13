"""Google Calendar API連携モジュール"""

import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_credentials() -> Credentials:
    """OAuth2認証情報を取得・更新する"""
    creds = None
    token_path = "token.json"
    credentials_path = "credentials.json"

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    "credentials.jsonが見つかりません。\n"
                    "Google Cloud ConsoleでOAuth 2.0クライアントIDを作成し、"
                    "credentials.jsonとしてこのディレクトリに配置してください。\n"
                    "詳細はREADME.mdを参照してください。"
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as token:
            token.write(creds.to_json())

    return creds


def get_todays_events(timezone: str = "Asia/Tokyo") -> list[dict]:
    """今日の予定を取得する"""
    creds = get_credentials()
    service = build("calendar", "v3", credentials=creds)

    tz = ZoneInfo(timezone)
    now = datetime.now(tz)
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)

    events_result = service.events().list(
        calendarId="primary",
        timeMin=start_of_day.isoformat(),
        timeMax=end_of_day.isoformat(),
        singleEvents=True,
        orderBy="startTime",
    ).execute()

    events = events_result.get("items", [])
    return _format_events(events, tz)


def _format_events(events: list, tz: ZoneInfo) -> list[dict]:
    """イベントを整形する"""
    formatted = []
    for event in events:
        start = event.get("start", {})
        end = event.get("end", {})

        if "dateTime" in start:
            start_time = datetime.fromisoformat(start["dateTime"]).astimezone(tz)
            end_time = datetime.fromisoformat(end["dateTime"]).astimezone(tz)
            time_str = f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"
            is_all_day = False
        else:
            time_str = "終日"
            is_all_day = True

        formatted.append({
            "summary": event.get("summary", "（タイトルなし）"),
            "time": time_str,
            "is_all_day": is_all_day,
            "description": event.get("description", ""),
            "location": event.get("location", ""),
        })

    return formatted
