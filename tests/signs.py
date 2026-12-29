#!/usr/bin/env python3
"""Does every answer that rests on an open mistake, or on something marked wrong, say so, and no other?
usage: [HOUND=/other/program] tests/signs.py [FIRST HOW_MANY], after ./see has built the program. More than 200 projects at once can end the server.
It makes up projects, works out from their bare entries what is right, and compares that with the pages, hound show and the lists.
The rule stands here a second time, on purpose. Whoever changes "Doubt" or "An open mistake" in docs/how-it-works.md changes it here too."""
import collections, html, http.client, importlib.util, json, math, os, pathlib, random, re, sys, tempfile, time, urllib.request
from importlib.machinery import SourceFileLoader

TOP = pathlib.Path(__file__).resolve().parent.parent
see = importlib.util.module_from_spec(importlib.util.spec_from_loader("see", loader := SourceFileLoader("see", str(TOP / "see"))))
loader.exec_module(see)
HOUND, OWNER = {"who": "hound"}, {"who": "owner"}
AUTHOR, CRITIC, CHECKER, READER = ({"who": "agent", "chat": f"c{i}"} for i in range(1, 5))
Post = collections.namedtuple("Post", "n name minute thread by kind what")

class Project:
    """The entries of a project, and what stands after them: the thread around each, the answers in each, and what is gone since which entry."""
    def __init__(self): self.posts, self.around, self.answers, self.gone = [], {"project": None}, collections.defaultdict(list), {}
    def say(self, thread, by, kind, from_words=False, **what):
        n, place = len(self.posts) + 1, sum(p.thread == thread for p in self.posts) + 1
        post = Post(n, f"{thread}.{place}", self.posts[-1].minute if from_words else n, thread, by, kind, what)
        self.posts.append(post)
        if kind in ("opened", "started"): self.around[what["id"]] = thread
        elif kind == "moved": self.around[thread] = what["to"]
        elif kind == "result": self.answers[thread].append(post)
        elif kind == "deleted": self.gone[what["on"]] = n
        elif kind == "taken_back": self.take_back(next(p for p in self.posts if p.name == f"{thread}.{what['post']}"), n)
        return post
    def take_back(self, post, since):
        self.gone[post.name] = since
        if post.kind != "result": return
        self.answers[post.thread].remove(post)
        # It "takes the links along that hound made from its words, unless a later answer of the same experiment, or of the project, can need them".
        if post.thread[0] != "q" and any(a.n > post.n for a in self.answers[post.thread]): return
        self.gone |= {p.name: since for p in self.posts if p.kind == "linked" and (p.thread, p.minute) == (post.thread, post.minute)}
    def standing(self, kind, **what):
        return [p for p in self.posts if p.kind == kind and not {p.name, p.thread} & self.gone.keys() and what.items() <= p.what.items()]
    def outward(self, thread): return [thread, *self.outward(self.around[thread])] if thread else []
    def home(self, name):
        """A run belongs to its experiment. "A comment on a program without an experiment counts for that program only." """
        thread = name.split(".")[0]
        return self.around[thread] if thread[0] == "r" and self.around[thread] != "project" else thread
    def good_runs(self): return [p.thread for p in self.posts if p.kind == "ended" and p.what["how"]["code"]["0"] == 0]

    # What is right. The quotes are from docs/how-it-works.md. Pairs are always (what rests, what it rests on).
    def answers_rest_on(self):
        """For doubt. "Links go to a result, not to an experiment", so an answer is a post here, such as e1.5. A thread rests on its last one."""
        pairs = [(thread, answers[-1].name) for thread, answers in self.answers.items() if answers]
        # "An answer rests on what it names,"
        pairs += [(answer.name, run) for answer in self.standing("result") for run in answer.what["runs"]]
        # "on what its experiment builds on".
        for link in self.standing("linked", tie="builds_on"):
            if link.what["source"] == "guessed": continue # "Guessed links don't count,"
            answers = self.answers[link.thread]
            # "nor does what only an older answer to a question named": there a link belongs to the answer before it.
            if link.thread[0] == "q": answers = [a for a in answers if a.n < link.n][-1:] or answers
            pairs += [(user, link.what["to"].split(":")[0]) for user in [a.name for a in answers] or [link.thread]]
        return pairs
    def threads_rest_on(self):
        """For open mistakes: the same of the last answers, but between whole threads."""
        last = {answers[-1].name for answers in self.answers.values() if answers} | self.around.keys()
        pairs = [(self.home(user), self.home(ground)) for user, ground in self.answers_rest_on() if user in last]
        # "on everything inside it, hidden or not". An experiment without an answer has nothing to rest on yet.
        inside = [t for t in self.around if t not in self.gone and (t[0] == "q" or self.answers[t])]
        return pairs + [(outer, thread) for thread in inside for outer in self.outward(thread)[1:]]
    def reached(self, start, pairs, checked, since):
        """All that rests on the start, "and so on". It "stops where the owner or another chat than its author has said since" that it holds."""
        found, todo = set(), [start]
        while todo:
            ground = todo.pop()
            if ground in found or checked.get(ground, 0) > since: continue
            found.add(ground)
            todo += [user for user, other in pairs if other == ground]
        return found - {start}
    def doubts(self, checked):
        """The questions and experiments that have to be checked again, and since which entry."""
        # "It starts at a wrong run, result", or one that is taken back or deleted, and "goes to every result that stands on it".
        starts = [(mark.what["on"], mark.n) for mark in self.standing("mark", sign="wrong")] + list(self.gone.items())
        starts += [(post.name, self.gone[post.thread]) for post in self.posts if post.thread in self.gone]
        pairs, again = self.answers_rest_on(), {}
        for start, since in sorted(starts, key=lambda start: start[1]): again |= dict.fromkeys(self.reached(start, pairs, checked, since), since)
        return {place: since for place, since in again.items() if place in self.around and place[0] in "qe" and place not in self.gone}
    def open_mistakes(self):
        """Where one is open "until it is repaired or declined, also while it waits for the owner because two agents can't agree"."""
        proofs, found = set(self.good_runs()) - self.gone.keys(), set()
        for mistake in self.standing("mark", sign="mistake"):
            replies = [p.what for p in self.standing("answered", on=mistake.name)]
            if any(r.get("yes") is False or r.get("fixed") in proofs for r in replies): continue
            # One in an experiment inside another is one of both, also before the inner one has an answer.
            home = self.home(mistake.thread)
            found |= {home, *(outer for outer in self.outward(home) if outer[0] == "e")}
        return found
    def what_is_right(self):
        """What each answer has to name, and what has to be checked again."""
        # The last "mark checked" of each answer. "An author's own is only told." That of its last answer is the one of a thread.
        marks, checked = self.standing("mark", sign="checked"), {}
        for thread, answer in [(t, a) for t, answers in self.answers.items() for a in answers]:
            checked[thread] = checked[answer.name] = max([m.n for m in marks if m.what["on"] == answer.name and m.by != answer.by], default=0)
        pairs, again, names = self.threads_rest_on(), self.doubts(checked), {t: set() for t, answers in self.answers.items() if answers and t not in self.gone}
        # "An answer that is marked wrong or has to be checked again counts like an open mistake", but it "ends as a doubt does". No check ends a mistake.
        for start, since in [*dict.fromkeys(self.open_mistakes(), math.inf).items(), *again.items()]:
            for thread in self.reached(start, pairs, checked, since) & names.keys(): names[thread].add(start)
        return names, again

