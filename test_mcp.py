"""
Direct test of MCP server tools (no Inspector / uv needed).
Set LEARNTRACKER_API_KEY env var first, then run: python test_mcp.py
"""
import os
import sys

# Make sure app is importable
sys.path.insert(0, os.getcwd())

from dotenv import load_dotenv
load_dotenv()

# Import the tool functions directly from the server module
from mcp_server import server

print("=" * 50)
print("Testing LearnTracker MCP Tools")
print("=" * 50)

# 1. List topics
print("\n📋 list_topics():")
topics = server.list_topics()
for t in topics:
    print(f"  - {t['title']} ({t['percent_completed'] * 100:.0f}%) [id: {t['id']}]")

# 2. Get full topic detail (use first topic if any)
if topics:
    topic_id = topics[0]["id"]
    print(f"\n🔍 get_topic({topic_id}):")
    detail = server.get_topic(topic_id)
    print(f"  Title: {detail['title']}")
    for m in detail.get("milestones", []):
        print(f"    📌 {m['title']} ({m['percent_completed'] * 100:.0f}%)")
        for l in m.get("lessons", []):
            print(f"       • {l['title']} ({l['percent_completed'] * 100:.0f}%) [id: {l['id']}]")

print("\n✅ MCP tools working!")