import json
import os
import sys

import requests

URL = "https://agent.qcc.com/mcp/company/stream"
TOKEN = os.environ.get("QCC_TOKEN", "")
if not TOKEN:
    raise SystemExit("QCC_TOKEN missing")

session = requests.Session()


def parse_sse(text):
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return {}
    return json.loads(text[start:end + 1])


def post(payload):
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    response = session.post(URL, json=payload, headers=headers, timeout=60)
    response.encoding = "utf-8"
    if "text/event-stream" in (response.headers.get("content-type") or ""):
        return parse_sse(response.text)
    return response.json() if response.text.strip() else {}


post({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "haotou", "version": "1.0"},
    },
})
post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

tool = sys.argv[1] if len(sys.argv) > 1 else "get_contact_info"
name = sys.argv[2] if len(sys.argv) > 2 else "恒力集团有限公司"
result = post({
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {"name": tool, "arguments": {"searchKey": name}},
})
print(json.dumps(result, ensure_ascii=False, indent=2)[:12000])