def made_up(rnd):
    """A project that nobody would think of."""
    project = Project()
    say, around, answers = project.say, project.around, project.answers
    def chance(much): return rnd.random() < much
    def threads(letters): return [t for t in around if t[0] in letters and t not in project.gone] # p is the project
    def exact(thread): return answers[thread][-1].name if answers[thread] else thread
    def opened(thread, letter, **what): return say(thread, AUTHOR, id=f"{letter}{len(threads(letter)) + 1}", **what).what["id"]
    def undo(post, by): say(post.thread, by, "taken_back", post=int(post.name.split(".")[1]), why="")
    def holds(thread, by): say(thread, by, "mark", sign="checked", on=exact(thread), text="It holds.")
    def read(thread, by, end=True):
        say(thread, by, "read", part=1, of=1, cut_files=0)
        if end: say(thread, by, "read_end")
    def link(thread, from_words=False):
        to = rnd.choice([t for t in around if t not in project.outward(thread)] or ["project"])
        if to == "project" or to[0] == "q" and not answers[to]: return
        place, tie = exact(to) + ":1" * (to[0] == "r" and chance(.5)), rnd.choice(["builds_on"] * 6 + ["see_also", "disagrees"])
        say(thread, AUTHOR, "linked", from_words, to=place, tie=tie, source="said")
    def answer(thread, runs):
        say(thread, AUTHOR, "result", text="It helps by 3 points.", runs=runs)
        for _ in range(rnd.choice([0, 0, 1, 2])): link(thread, from_words=True)
    def run(thread):
        name = opened(thread, "r", kind="started", run={"command": ["python", "x.py"], "host": "mac", "code": ""})
        for other in [r for r in threads("r") if around[r] != thread and chance(.12)]:
            say(name, HOUND, "linked", to=other, tie="builds_on", source=rnd.choice(["seen"] * 3 + ["guessed"]))
        say(name, HOUND, "ended", how={"code": {"0": 0 if chance(.85) else 1}}, ms=70000, files="all")
    def comment(thread, fate):
        if fate == "wrong": return say(thread, CRITIC, "mark", sign="wrong", on=exact(thread), text="It counts geese.")
        if fate == "owner": return say(thread, OWNER, "note", on=exact(thread), text="Why so few?")
        place = exact(thread) if thread[0] == "r" or chance(.5) else "x.py:4"
        post = say(thread, CRITIC, "mark", sign=fate if fate in ("decision", "look") else "mistake", on=place, text="It reads the old split.")
        def reply(by, **what): say(thread, by, "answered", on=post.name, text="I looked at it.", **what)
        proofs = [r for r in threads("r") if (r in project.good_runs()) == (fate == "repaired")]
        if fate in ("repaired", "failed") and proofs: reply(AUTHOR, fixed=rnd.choice(proofs))
        elif fate == "declined": reply(AUTHOR, yes=False)
        elif fate == "taken back": undo(post, CRITIC)
        for by in (AUTHOR, CRITIC) * 2 * (fate == "disputed"): reply(by)

    for i in range(1, 5): say("project", HOUND, "met", id=f"c{i}", program="codex", session=f"s{i}")
    steps = {"question": 13, "experiment": 20, "run": 20, "answer": 15, "link": 16, "hide": 2, "take back": 3, "move": 3}
    for step in rnd.choices(list(steps), steps.values(), k=rnd.randint(12, 42)):
        thread, old = rnd.choice(threads("qe") or ["project"]), [a for some in answers.values() for a in some]
        if step == "question": opened(rnd.choice(threads("pq")), "q", kind="opened", title="Does it help?")
        elif step == "experiment": say(opened(rnd.choice(threads("pqe")), "e", kind="opened", title="birds"), AUTHOR, "understood", text="We count birds.")
        elif step == "run": run(rnd.choice(threads("e") * 3 + ["project"]))
        elif step == "answer":
            thread = rnd.choice(threads("qe") * 3 + ["project"])
            answer(thread, [r for r in project.good_runs() if chance(.5 if around[r] == thread else .06)])
        elif step == "take back" and old: undo(rnd.choice(old), AUTHOR)
        elif thread == "project": continue
        elif step == "link": link(thread)
        elif step == "hide": say(thread, rnd.choice([OWNER, AUTHOR]), "hidden", why="old")
        elif step == "move" and thread[0] == "e":
            to = rnd.choice([t for t in threads("pqe") if thread not in project.outward(t)])
            if to != around[thread]: say(thread, AUTHOR, "moved", to=to)
    for thread in threads("qe"):
        if answers[thread] and chance(.9): (holds if thread[0] == "q" or chance(.5) else read)(thread, CHECKER)
    # Some read while something is marked wrong, and say what holds before they end.
    readings = [t for t in threads("e") if answers[t] and chance(.2)]
    for thread in readings: read(thread, READER, end=False)
    # In half of the projects something is marked wrong, and the work goes on after that.
    goes_on = chance(.5)
    fates = ["open"] * 2 + (["wrong"] * 3 if goes_on else ["repaired", "failed", "declined", "taken back", "disputed", "decision", "look", "owner"])
    for thread in rnd.sample(threads("qer"), min(len(threads("qer")), rnd.randint(1, 4))): comment(thread, rnd.choice(fates))
    for thread in threads("qer"):
        if chance(.03) and thread not in around.values(): say("project", OWNER, "deleted", on=thread)
    for thread in [t for t in threads("qe") if goes_on and answers[t]]:
        if chance(.2): answer(thread, [r for r in answers[thread][-1].what["runs"] if r not in project.gone])
        # Who reads it to the end without a word that it holds ends no doubt.
        if thread[0] == "e" and chance(.2): read(thread, CHECKER)
        if chance(.4): holds(thread, rnd.choice([CHECKER, CHECKER, OWNER, AUTHOR]))
    for thread in [t for t in readings if t not in project.gone]:
        if goes_on and chance(.5): holds(thread, READER)
        say(thread, READER, "read_end")
    return project

