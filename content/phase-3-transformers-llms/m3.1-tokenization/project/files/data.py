"""Texts for the tokenizer project. Do not edit.

    from data import LANGUAGES, declaration, hard_strings, wikipedia
    text = wikipedia()                       # about 11 MB of English Wikipedia articles (WikiText-2, CC BY-SA)
    first, second = declaration("yor")       # the Universal Declaration of Human Rights in two halves
    strings = hard_strings()                 # 1,000 difficult strings that must survive encode and decode

The first call downloads about 13 MB into ./data and checks the files.
"""
import hashlib
import io
import random
import urllib.request
import zipfile
from pathlib import Path

LANGUAGES = {"eng": "English", "pcm": "Nigerian Pidgin", "hau_NG": "Hausa", "ibo": "Igbo", "yor": "Yoruba", "swh": "Swahili",
             "fra": "French", "arb": "Arabic", "amh": "Amharic", "hin": "Hindi", "cmn_hans": "Chinese"}
SOURCES = {
    "wikitext-2-train.txt": ("https://raw.githubusercontent.com/pytorch/examples/main/word_language_model/data/wikitext-2/train.txt",
                             "9e9fa1ad55b1c2c95b08e37dd8e653f638fac2c6de904b79e813611eefbc985f"),
    "udhr2.zip": ("https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr2.zip",
                  "0796c314b09a930c989c6f9d93d226af9af13feccd88496e196c743dd266c7f3"),
}


def _get(name, folder="data"):
    url, sha = SOURCES[name]
    path = Path(folder) / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", url)
        urllib.request.urlretrieve(url, path)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise RuntimeError(f"{path} is damaged or has changed: delete it and try again")
    return raw


def wikipedia():
    return _get("wikitext-2-train.txt").decode("utf-8")


def declaration(code):
    with zipfile.ZipFile(io.BytesIO(_get("udhr2.zip"))) as z:
        text = z.read(f"udhr2/{code}.txt").decode("utf-8").replace("\r\n", "\n").strip()
    return text[:len(text) // 2], text[len(text) // 2:]


def hard_strings(n=1000, seed=0):
    r = random.Random(seed)
    pieces = ["the ", " market", "Maize", "ỌJỌ́", "ọjà", "e\u0329", "o\u0323\u0301", "₦5,000", "3.14", "12345678", "🙂", "👩🏾‍🌾", "مرحبا", "你好",
              "नमस्ते", "\n", "\t", "  ", "    ", "\r\n", "\u00a0", "\u200b", "\u200d", "<|end|", "|>", "_", "__init__", "{}", "\\n", "'s", "…", "\x00", "\ufeff", "-", "é"]
    return ["".join(r.choice(pieces) for _ in range(r.randint(0, 30))) for _ in range(n)]


if __name__ == "__main__":
    print(len(wikipedia()), "characters of Wikipedia")
    for code, name in LANGUAGES.items():
        print(f"{name:<16}", [len(half) for half in declaration(code)], "characters")
