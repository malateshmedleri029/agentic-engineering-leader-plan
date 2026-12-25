"""Reads public feeds once a day and writes news.json. Uses only Python's standard library. Headlines link to the original page."""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

# The course's own list of tools and topics. Only news that matches it is kept.
USED = json.loads((Path(__file__).parent / "newsmap.js").read_text().split("const USED=", 1)[1].rstrip().rstrip(";"))
NOISE = r"db2|fips|amazon connect|polly|voice|webinar|user group|quick\b|customer stor|graphics|smarter workdays"

FEEDS = [
    ("A2A Python SDK", "https://github.com/a2aproject/a2a-python/releases.atom"),
    ("Claude Code", "https://github.com/anthropics/claude-code/releases.atom"),
    ("Cedar", "https://github.com/cedar-policy/cedar/releases.atom"),
    ("FastAPI", "https://github.com/fastapi/fastapi/releases.atom"),
    ("Pydantic", "https://github.com/pydantic/pydantic/releases.atom"),
    ("OpenTelemetry Python", "https://github.com/open-telemetry/opentelemetry-python/releases.atom"),
    ("Terraform AWS provider", "https://github.com/hashicorp/terraform-provider-aws/releases.atom"),
    ("k6", "https://github.com/grafana/k6/releases.atom"),
    ("AWS Security blog", "https://aws.amazon.com/blogs/security/feed/"),
    ("AWS What's New", "https://aws.amazon.com/about-aws/whats-new/recent/feed/"),
    ("AWS Machine Learning blog", "https://aws.amazon.com/blogs/machine-learning/feed/"),
    ("MCP blog", "https://blog.modelcontextprotocol.io/index.xml"),
    ("MCP Python SDK", "https://github.com/modelcontextprotocol/python-sdk/releases.atom"),
    ("Strands Agents", "https://github.com/strands-agents/sdk-python/releases.atom"),
    ("pgvector", "https://github.com/pgvector/pgvector/tags.atom"),
    ("LangGraph", "https://github.com/langchain-ai/langgraph/releases.atom"),
    ("OpenAI", "https://openai.com/news/rss.xml"),
    ("Google DeepMind", "https://deepmind.google/blog/rss.xml"),
    ("Hugging Face", "https://huggingface.co/blog/feed.xml"),
    ("Simon Willison", "https://simonwillison.net/atom/everything/"),
    *((f"arXiv paper: {name}", "https://export.arxiv.org/api/query?search_query=ti:" + words + "&sortBy=submittedDate&sortOrder=descending&max_results=12")
      for name, words in {"agents": "%22LLM+agents%22", "RAG": "%22retrieval-augmented%22", "memory": "%22agent+memory%22", "vector search": "%22vector+search%22",
                          "prompt injection": "%22prompt+injection%22", "MCP": "%22model+context+protocol%22"}.items()),
]
TOPICS = {
    "MCP": r"\bmcp\b|model context protocol", "RAG": r"\brag\b|retriev|knowledge base", "Vector": r"vector|embedding|rerank",
    "Memory": r"\bmemory\b|memories", "Guardrails": r"guardrail|prompt injection|jailbreak|red.?team|agent security|sandbox",
    "Agents": r"\bagents?\b|agentic|agentcore|bedrock|langgraph|strands",
    "Gen AI": r"\bllms?\b|gpt|claude|gemini|\bnova\b|llama|qwen|mistral|generative|foundation model|language model",
}
DAYS, MOST, PER_SOURCE, PER_PAPER = 30, 90, 12, 2


def text(node: ET.Element, *names: str) -> str:
    for child in node:
        if child.tag.rsplit("}", 1)[-1] in names and (child.text or "").strip():
            return re.sub(r"\s+", " ", (child.text or "").strip())
    return ""


def link(node: ET.Element) -> str:
    for child in node:
        if child.tag.rsplit("}", 1)[-1] == "link":
            url = child.get("href") or (child.text or "").strip()
            if url and child.get("rel", "alternate") == "alternate":
                return url.replace("http://arxiv.org", "https://arxiv.org")
    return ""


def when(raw: str) -> datetime | None:
    try:
        made = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        try:
            made = parsedate_to_datetime(raw)
        except (TypeError, ValueError):
            return None
    return made if made.tzinfo else made.replace(tzinfo=UTC)


def read(source: str, body: bytes, now: datetime) -> list[dict[str, object]]:
    out = []
    for node in ET.fromstring(body).iter():
        if node.tag.rsplit("}", 1)[-1] not in ("item", "entry"):
            continue
        title, url, made = text(node, "title"), link(node), when(text(node, "pubDate", "published", "updated", "date"))
        if not (title and url.startswith("https://") and made) or not now - timedelta(days=DAYS) < made < now + timedelta(days=1):
            continue
        if re.search(r"(?:\d|[.-])(a|b|rc|dev|alpha|beta)\.?\d+$", title):  # early test releases aren't news
            continue
        if re.match(r"[a-z-]+(/|==)", title) and not re.match(r"(python/|langgraph==)", title):  # side packages of a project
            continue
        title = re.sub(r"^(python/|langgraph==)", "", title).replace("$", "").replace("^{4}", "4")
        name = f"{source} {title}" if re.match(r"(?:version |release )?v?\d+\.\d[\w.]*", title, re.IGNORECASE) else title
        about = f"{name} {source}" if source.startswith("arXiv") else name
        use = next((row for row in USED if re.search(row[1], about, re.IGNORECASE)), None)
        if use is None or re.search(NOISE, name, re.IGNORECASE):
            continue
        topics = [topic for topic, pattern in TOPICS.items() if re.search(pattern, about, re.IGNORECASE)]
        out.append({"date": made.date().isoformat(), "title": name[:160], "url": url, "source": source, "topic": topics or ["MCP" if "MCP" in source else "Vector" if source == "pgvector" else "Agents"]})
    return sorted(out, key=lambda i: str(i["date"]), reverse=True)[:PER_PAPER if source.startswith("arXiv") else 1 if "github.com" in str(out and out[0]["url"]) else PER_SOURCE]


def main() -> None:
    now, items, broken = datetime.now(UTC), [], []
    for source, url in FEEDS:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "learning-plan-news (github.com/malateshmedleri029)"})
            with urllib.request.urlopen(request, timeout=30) as reply:
                items += read(source, reply.read(), now)
        except Exception as exc:  # noqa: BLE001 - one broken feed must not stop the others
            broken.append(f"{source}: {type(exc).__name__}")
    print(f"{len(items)} items. Not reached: {', '.join(broken) or 'none'}")
    file = Path(sys.argv[1] if len(sys.argv) > 1 else "news.json")
    if not items:
        sys.exit("No feed answered, so the old file stays.")
    items.sort(key=lambda i: str(i["date"]), reverse=True)
    file.write_text(json.dumps({"checked": now.strftime("%B %-d, %Y"), "items": items[:MOST]}, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
