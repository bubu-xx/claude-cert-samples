"""PreToolUse フック: .env 系のファイルへの書き込みを止める"""
import json
import sys
from pathlib import PurePosixPath

data = json.load(sys.stdin)  # フックの入力は標準入力に JSON で届く
path = data.get("tool_input", {}).get("file_path", "").replace("\\", "/")
name = PurePosixPath(path).name

if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
    # exit 2 でツールの実行を止める。stderr の文が理由として Claude に渡る
    print(f"{name} は秘密情報を置くファイルなので編集できません。"
          "設定の例は .env.example に書いてください。", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
