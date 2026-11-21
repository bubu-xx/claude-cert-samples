"""Lab 4 別解: strict ツールで分類結果を受け取る（tool_choice は auto のまま）"""
from lab4_classify import SCHEMA

CLASSIFY_TOOL = {
    "name": "tickets_record_classification",
    "description": ("問い合わせの分類結果を記録する。"
                    "問い合わせを読んだら必ずこのツールを1回呼ぶ。"),
    "strict": True,  # input が input_schema に必ず一致する
    "input_schema": SCHEMA,
}
# client.messages.create(..., tools=[CLASSIFY_TOOL]) とし、
# 応答の tool_use ブロックの input を validate() に通す
