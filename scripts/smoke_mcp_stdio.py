# -*- coding: utf-8 -*-
"""stdio 握手烟雾测试：spawn mcp_server.py serve，走 MCP initialize 握手 + tools/list。

> ⚠️ DEPRECATED（2026-10-25）：已随 MCP 分仓迁移至 spum-node/scripts/，本副本保留至 VPS 切换后删除。
"""
import json
import subprocess
import sys

proc = subprocess.Popen(
    [sys.executable, "OpenSPUM/openSPUM/src/mcp_server.py", "serve"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    text=True, encoding="utf-8", cwd=".",
)


def send(obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def recv():
    line = proc.stdout.readline()
    return json.loads(line) if line.strip() else None


try:
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "smoke-test", "version": "0.0.1"}}})
    init = recv()
    server_info = init["result"]["serverInfo"]
    print("initialize OK ->", server_info["name"], "| proto:",
          init["result"]["protocolVersion"])

    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = recv()
    names = [t["name"] for t in tools["result"]["tools"]]
    print("tools/list OK ->", names)
    assert set(names) >= {"spum_get_axioms", "spum_validate",
                          "spum_ontology_query", "spum_p_frame_infer"}, "工具缺失"

    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
        "name": "spum_validate",
        "arguments": {"text": "粒子逐渐填充空间", "strict": True}}})
    call = recv()
    content = call["result"]["content"][0]["text"]
    parsed = json.loads(content)
    print("tools/call spum_validate OK -> hard_count:", parsed["hard_count"])
    assert parsed["hard_count"] >= 2

    print("SMOKE PASS: initialize / tools/list / tools/call 全部握手正常")
finally:
    proc.kill()
