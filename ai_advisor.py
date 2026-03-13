"""Claude AIによる予定の要約・アドバイスモジュール"""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

import anthropic


def generate_daily_advice(events: list[dict], timezone: str = "Asia/Tokyo") -> tuple[str, str]:
    """
    今日の予定をClaude AIで分析し、要約とアドバイスを生成する。

    Returns:
        (short_summary, full_advice): 通知用の短い要約と詳細アドバイスのタプル
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    tz = ZoneInfo(timezone)
    today = datetime.now(tz).strftime("%Y年%m月%d日（%A）")

    if not events:
        return "今日の予定はありません", "今日はスケジュールが入っていません。ゆとりある一日を過ごしましょう！"

    events_text = _format_events_for_prompt(events)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""今日（{today}）のGoogleカレンダーの予定です：

{events_text}

以下の2つを日本語で出力してください：

【通知用一行要約】
今日の予定を15文字以内で簡潔に（例：「会議2件・夕方に締め切り」）

【今日すべきこと・アドバイス】
- 各予定について、事前に準備すべきこと・注意点を具体的に
- 予定の隙間時間の活用アドバイス
- 今日一日を効率よく過ごすためのポイント
箇条書きで、親しみやすいトーンで書いてください。""",
            }
        ],
    )

    full_text = message.content[0].text

    short_summary = _extract_section(full_text, "通知用一行要約")
    full_advice = _extract_section(full_text, "今日すべきこと・アドバイス")

    if not short_summary:
        short_summary = f"今日は{len(events)}件の予定があります"
    if not full_advice:
        full_advice = full_text

    return short_summary, full_advice


def _format_events_for_prompt(events: list[dict]) -> str:
    """プロンプト用に予定を整形する"""
    lines = []
    for i, event in enumerate(events, 1):
        line = f"{i}. [{event['time']}] {event['summary']}"
        if event.get("location"):
            line += f"（場所：{event['location']}）"
        if event.get("description"):
            desc = event["description"][:100]
            line += f"\n   備考：{desc}"
        lines.append(line)
    return "\n".join(lines)


def _extract_section(text: str, section_name: str) -> str:
    """テキストから特定セクションを抽出する"""
    marker = f"【{section_name}】"
    start = text.find(marker)
    if start == -1:
        return ""
    start += len(marker)

    next_marker = text.find("【", start)
    if next_marker == -1:
        section = text[start:]
    else:
        section = text[start:next_marker]

    return section.strip()
