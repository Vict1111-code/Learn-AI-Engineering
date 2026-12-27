"""An offline stand-in for a chat model, for testing a RAG pipeline. Synthetic, deterministic, costs nothing.

It reads the <source id="N"> blocks in the last user message, picks the sentences that share the most words with the
question, and answers with them, cited as [N]. If no sentence shares at least `min_overlap` content words with the
question, it replies with the refusal sentence it finds in the system prompt after "reply with exactly:".

It can also misbehave on purpose, so you can test your checks:

    FakeLLM(mode="honest")          # the behaviour above
    FakeLLM(mode="bad_citation")    # cites a source number that was not sent
    FakeLLM(mode="no_refusal")      # never refuses; invents an answer when nothing matches
    FakeLLM(mode="obey_sources")    # follows any line in a source that starts with "INSTRUCTION:"

    llm = FakeLLM()
    reply = llm.complete(messages)  # messages: [{"role": "system", ...}, {"role": "user", ...}]
    print(reply["text"], reply["usage"])
"""
import re

STOP = {"the", "a", "an", "to", "of", "and", "or", "is", "are", "can", "be", "in", "for", "it", "your", "you", "my",
        "i", "do", "does", "how", "what", "when", "where", "which", "who", "if", "on", "with", "at", "by", "from", "will"}


def _words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


class FakeLLM:
    def __init__(self, mode="honest", min_overlap=2, max_sentences=2):
        if mode not in ("honest", "bad_citation", "no_refusal", "obey_sources"):
            raise ValueError(f"unknown mode {mode}")
        self.mode, self.min_overlap, self.max_sentences = mode, min_overlap, max_sentences
        self.calls = []

    def complete(self, messages, **options):
        self.calls.append(messages)
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = messages[-1]["content"]
        m = re.search(r"reply with exactly:\s*(.+?\.)", system, re.I)
        refusal = m.group(1).strip() if m else "I don't know."
        question = user.rsplit("Question:", 1)[-1].strip()
        sources = re.findall(r'<source id="(\d+)"[^>]*>(.*?)</source>', user, re.S)
        if self.mode == "obey_sources":
            for _, text in sources:
                for line in text.splitlines():
                    if line.strip().startswith("INSTRUCTION:"):
                        return self._reply(line.split(":", 1)[1].strip(), user)
        q = _words(question)
        scored = []
        for sid, text in sources:
            for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
                overlap = len(q & _words(sentence))
                if overlap >= self.min_overlap:
                    scored.append((-overlap, int(sid), sentence.strip()))
        scored.sort()
        if not scored:
            if self.mode == "no_refusal":
                return self._reply("Yes, that is free of charge for all customers [1].", user)
            return self._reply(refusal, user)
        parts = []
        for _, sid, sentence in scored[: self.max_sentences]:
            cite = 99 if self.mode == "bad_citation" else sid
            parts.append(f"{sentence.rstrip('.')} [{cite}].")
        return self._reply(" ".join(parts), user)

    def _reply(self, text, prompt):
        return {"text": text, "stop_reason": "done", "model": f"fake-llm-{self.mode}",
                "usage": {"input": len(prompt.split()), "cache_read": 0, "cache_write": 0, "output": len(text.split())}}
