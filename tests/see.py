"""What ./see says about two programs, and where it puts that in a pull request. Its search for changes is also tried in each of its runs."""
import importlib.machinery, importlib.util, pathlib, sys

sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("see", str(pathlib.Path(__file__).resolve().parent.parent / "see"))
see = importlib.util.module_from_spec(importlib.util.spec_from_loader("see", loader))
loader.exec_module(see)

def said(before, after):
    state = see.State("one | concepts | hound")
    return "\n".join(text for text, _ in see.differences([state], *({"one": see.Seen(words, [], b"")} for words in (before, after))))

def check(what, right):
    if not right: sys.exit(f"FAIL ./see: {what}")

numbers = said("r294:1 0.900\nsame\nr219:1 1.100", "r294:1 0.901\nsame\nr219:1 9.999")
check("two changes that differ only in digits are two", "0.901" in numbers and "9.999" in numbers)
check("a change late in a long line can be seen", "was here" in said("x" * 900 + "was here" + "y" * 900, "x" * 900 + "is there" + "y" * 900))
body = "A 🤖 in a sentence.\n\n## What it changes\n\nby hand\n\n### note\n\n🤖 Generated with it"
once = see.placed(body, "first")
check("the text of others stays", see.placed(once, "second") == once.replace("first", "second") and once.replace(f"{see.START}\n## What it changes\n\nfirst\n{see.END}\n\n", "") == body)
