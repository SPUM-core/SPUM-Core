# -*- coding: utf-8 -*-
"""MCP 客户端真机接入测试——官方 SDK Client 走完整会话生命周期。

> ⚠️ DEPRECATED（2026-10-25）：已随 MCP 分仓迁移至 spum-node/scripts/，本副本保留至 VPS 切换后删除。

用法：
  python scripts/mcp_client_e2e.py [url]
  默认 url = http://110.40.143.164:8800/mcp（模式 A 公网节点）

验证链：initialize → list_tools → 3 个工具实调（validate/ontology/infer）。
此脚本是新节点的标准验收工具：任何 SPUM 节点部署后跑一遍即完成真机验收。
"""
import asyncio
import json
import sys

from mcp import ClientSession
try:
    from mcp.client.streamable_http import streamablehttp_client        # mcp 1.x
except ImportError:
    from mcp.client.streamable_http import streamable_http_client as streamablehttp_client  # mcp 2.x

DEFAULT_URL = "http://110.40.143.164:8800/mcp"


async def main(url):
    async with streamablehttp_client(url) as (read, write, *_rest):
        async with ClientSession(read, write) as session:
            # 1. initialize
            init = await session.initialize()
            si = getattr(init, "server_info", None) or getattr(init, "serverInfo")
            proto = (getattr(init, "protocol_version", None)
                     or getattr(init, "protocolVersion"))
            print(f"server: {si.name} v{si.version} | proto: {proto}")
            assert si.name == "spum-node", "server 名不对"

            # 2. list_tools
            tools = await session.list_tools()
            names = sorted(t.name for t in tools.tools)
            print("tools:", names)
            assert names == ["spum_get_axioms", "spum_ontology_query",
                             "spum_p_frame_infer", "spum_trajectory_query",
                             "spum_validate"], "工具集不齐"

            # 3a. spum_validate 实调（公理哈希必须回传）
            res = await session.call_tool(
                "spum_validate",
                {"text": "粒子逐渐填充空间", "strict": True})
            data = json.loads(res.content[0].text)
            print(f"spum_validate: hard_count={data['hard_count']} "
                  f"| spum_hash={data['spum_hash'][:24]}")
            assert data["hard_count"] >= 2 and data["spum_hash"].startswith("sha256:")

            # 3b. spum_ontology_query 实调
            res = await session.call_tool(
                "spum_ontology_query", {"query": "ECON-006", "kind": "node"})
            data = json.loads(res.content[0].text)
            print(f"spum_ontology_query: ECON-006 = {data['node']['name']}")
            assert "货币" in data["node"]["name"]

            # 3c. spum_p_frame_infer 实调（帧推演 + Fraction 序列化）
            res = await session.call_tool(
                "spum_p_frame_infer",
                {"graph": "concept", "frames": 2, "mode": "spum"})
            data = json.loads(res.content[0].text)
            rho = data["spum"][-1]["metrics"]["rho"]
            print(f"spum_p_frame_infer: frames={len(data['spum'])} "
                  f"| last rho={rho}")
            assert len(data["spum"]) >= 2

            print("CLIENT E2E PASS —— 节点真机验收通过:", url)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL))