def named(words): return set(re.findall(r"\b[qer]\d+\b", words.split("ests on")[1].split(", which")[0])) if "ests on" in words else set()

def on_a_page(text, names, again):
    """Every sign with what is wrong about it, or nothing."""
    for thread, sign, words in re.findall(r'href="(?:\./)?(?:\?at=)?([qe]\d+)[^"]*"[^>]*><i class="i-(\w+)" title="([^"]*)"', text):
        words = html.unescape(words)
        # The sign of a comment, not of an answer.
        if thread not in names or sign == "talk" or words == "open" or words.startswith(("repaired in", "tried to repair")): continue
        fault = ""
        if sign != "ask" and ("heck again" in words) != (thread in again): fault = "CHECK AGAIN DIFFERS"
        elif names[thread] and sign == "good": fault = "GREEN OVER A MISTAKE"
        elif words.startswith("What you wrote"): pass # It waits for the agent, and that goes first.
        elif names[thread] and sign in ("said", "mend") and not named(words): fault = "SILENT"
        elif named(words) - names[thread]: fault = "FALSE ALARM"
        yield fault, thread, words

def in_a_list(text, names, again):
    for line in text.splitlines():
        row = re.match(r"  ([qe]\d+) ", line)
        if not row or row[1] not in names or any(words in line for words in ("to repair", "for the owner", "answered, but")): continue
        right = ("check again" in line, "rests on" in line) == (row[1] in again, bool(names[row[1]]) and row[1] not in again)
        yield "" if right else "ROW DIFFERS", row[1], line

