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
    # What isn't on the page yet is no error while we wait for it.
    def until(self, script): return until(lambda: self.run(f"(() => {{ try {{ return {script} }} catch {{ return false }} }})()"))
    def mouse(self, kind, at): self.chrome.ask("Input.dispatchMouseEvent", self.tab, type=kind, x=at[0], y=at[1], button="none" if kind == "mouseMoved" else "left", clickCount=1)
    def middle(self, of): return self.run(f"(e => {{ const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }})({of})")
    def click(self, at):
        for kind in "mousePressed", "mouseReleased": self.mouse(kind, at)
    def press(self, of):
        self.run(f"{of}.scrollIntoView({{ block: 'center', behavior: 'instant' }})")
        self.mouse("mouseMoved", at := self.middle(of))
        self.click(at)
    def type(self, text): self.chrome.ask("Input.insertText", self.tab, text=text)
    def key(self, key, code, text="", modifiers=0):
        for kind in "keyDown", "keyUp": self.chrome.ask("Input.dispatchKeyEvent", self.tab, type=kind, key=key, code=key, windowsVirtualKeyCode=code, modifiers=modifiers, text=text if kind == "keyDown" else "")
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
    if not p.until("!!document.querySelector('#found .row')"): return "words in Find show nothing before Enter"
    ask(agent, "owls")
    p.until("!!document.querySelector('#nav-now small')")
    if (now := p.run("[document.querySelector('#find input').value, document.activeElement.tagName]")) != ["birds at ni", "INPUT"]: return f"after an entry of an agent Find has {now[0]!r}, and the cursor is in {now[1]}"
    p.type("ght")
    if not p.until("document.querySelector('#found h1').innerText === 'birds at night'"): return "more letters don't change the results"
    p.run("history.back()")
    if not p.until("location.pathname === '/roles/e2' && !document.querySelector('#found') && !document.querySelector('#find input').value"): return "one step back doesn't leave the search"
    for words in "rain", "light":
        p.key("k", 75, modifiers=4)
        p.type(words)
        if not p.until(f"document.querySelector('#found h1')?.innerText === '{words}' && !!document.querySelector('#found .row')"): return f"after Cmd+K and {words!r} Find has {p.run('document.querySelector(\"#find input\").value')!r}"
    first = p.run("document.querySelector('#found .row').getAttribute('href').split('#')[0]")
    p.key("Enter", 13, "\r")
    if not p.until(f"location.pathname === '/roles/{first}' && !document.querySelector('#find input').value"): return "Enter doesn't open the first result"

def half_a_name(p, agent):
    said = lambda: [e["what"].get("text") for e in map(json.loads, p.record.read_text().splitlines()[1:]) if e["by"]["who"] == "owner"]
    field = "document.querySelector('#write textarea')"
    p.open("/roles/e2")
    p.run(f"{field}.focus()")
    p.type("@")
    if (now := p.run("document.querySelectorAll('#write .calls button:not([hidden])').length")) != 4: return f"@ shows {now} names instead of 4"
    p.type("le")
    p.key("Enter", 13, "\r")
    if (now := p.run(f"{field}.value")) != "@c1 " or said(): return f"Enter behind half a name leaves {now!r} in the field, and the record has {said()}"
    p.type("look at the owls @zz")
    p.key("Enter", 13, "\r")
    if not until(said): return "Enter doesn't send once no name fits"
    if not p.until("document.querySelector('#went').innerText.includes('@Lead look at the owls')"): return "the call doesn't have the name of the agent"
    p.type("@c1 the second point is wrong, ask @che")
    if not p.until("!!document.querySelector('#write.calling')"): return "the names don't open behind the second @"
    for _ in range(28): p.key("ArrowLeft", 37, "")
    if not p.until("!document.querySelector('#write.calling')"): return "the names stay open when the cursor leaves the @, and Enter would eat words"

def closed_is_closed(p, agent):
    top = "document.querySelector('#scroll').scrollTop"
    p.open("/roles/project")
    p.press("document.querySelector('a[href=\"q1\"]')")
    p.until("location.pathname === '/roles/q1'")
    p.press("document.querySelector('#at-e2')")
    # The numbers of the runs come a moment later and move what stands below them.
    p.until("location.pathname === '/roles/e2' && !!document.querySelector('#plots')")
    p.press("document.querySelector('#comments-over summary')")
    p.press("document.querySelector('#comments-over .mark')")
    if not p.until("!!document.querySelector('.beside')"): return "a click on a comment doesn't open it"
    p.press("document.querySelector('.beside [title=\"the next one\"]')")
    p.until("location.search.endsWith('e2.12')")
    p.run(f"{top} = 300")
    p.key("Escape", 27)
    if not p.until("!document.querySelector('.beside') && !location.search"): return "Escape doesn't close the comment"
    if (now := p.run(top)) != 300: return f"closing a comment moves the page from 300 to {now} px"
    p.run("history.back()")
    if not p.until("location.pathname === '/roles/q1'"): return f"back from a closed comment leads to {p.run('location.href')}"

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

