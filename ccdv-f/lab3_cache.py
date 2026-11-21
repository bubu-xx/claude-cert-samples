"""Lab 3: 長いサポート規程をプロンプトキャッシュに載せ、
usage で効果と費用を確かめる"""
import pathlib
from lab2_tools import chat  # Lab 2 のループをそのまま使う

# 料金（米ドル／100万トークン）。改定されるので公式の料金表で確かめてから使う
PRICE_IN, PRICE_OUT = 2.00, 10.00
# Sonnet 5.5 の倍率（5分の書き込み、読み取り）。モデルで違うので料金表で確かめる
WRITE_5M, READ = 1.25, 0.05

POLICY = pathlib.Path("support_policy.md").read_text(encoding="utf-8")

CACHED_SYSTEM = [
    {"type": "text", "text": "あなたはミナト家電のサポート担当です。"
     "下の規程だけを根拠に答え、"
     "規程にないことは「担当者に確認します」と答えてください。"},
    # ブレークポイントは、毎回同じになる最後のブロックに置く
    {"type": "text", "text": f"<policy>\n{POLICY}\n</policy>",
     "cache_control": {"type": "ephemeral"}},
]


def report(u) -> None:
    write = u.cache_creation_input_tokens or 0
    read = u.cache_read_input_tokens or 0
    usd = (u.input_tokens * PRICE_IN + write * PRICE_IN * WRITE_5M
           + read * PRICE_IN * READ + u.output_tokens * PRICE_OUT) / 1_000_000
    no_cache = ((u.input_tokens + write + read) * PRICE_IN
                + u.output_tokens * PRICE_OUT) / 1_000_000
    print(f"  input={u.input_tokens} write={write} read={read}"
          f" output={u.output_tokens}"
          f"  ${usd:.5f}（キャッシュなし ${no_cache:.5f}）")


if __name__ == "__main__":
    for q in ["購入から10日目ですが、未開封なら返品できますか？",
              "A-1001 の配送状況と、配送が遅れた場合の補償を教えてください。"]:
        text, usages = chat(q, system=CACHED_SYSTEM)
        for u in usages:
            report(u)
        print(text, "\n")