def main():
    # Only one project in 80 shows what was wrong in caead20, the last program before all was repaired. Four of these do.
    first, many = map(int, sys.argv[1:] or (1987, 40))
    program, faults, right = pathlib.Path(os.environ.get("HOUND", TOP / "build/hound")).resolve(), collections.Counter(), collections.Counter()
    with tempfile.TemporaryDirectory(prefix="hound-signs.", ignore_cleanup_errors=True) as box:
        box, projects = pathlib.Path(box).resolve(), {f"p{seed}": made_up(random.Random(seed)) for seed in range(first, first + many)}
        for name, project in projects.items():
            at = lambda post: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(1796000000 + 60 * post.minute))
            lines = [{"format": 2}] + [{"n": p.n, "at": at(p), "in": p.thread, "by": p.by, "what": {"kind": p.kind, **p.what}} for p in project.posts]
            theirs = box / "home/projects" / name
            options = {"top": str(box / name), "chats": False}
            for file, rows in (box / name / ".hound/project.json", [{"name": name}]), (theirs / "options.json", [options]), (theirs / "record.jsonl", lines):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows))
        with see.server(see.State("signs | empty | /"), program, box) as (door, sh):
            def page(path):
                who = {"Host": f"hound.localhost:{door['port']}", "Cookie": f"hound-{door['port']}={door['key']}"}
                ask = urllib.request.Request(f"http://127.0.0.1:{door['port']}{path}", headers=who)
                try: return urllib.request.urlopen(ask, timeout=60).read().decode()
                except (OSError, http.client.HTTPException) as e: sys.exit(f"NO PAGE {path}: {e}\n{(box / 'home/server.log').read_text()[-900:]}")
            for name, project in projects.items():
                names, again = project.what_is_right()
                threads = [t for t in project.around if t[0] in "qe" and t not in project.gone]
                asked = [*names, *(t for t in ("project", *threads) if t not in names and t[0] != "e")]
                said = sh(f"cd {box / name} && for t in {' '.join(asked)}; do {program} show $t; printf '\\0'; done").stdout.decode().split("\0")
                looks = [(f"/{name}/{at}", on_a_page(page(f"/{name}/{at}"), names, again)) for at in ("", "project", "graph", *threads)]
                for thread, text in zip(asked, said):
                    if thread in names:
                        line = next((line for line in text.splitlines() if line.startswith("but ") and "rests on" in line), "")
                        right_there = bool(names[thread]) == bool(line) and named(line) <= names[thread]
                        looks.append((f"hound show {thread}", [("" if right_there else "SHOW DIFFERS", thread, line)]))
                    if thread[0] != "e": looks.append((f"the list of {thread}", in_a_list(text, names, again)))
                for where, found in looks:
                    for fault, thread, words in found:
                        faults[fault] += bool(fault)
                        if not fault: right[where.split("/")[0].split(" ")[0]] += "ests on" in words
                        elif faults[fault] <= 6:
                            print(f"{fault}: {name} {thread} in {where} says {words!r}. Right: rests on {sorted(names[thread])}, check again {thread in again}")
    for fault, times in (+faults).items(): print(f"{times} times {fault}")
    # If hound says it in other words one day, this must not pass because it finds none of them.
    blind = many >= 40 and len(+right) < 3
    if blind: print("BLIND: \"rests on\" has to be found on pages, in hound show and in lists, and one of them has none")
    sys.exit(bool(+faults) or blind)

if __name__ == "__main__": main()
