# -*- coding: utf-8 -*-
"""Streamable HTTP 烟雾测试：spawn HTTP 节点 → initialize → tools/call 全链验证。

> ⚠️ DEPRECATED（2026-10-25）：已随 MCP 分仓迁移至 spum-node/scripts/，本副本保留至 VPS 切换后删除。

MCP Streamable HTTP 传输要点：
  POST /mcp，头 Accept: application/json, text/event-stream
  initialize 响应头返回 Mcp-Session-Id，后续请求必须携带
  响应体可能是 application/json 或 text/event-stream（data: 行），两种都解析
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8807/mcp"
proc = subprocess.Popen(
    [sys.executable, "OpenSPUM/openSPUM/src/mcp_server.py", "serve",
     "transport=streamable-http", "port=8807",
     "allow_hosts=110.40.143.164,spum.example.com"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
time.sleep(3)


def post(payload, session=None, host_header=None):
    req = urllib.request.Request(
        BASE, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream",
                 **({"Mcp-Session-Id": session} if session else {}),
                 **({"Host": host_header} if host_header else {})})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
        sid = resp.headers.get("Mcp-Session-Id")
        ctype = resp.headers.get("Content-Type", "")
        return resp.status, sid, ctype, body


def parse_body(ctype, body):
    """JSON 或 SSE（data: 行）两种响应格式统一解析出 JSON-RPC result。"""
    if "text/event-stream" in ctype:
        for line in body.splitlines():
            if line.startswith("data:"):
                data = line[5:].strip()
                if data:
                    return json.loads(data)
        return None
    return json.loads(body) if body.strip() else None


try:
    # —— 1. initialize ——
    status, session, ctype, body = post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-03-26", "capabilities": {},
            "clientInfo": {"name": "http-smoke", "version": "0"}}})
    init = parse_body(ctype, body)
    name = init["result"]["serverInfo"]["name"]
    print(f"initialize OK -> {name} | status={status} | session={bool(session)}")
    assert name == "spum-node" and session

    # —— 2. initialized 通知 + tools/list ——
    try:
        post({"jsonrpc": "2.0", "method": "notifications/initialized"},
             session=session)
    except urllib.error.HTTPError:
        pass  # 通知可能返回 202，正常
    status, _, ctype, body = post(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, session=session)
    tools = parse_body(ctype, body)
    names = [t["name"] for t in tools["result"]["tools"]]
    print("tools/list OK ->", names)
    assert len(names) == 4, "工具数应为 4"

    # —— 3. tools/call：反模式校验实调 ——
    status, _, ctype, body = post({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "spum_validate",
            "arguments": {"text": "粒子逐渐填充空间", "strict": True}}},
        session=session)
    call = parse_body(ctype, body)
    parsed = json.loads(call["result"]["content"][0]["text"])
    print("tools/call spum_validate OK -> hard_count:", parsed["hard_count"],
          "| spum_hash:", parsed["spum_hash"][:24])
    assert parsed["hard_count"] >= 2

    print("HTTP SMOKE PASS: initialize / tools/list / tools/call 全链正常")

    # —— 4. Host 白名单回归：公网 Host 放行 / 恶意 Host 仍拦 ——
    status, sid2, ctype, body = post({
        "jsonrpc": "2.0", "id": 10, "method": "initialize", "params": {
            "protocolVersion": "2025-03-26", "capabilities": {},
            "clientInfo": {"name": "host-spoof", "version": "0"}}},
        host_header="110.40.143.164:8800")
    spoofed = parse_body(ctype, body)
    print(f"allow_hosts 放行公网 Host -> status={status}, "
          f"name={spoofed['result']['serverInfo']['name']}")
    assert status == 200 and spoofed["result"]["serverInfo"]["name"] == "spum-node"

    try:
        post({"jsonrpc": "2.0", "id": 11, "method": "initialize", "params": {
            "protocolVersion": "2025-03-26", "capabilities": {},
            "clientInfo": {"name": "evil", "version": "0"}}},
            host_header="evil.example.com")
        raise AssertionError("恶意 Host 未被拦截！")
    except urllib.error.HTTPError as e:
        assert e.code == 421, f"恶意 Host 应 421，实得 {e.code}"
        print("恶意 Host 拦截 OK -> 421 Invalid Host header（DNS rebinding 防护仍在）")

    print("HOST-ALLOWLIST PASS: 白名单放行 + 恶意拦截 双回归通过")
finally:
    proc.kill()
