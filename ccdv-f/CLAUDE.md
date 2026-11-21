# サポートデスク・アシスタント

- Python 3.10 以上。依存パッケージは requirements.txt に書く
- テストは `python -m pytest -q` で実行し、通ってからコミットする
- モデルIDは各ファイル先頭の MODEL 定数でだけ指定する
- APIキーは環境変数 ANTHROPIC_API_KEY から読む。.env は読まない・書かない
- MCPサーバーは stdout にログを書かない（stderr に書く）
