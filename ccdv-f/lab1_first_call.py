"""Lab 1: 最初の呼び出し。stop_reason と usage を読み、エラーを分けて扱う"""
import anthropic

MODEL = "claude-sonnet-5-5"  # 検証したIDに固定する。変えるときは評価を回してから

# SDKは接続エラー・408・409・429・5xxを指数バックオフで自動再試行する（既定2回）
client = anthropic.Anthropic(max_retries=3, timeout=60.0)

SYSTEM = "あなたはミナト家電のサポート担当です。丁寧に、3文以内で答えてください。"


def ask(question: str) -> str:
    try:
        msg = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM,
            messages=[{"role": "user", "content": question}],
        )
    except anthropic.RateLimitError as e:  # 再試行しても429のまま
        raise SystemExit(f"429 レート制限: 時間をおいて再実行 "
                         f"(request_id={e.request_id})")
    except anthropic.APIStatusError as e:  # 400/401/404 などは直してから送る
        raise SystemExit(f"HTTP {e.status_code} {e.type}: request_id={e.request_id}")
    except anthropic.APIConnectionError:
        raise SystemExit("接続できません。ネットワークとプロキシを確認")

    u = msg.usage
    print(f"stop_reason={msg.stop_reason} input={u.input_tokens}"
          f" output={u.output_tokens}")
    print(f"request_id={msg._request_id}")
    if msg.stop_reason == "max_tokens":
        print("注意: max_tokens で打ち切られた。続きが欠けている")
    if msg.stop_reason == "refusal":
        return "（この内容にはお答えできません）"
    # 先頭に thinking ブロックが来ることがあるので、位置ではなく type で選ぶ
    return "".join(b.text for b in msg.content if b.type == "text")


if __name__ == "__main__":
    print(ask("電子レンジの保証期間は何年ですか？"))
