"""Lab 5: サポートチケットを検索するMCPサーバー（stdio）"""
import sys

try:
    from mcp.server import MCPServer  # mcp 2.x（FastMCP から改名）
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer  # mcp 1.x

mcp = MCPServer("support-desk")

TICKETS = {  # 本番ではチケット管理システムのAPIを呼ぶ
    "T-001": {"subject": "電子レンジが温まらない", "status": "open",
              "category": "repair"},
    "T-002": {"subject": "請求が二重になっている", "status": "pending",
              "category": "billing"},
    "T-003": {"subject": "電子レンジの扉が閉まらない", "status": "closed",
              "category": "repair"},
}


@mcp.tool()
def tickets_search(keyword: str, status: str = "any") -> list[dict]:
    """件名にキーワードを含むサポートチケットを検索する。
    status は open / pending / closed / any のいずれか。最大10件を返す。
    顧客の氏名や連絡先は返さない。詳細が必要なら担当者に確認すること。"""
    # stdout は使わない
    print(f"tickets_search keyword={keyword} status={status}", file=sys.stderr)
    hits = [{"id": tid, **t} for tid, t in TICKETS.items()
            if keyword in t["subject"] and status in ("any", t["status"])]
    return hits[:10]


if __name__ == "__main__":
    mcp.run()  # 既定の transport は stdio
