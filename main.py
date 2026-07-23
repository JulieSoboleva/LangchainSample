import os
import urllib.error
import urllib.request
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a literary data assistant with text analysis tools.

## Capabilities

- `fetch_text_from_url`: loads document text from a URL and stores it for later analysis.
- `count_words_in_text`: counts words in the last fetched document (leave `text` empty), or in an explicitly provided short text.
Do not guess counts—ground them in tool results.
Do not paste the full fetched document into tool arguments."""

# Полный текст последнего fetch — модель его не обязана передавать обратно.
_last_fetched_text: str = ""


# --- Собственный инструмент: подсчёт слов ---
@tool
def count_words_in_text(text: str = "") -> str:
    """Count words in `text`, or in the last fetched document if `text` is empty.
    Prefer an empty `text` after fetch_text_from_url so the full document is counted."""
    source = text.strip() if text and text.strip() else _last_fetched_text
    if not source:
        return "No text available. Fetch a document first or pass text to count."
    word_count = len(source.split())
    return f"Word count: {word_count}"


# --- Инструмент из примера на сайте langchain: загрузка по URL ---
@tool
def fetch_text_from_url(url: str) -> str:
    """Fetch the document from a URL and store the full text for counting."""
    global _last_fetched_text
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; quickstart-research/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
    except urllib.error.URLError as e:
        return f"Fetch failed: {e}"
    text = raw.decode("utf-8", errors="replace")
    _last_fetched_text = text
    preview = text[:1500]
    return (
        f"Fetched {len(text)} characters from {url}. "
        f"Full text is stored; call count_words_in_text with an empty text to count all words.\n"
        f"Preview:\n{preview}"
    )


model = init_chat_model(
    "openai:gpt-4o-mini",
    max_tokens=1500,
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

checkpointer = InMemorySaver()

agent = create_agent(
    model=model,
    tools=[fetch_text_from_url, count_words_in_text],  # два инструмента
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,
)

content = f"""Project Gutenberg hosts a full plain-text copy of F. Scott Fitzgerald's The Great Gatsby.
URL: https://www.gutenberg.org/files/64317/64317-0.txt

Complete these tasks:
1) Fetch the full text from the URL.
2) After fetching, use the word counter tool to count how many words the book has
   (call count_words_in_text without passing the full book text).
3) Tell me the result and briefly summarize what the book is about in one sentence.
"""

agent_result = agent.invoke(
    {"messages": [{"role": "user", "content": content}]},
    config={"configurable": {"thread_id": "great-gatsby-lc"}},
)

last = agent_result["messages"][-1]
print(last.content if last.content else last.content_blocks)