def answered_in_its_place(p, agent):
    for bird in "owls", "ducks": ask(agent, bird)
    p.open("/roles/")
    first, second = p.run(f"{CARDS}.map(c => c.id)")
    line = f"document.getElementById('{first}')"
    p.press(f"{line}.querySelector('button')")
    if not p.until(f"{line}?.className === 'said' && {line}.innerText.includes('You said: Yes.')"): return "after a click on Yes no line says so where the card was"
    if not p.run(f"{line}.nextElementSibling.id === '{second}' && document.getElementById('{second}').className === 'ask'"): return "the second card isn't below the line"
    p.until("!document.querySelector('.late')")
    p.press(f"{line}.querySelector('button')")
    if not p.until(f"{line}?.className === 'ask'"): return "Take it back doesn't bring the card back"
    p.until("!document.querySelector('.late')")
    p.press(f"{line}.querySelector('button')")
    p.until(f"{line}?.className === 'said'")
    agent("hound check")
    if not p.until(f"!{line}"): return "the line stays although an agent has seen the answer"

def read_answers_stay(p, agent):
    p.open("/roles/")
    rows, focus = "[...document.querySelectorAll('#answers .row')].map(r => r.id)", "document.activeElement"
    places = "[document.querySelector('#scroll').scrollTop, ...[...document.querySelectorAll('#answers .row')].map(r => r.getBoundingClientRect().top)]"
    for _ in range(2): p.key("j", 74, "j")
    row, all, before = p.run(f"{focus}.id"), p.run(rows), p.run(places)
    if row != all[1]: return f"j twice leads to {row}, not to the second answer"
    p.key("Enter", 13, "\r")
    if not p.until("!!document.querySelector('#thread')"): return "Enter doesn't open the answer"
    p.until("performance.getEntriesByType('resource').some(e => /seen\\?e\\d+=/.test(e.name) && e.responseEnd)")
    p.run("history.back()")
    if not p.until(f"document.getElementById('{row}')?.classList.contains('read')"): return "the answer that was read isn't there in grey"
    if not p.until(f"{focus}.id === '{row}'"): return f"the row that was open has no focus, but {p.run(f'{focus}.id')!r}"
    if (now := [p.run(rows), p.run(places)]) != [all, before]: return f"the list moved: {before} became {now[1]}"
    p.press("document.querySelector('button[data-read]')")
    if not p.until("!document.querySelector('button[data-read]')"): return "the button doesn't mark them as read"
    if p.run(rows) != all: return "answers vanish with the button"

def details_in_a_narrow_window(p, agent):
    p.chrome.ask("Emulation.setDeviceMetricsOverride", p.tab, width=900, height=800, deviceScaleFactor=1, mobile=False)
    for leave in (lambda: p.key("Escape", 27), lambda: p.press("document.querySelector('#nav-graph')")):
        p.open("/roles/e2")
        p.press("document.querySelector('#side summary')")
        if not p.run("document.querySelector('.facts').offsetHeight"): return "a click on Details shows none"
        leave()
        if not p.until("!document.querySelector('#side[open]')"): return "the details stay over the page"

def the_map_answers_the_mouse(p, agent):
    card, sign = "document.querySelector('#card')", "document.querySelector('#e3')"
    in_sight = f"(e => {{ const r = e.getBoundingClientRect(); return e.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)) }})({sign})"
    for width in 1280, 1024:
        p.chrome.ask("Emulation.setDeviceMetricsOverride", p.tab, width=width, height=800, deviceScaleFactor=1, mobile=False)
        p.open("/roles/graph")
        p.mouse("mouseMoved", p.middle(sign))
        says = f"!{card}.hidden && {sign}.getAttribute('aria-label') === [...{card}.children].map(c => c.textContent).join('\\n')"
        if not p.until(says): return f"the mouse on a sign shows no card at {width}"
        signs = "document.querySelectorAll('#map .sign').length"
        before, said = p.run(signs), agent("hound new --idea 'Do owls count as birds too?'")
        # The others move when the new one comes, so only then the mouse can stand on one.
        if not p.until(f"{signs} > {before}"): return f"the map doesn't show what is new: {said}"
        p.mouse("mouseMoved", p.middle(sign))
        if not p.until(says): return "the card is gone after the page changed by itself"
        p.mouse("mouseMoved", (1, 1))
        if not p.until(f"{card}.hidden && !document.querySelector('.aimed')"): return "the card stays when the mouse has left"
        p.click(p.middle(sign))
        if not p.until(f"!!document.querySelector('.beside') && {sign}.matches('.on')"): return f"a click on a sign opens nothing at {width}"
        if not p.until(in_sight): return f"the sign that stands beside the map is out of sight at {width}"
        if p.run("(s => s.scrollWidth > s.clientWidth)(document.querySelector('#scroll'))"): return f"the map is wider than its place at {width}"
        p.run("history.back()")
        if not p.until("!document.querySelector('.beside') && !location.search"): return "back doesn't close what stands beside the map"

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
        for f in moved_under_the_mouse, two_ask_at_once, answered_in_its_place, read_answers_stay, what_is_read_stays, words_that_nobody_sent, words_go_to_no_other_page, words_in_find, half_a_name, closed_is_closed, said_beside, the_map_answers_the_mouse, menus, details_in_a_narrow_window, back_to_the_same_place:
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
