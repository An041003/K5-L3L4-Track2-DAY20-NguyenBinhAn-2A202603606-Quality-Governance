from lib.llm_client import Client
from lib.paths import FIXTURES, ROOT
from run import lab_env


def draft(messages, out):
    client = Client(lab_env(ROOT), ROOT / ".cache/llm", out / "llm_usage.jsonl")
    mock = (FIXTURES / "s5/draft.mock.odcs.yaml").read_text(encoding="utf-8")
    return client.complete(messages, mock)
