"""What ./see says about two programs, and where it puts that in a pull request. Its search for changes is also tried in each of its runs."""
import importlib.machinery, importlib.util, pathlib, sys, tempfile

sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("see", str(pathlib.Path(__file__).resolve().parent.parent / "see"))
see = importlib.util.module_from_spec(importlib.util.spec_from_loader("see", loader))
loader.exec_module(see)

def said(before, after):
    state = see.State("one | concepts | hound")
    return "\n".join(text for text, _ in see.differences([state], *({"one": see.Seen(words, [], b"")} for words in (before, after))))

def check(what, right):
    if not right: sys.exit(f"FAIL ./see: {what}")

def wrong(state, chrome=None):
    with tempfile.TemporaryDirectory() as box: return see.look(see.State(state), see.TOP / "build/hound", pathlib.Path(box).resolve(), chrome).wrong

numbers = said("r294:1 0.900\nsame\nr219:1 1.100", "r294:1 0.901\nsame\nr219:1 9.999")
check("two changes that differ only in digits are two", "0.901" in numbers and "9.999" in numbers)
check("a change late in a long line can be seen", "was here" in said("x" * 900 + "was here" + "y" * 900, "x" * 900 + "is there" + "y" * 900))
row = '"loss":0.9' + "x" * 600 + '"wrong":%s' + "x" * 600
once, twice = (said(row % "false", (row % now).replace("0.9", "0.8")) for now in ("false", "true"))
check("a second change late in a long line is said", once != twice and see.AGAIN in twice and see.AGAIN not in once)
check("a command that ends badly is wrong, also if it prints its words", wrong("x | empty | echo yes; exit 3 | yes") == ["exit 3"])
check("it is not if the state names how it ends", wrong("x | empty | exit 3 | exit 3") == [])
if see.CHROME:
    see.LOOK = see.LOOK.replace("{", "{ setTimeout(() => { throw new Error('boom') }); await new Promise(done => setTimeout(done));", 1)
    with tempfile.TemporaryDirectory() as box:
        chrome = see.Chrome(box)
        try:
            chrome.open()
            found = wrong("x | empty | /empty/", chrome)
        finally: chrome.end()
    check(f"a page whose script fails is wrong: {found}", len(found) == 1 and "boom" in found[0] and "localhost" not in found[0])
body = "A 🤖 in a sentence.\n\n## What it changes\n\nby hand\n\n### note\n\n🤖 Generated with it"
once = see.placed(body, "first")
check("the text of others stays", see.placed(once, "second") == once.replace("first", "second") and once.replace(f"{see.START}\n## What it changes\n\nfirst\n{see.END}\n\n", "") == body)
