import json
import os
import re
import sys

import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "https://agent.qcc.com/mcp/company/stream"
TOKEN = os.environ.get("QCC_TOKEN", "")
if not TOKEN:
    raise SystemExit("QCC_TOKEN missing")

session = requests.Session()


def parse_sse(text):
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return []
    try:
        return [json.loads(text[start:end + 1])]
    except Exception:
        return []


def post(payload):
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    response = session.post(URL, json=payload, headers=headers, timeout=60)
    response.encoding = "utf-8"
    content_type = response.headers.get("content-type") or ""
    if "text/event-stream" in content_type:
        messages = parse_sse(response.text)
        for message in messages:
            if message.get("id") == payload.get("id"):
                return message
        return messages[-1] if messages else {}
    if response.text.strip():
        return response.json()
    return {}


init = post({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "haotou", "version": "1.0"},
    },
})
print("INIT", json.dumps(init, ensure_ascii=False)[:800])
post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
tools = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
tool_list = tools.get("result", {}).get("tools", [])
for tool in tool_list:
    name = tool.get("name")
    title = tool.get("title", "")
    schema = tool.get("inputSchema", {})
    print(name, "|", title, "|", schema.get("required"), "|", list(schema.get("properties", {}).keys()))
