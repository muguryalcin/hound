#!/usr/bin/env python3
"""Clicks and types on the page while an agent goes on with its work. usage: tests/clicks.py, after ./see has built the program
Each of these once went wrong, and the first one answered a question that the owner had never read."""
import importlib.util, json, pathlib, shutil, sys, tempfile, time
from importlib.machinery import SourceFileLoader

TOP = pathlib.Path(__file__).resolve().parent.parent
see = importlib.util.module_from_spec(importlib.util.spec_from_loader("see", loader := SourceFileLoader("see", str(TOP / "see"))))
loader.exec_module(see)
CARDS = "[...document.querySelectorAll('.ask')]"

def until(true):
    end = time.monotonic() + 5
    while not (got := true()) and time.monotonic() < end: time.sleep(.02)
    return got

class Page:
    """One tab, with a mouse and a keyboard."""
    def __init__(self, chrome, door, record):
        self.chrome, self.tab, self.here, self.record = chrome, chrome.tabs.get(), f"http://hound.localhost:{door['port']}", record
        for method, more in (("Network.setBlockedURLs", {"urls": []}), ("Network.setCookie", {"name": f"hound-{door['port']}", "value": door["key"], "url": self.here}),
                             ("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 800, "deviceScaleFactor": 1, "mobile": False}), ("Emulation.setFocusEmulationEnabled", {"enabled": True})):
            chrome.ask(method, self.tab, **more)
    def open(self, path):
        self.mouse("mouseMoved", (1, 1))
        self.run("history.replaceState(null, '')") # a visit from anew, and not the same page loaded again
        self.chrome.ask("Page.navigate", self.tab, url=self.here + path)
        self.chrome.loads[self.tab].get(timeout=5)
        self.until("[...document.querySelectorAll('#views iframe')].every(f => f.style.height)") # they say late how high they are
    def run(self, script): return self.chrome.run(self.tab, script)
    def until(self, script): return until(lambda: self.run(script))
    def mouse(self, kind, at): self.chrome.ask("Input.dispatchMouseEvent", self.tab, type=kind, x=at[0], y=at[1], button="none" if kind == "mouseMoved" else "left", clickCount=1)
    def middle(self, of): return self.run(f"(e => {{ const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }})({of})")
    def click(self, at):
        for kind in "mousePressed", "mouseReleased": self.mouse(kind, at)
    def press(self, of):
        self.run(f"{of}.scrollIntoView({{ block: 'center', behavior: 'instant' }})")
        self.mouse("mouseMoved", at := self.middle(of))
        self.click(at)
    def type(self, text): self.chrome.ask("Input.insertText", self.tab, text=text)
    def key(self, key, code, text=""):
        for kind in "keyDown", "keyUp": self.chrome.ask("Input.dispatchKeyEvent", self.tab, type=kind, key=key, code=key, windowsVirtualKeyCode=code, text=text if kind == "keyDown" else "")
    def answered(self):
        """The posts that got an answer from the owner."""
        return [e["what"]["on"] for e in map(json.loads, self.record.read_text().splitlines()[1:]) if e["what"]["kind"] == "answered" and e["by"]["who"] == "owner"]

def ask(agent, bird): return agent(f"hound ask e2 'Shall I count the {bird} too, which takes an hour?' --option Yes --option No")

def moved_under_the_mouse(p, agent):
    for bird in "owls", "ducks": ask(agent, bird)
    p.open("/roles/")
    button = f"{CARDS}[1].querySelector('button')"
    at, name = p.middle(button), p.run(f"{CARDS}[1].id").replace("need-", "")
    # A hand that rests on a button keeps it, whatever comes in above.
    p.mouse("mouseMoved", at)
    agent("hound ask e2 'Shall I delete the old recordings, which takes a minute?' --option Yes --option No")
    p.until(f"{CARDS}.length === 3")
    if (now := p.run(f"document.elementFromPoint({at[0]}, {at[1]}).closest('.ask')?.id")) != f"need-{name}": return f"another card came under the mouse: {now} instead of {name}"
    # A hand that only just gets there has aimed at what stood there before.
    p.open("/roles/")
    at = p.middle(button)
    agent("hound ask e2 'Shall I sell the old recordings, which takes a minute?' --option Yes --option No")
    p.until(f"{CARDS}.length === 4")
    p.click(at)
    time.sleep(.3)
    if p.answered(): return f"a click right after the page moved answered {p.answered()}"
    p.until("!document.querySelector('.late')")
    p.click(p.middle(button))
    if not until(p.answered): return "a click on a page that rests did nothing"

def words_that_nobody_sent(p, agent):
    name = agent("hound ask e2 'Which trees do you know at the pond?'").split()[0].rstrip(":,")
    p.open("/roles/")
    field = f"{CARDS}.find(c => c.innerText.includes('Which trees')).querySelector('textarea')"
    p.click(p.middle(field))
    p.type("three oaks and a")
    post = p.run("JSON.parse(document.activeElement.form.dataset.do)[1]")
    agent(f"hound undo {post}")
    if not p.until("!!document.querySelector('.ask.over')"): return "the card doesn't say that its question is over"
    if (now := p.run("document.activeElement.value")) != "three oaks and a": return f"the field has {now!r} once the question is gone"

def words_go_to_no_other_page(p, agent):
    ask(agent, "owls")
    p.open("/roles/")
    p.press(f"{CARDS}.at(-1).querySelector('textarea')")
    p.type("only the white")
    p.press("document.querySelector('#nav-graph')")
    if not p.until("!!document.querySelector('#graph')"): return "a click on Graph doesn't lead there"
    if p.run(f"{CARDS}.length"): return "a half answered question goes along to another page, and says there that it is over"

def words_in_find(p, agent):
    p.open("/roles/e2")
    p.press("document.querySelector('#find input')")
    p.type("birds at ni")
    ask(agent, "owls")
    p.until(f"{CARDS}.length")
    if (now := p.run("[document.querySelector('#find input').value, document.activeElement.tagName]")) != ["birds at ni", "INPUT"]: return f"after an entry of an agent Find has {now[0]!r}, and the cursor is in {now[1]}"

def what_is_read_stays(p, agent):
    # Half a message is in the field at the end, and the owner has scrolled up to read the answer again.
    p.open("/roles/e2")
    p.press("document.querySelector('#write textarea')")
    p.type("In the answer you say")
    p.mouse("mouseMoved", (270, 400))
    top = "document.querySelector('#answer').getBoundingClientRect().top"
    p.run(f"document.querySelector('#scroll').scrollTop += {top} - 150")
    before = p.run(top)
    ask(agent, "owls")
    p.until(f"{CARDS}.length")
    if abs(p.run(top) - before) > 2: return f"what the owner reads went from {before:.0f} to {p.run(top):.0f} px"

def two_ask_at_once(p, agent):
    for bird in "owls", "ducks": ask(agent, bird)
    p.open("/roles/")
    button = f"{CARDS}[1].querySelector('button')"
    at = p.middle(button)
    ask(agent, "geese")
    p.until(f"{CARDS}.length === 3")
    first = time.monotonic()
    time.sleep(.35)
    ask(agent, "swans")
    p.until(f"{CARDS}.length === 4")
    time.sleep(max(0, first + .76 - time.monotonic()))
    p.click(at)
    time.sleep(.3)
    if p.answered(): return f"a click right after the second move answered {p.answered()}"

def details_in_a_narrow_window(p, agent):
    p.chrome.ask("Emulation.setDeviceMetricsOverride", p.tab, width=900, height=800, deviceScaleFactor=1, mobile=False)
    for leave in (lambda: p.key("Escape", 27), lambda: p.press("document.querySelector('#nav-graph')")):
        p.open("/roles/e2")
        p.press("document.querySelector('#side summary')")
        if not p.run("document.querySelector('.facts').offsetHeight"): return "a click on Details shows none"
        leave()
        if not p.until("!document.querySelector('#side[open]')"): return "the details stay over the page"

def said_beside(p, agent):
    p.open("/roles/e2")
    p.open(p.run("document.querySelector('#answer .more a').getAttribute('href')").join(["/roles/", ""]))
    p.click(p.middle("document.querySelector('.beside textarea')"))
    p.type("Were the geese counted too?")
    p.key("Enter", 13, "\r")
    if not p.until("document.querySelector('.beside').innerText.includes('Were the geese')"): return "what the owner sent to an answer isn't beside it"

def menus(p, agent):
    p.open("/roles/e2")
    if p.run("document.querySelector('#scroll').scrollTop"): return "a page doesn't open at its title"
    for close in (lambda: p.key("Escape", 27), lambda: p.click(p.middle("document.querySelector('#answer .more a')"))):
        p.click(p.middle("document.querySelector('#answer .more summary')"))
        if not p.run("document.querySelector('#answer .more').open"): return "a click doesn't open the menu"
        close()
        if not p.until("!document.querySelector('.more[open]')"): return "the menu stays open"

def back_to_the_same_place(p, agent):
    fold, scroll = "document.querySelector('#scroll details[id]:not(.more)')", "document.querySelector('#scroll')"
    # A view says late how high it is.
    agent("mkdir -p .hound/views; echo '<div style=height:1200px>tall</div><script>function draw() {}</script>' >.hound/views/tall.html; hound view e2 tall -w 'show me all of it'")
    p.open("/roles/e2")
    # A link inside the page is a step of its own, also before anybody scrolled.
    for at, far in ("", 0), ("", 1500), ("answer", 33):
        if at: p.run(f"location.hash = '{at}'")
        if not p.until(f"({scroll}.scrollTop = {far}, history.state?.top === {far})"): return "the browser doesn't know how far down the page is"
        p.run("location.hash = 'write'")
        if not p.until(f"{scroll}.scrollTop > 1600"): return "a link inside the page doesn't lead to its place"
        p.run("history.back()")
        if not p.until(f"{scroll}.scrollTop === {far}"): return f"back from a link inside the page leads to {p.run(f'{scroll}.scrollTop')} px instead of {far}"
    p.press(f"{fold}.querySelector('summary')")
    p.until(f"({scroll}.scrollTop = 1500, history.state?.top === 1500)")
    p.press("document.querySelector('#nav-graph')")
    p.until("!!document.querySelector('#graph')")
    for way in "history.back()", "location.reload()":
        p.run(way)
        if not p.until(f"{scroll}?.scrollTop === 1500 && {fold}.open"): return f"{way} leads to {p.run(f'[{scroll}.scrollTop, {fold}.open]')}, and not to the place and the open part of before"
    # A trackpad goes back when nothing on the page keeps the sideways swipe.
    if p.run("[...document.querySelectorAll('*')].some(e => getComputedStyle(e).overscrollBehaviorX !== 'auto')"): return "a swipe to the side doesn't go back"
    agent("hound run e2 -- seq 200")
    p.open("/roles/r9?line=100#out")
    if not p.until("(r => r.top > 0 && r.bottom < innerHeight)(document.querySelector('#out .at').getBoundingClientRect())"): return "a link to a printed line shows another place"

def main():
    if not see.CHROME: return print("no Chrome or Chromium here, nothing was clicked")
    box, wrong = pathlib.Path(tempfile.mkdtemp(prefix="hound-clicks.")).resolve(), 0
    chrome = see.Chrome(box)
    try:
        chrome.open()
        for f in moved_under_the_mouse, two_ask_at_once, what_is_read_stays, words_that_nobody_sent, words_go_to_no_other_page, words_in_find, said_beside, menus, details_in_a_narrow_window, back_to_the_same_place:
            home = box / f.__name__
            with see.server(see.State("clicks | roles | /roles/"), TOP / "build/hound", home) as (door, sh):
                p = Page(chrome, door, home / "home/projects/roles/record.jsonl")
                try: why = f(p, lambda line: sh(line).stdout.decode())
                finally: chrome.tabs.put(p.tab)
            if why: wrong = print(f"FAILED {f.__name__}: {why}") or 1
    finally:
        chrome.end()
        shutil.rmtree(box, ignore_errors=True)
    sys.exit(wrong)

main()
