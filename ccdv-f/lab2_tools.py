"""Lab 2: ツール使用のループ。注文状況を調べるクライアントツールを1つ持たせる"""
import json
import anthropic

MODEL = "claude-sonnet-5-5"
client = anthropic.Anthropic(max_retries=3)

SYSTEM = ("あなたはミナト家電のサポート担当です。"
          "注文の状況はツールで確かめてから答えてください。")

ORDERS = {  # 本番では注文DBやAPIを呼ぶ
    "A-1001": {"status": "発送済み", "carrier": "ヤマト運輸", "eta": "10月5日"},
    "A-1002": {"status": "入金待ち"},
}

TOOLS = [{
    "name": "orders_get_status",
    "description": (
        "注文番号から注文の状況（入金待ち・発送準備中・発送済みなど）"
        "と配送予定を返す。"
        "利用者が注文や配送について尋ねたら、推測せずに必ずこのツールで確かめる。"
        "注文番号は A- で始まる。複数の注文を聞かれたら、注文ごとに1回ずつ呼ぶ。"
        "見つからないときはエラーを返すので、番号の確認を利用者に頼むこと。"
    ),
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string",
                                    "description": "注文番号。例: A-1001"}},
        "required": ["order_id"],
    },
}]


def run_tool(name: str, args: dict) -> str:
    if name != "orders_get_status":
        raise LookupError(f"未知のツール {name} です。")
    order = ORDERS.get(args.get("order_id", ""))
    if order is None:
        raise LookupError(f"注文 {args.get('order_id')} は見つかりません。"
                          "番号を利用者に確認してください。")
    return json.dumps(order, ensure_ascii=False)


def chat(question: str, system=SYSTEM, max_steps: int = 5):
    """回答の文字列と、各ステップの usage のリストを返す"""
    messages = [{"role": "user", "content": question}]
    usages = []
    for step in range(max_steps):
        msg = client.messages.create(
            model=MODEL, max_tokens=2048, system=system, tools=TOOLS,
            messages=messages,
        )
        usages.append(msg.usage)
        print(f"[step {step}] stop_reason={msg.stop_reason}")
        if msg.stop_reason != "tool_use":
            return "".join(b.text for b in msg.content if b.type == "text"), usages

        # 応答をそのまま（thinking ブロックも含めて）履歴に戻す
        messages.append({"role": "assistant", "content": msg.content})
        results = []
        for block in msg.content:
            if block.type != "tool_use":
                continue
            try:
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": run_tool(block.name, block.input)})
            except Exception as e:  # 失敗も結果として返し、ループは止めない
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": str(e), "is_error": True})
            print(f"  {block.name}({block.input}) -> {results[-1]['content']}")
        # すべての結果を1つの user メッセージにまとめる
        messages.append({"role": "user", "content": results})
    raise RuntimeError("ステップの上限に達しました")


if __name__ == "__main__":
    text, _ = chat("A-1001 と A-1002、それと A-9999 の状況を教えてください。")
    print(text)
