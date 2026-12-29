"""Kills the server again and again while chats grow, are packed and are searched. In the end every step has to be there.
tests/pack.py [KILLS]"""
import json, os, random, shutil, signal, subprocess, sys, tempfile, time

HOUND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "hound")
KILLS, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 25, 7
rng = random.Random(SEED)
box = os.path.realpath(tempfile.mkdtemp(prefix="hound-pack."))
logs, top = box + "/user/.claude/projects/-birds", box + "/birds"
WORDS = "loss smew \\ \"quoted\" \x1b[31mred\x1b[0m ünlü 🦉 0.125 \t owls".split(" ")


def env(home):
    return {"PATH": os.environ["PATH"], "HOME": box + "/user", "HOUND_HOME": home, "TMPDIR": box}


def new_home(home):
    os.makedirs(home + "/projects/birds")
    json.dump({"top": top, "chats": True}, open(home + "/projects/birds/options.json", "w"))
    open(home + "/projects/birds/record.jsonl", "w").write('{"format":1}\n')


def hound(home, *words):
    return subprocess.Popen([HOUND, *words], cwd=top, env=env(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def server(home):
    """The server of this test: the one that holds the lock in our own folder."""
    return [int(p) for p in subprocess.run(["lsof", "-t", home + "/server.lock"], capture_output=True, text=True).stdout.split()]


def kill(pids):
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def line(chat, n):
    if n % 2 == 0:
        what = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"{chat}-{n}", "name": "Bash", "input": {"command": f"make {chat} {n}"}}]}}
    else:
        size = rng.choice([0, 1, 1, 8, 8, 60, 60, 400, 4000])
        text = f"mark{chat}x{n} " + "\n".join(" ".join(rng.choices(WORDS, k=6)) for _ in range(size))
        what = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"{chat}-{n - 1}", "content": text}]}}
    return json.dumps({"uuid": f"{chat}u{n}", "cwd": top, "timestamp": "2026-12-28T17:40:28.209Z", **what}, ensure_ascii=n % 3 == 0) + "\n"


def whole(path, sizes):
    data = b""
    if sizes["ends"]:
        data = subprocess.run(["zstd", "-dcq"], input=open(path + ".zst", "rb").read()[: sizes["packed"][-1]], stdout=subprocess.PIPE, check=True).stdout
        assert len(data) == sizes["ends"][-1], path
    return data + (open(path, "rb").read()[: sizes["plain"]] if sizes["plain"] else b"")


def steps(home):
    """What the files hold, read without hound: the last word on every step, by the agent's own name of the chat."""
    chats, found = home + "/projects/birds/chats/", {}
    for name in [f[:-5] for f in os.listdir(chats) if f.endswith(".json")]:
        done = json.load(open(chats + name + ".json"))
        outs, all = whole(chats + name + ".out", done["outs"]), {}
        for row in whole(chats + name + ".jsonl", done["words"]).splitlines():
            step = json.loads(row)
            if "out" in step:
                spot = step.pop("out")
                step["output"] = outs[spot["at"] : spot["at"] + spot["len"]].decode()
            all[step["n"]] = step
        found[done["session"]] = (name, all)
    return found


def read_all(home, count):
    """Waits until the server has read this many steps."""
    end = time.monotonic() + 60
    while time.monotonic() < end:
        hound(home, "show", "project").communicate()
        try:
            if sum(len(s) for _, s in steps(home).values()) == count and hound(home, "find", "nothing-of-it").wait() == 0:
                return
        except (OSError, ValueError, AssertionError, KeyError, subprocess.CalledProcessError):
            pass
        time.sleep(0.2)
    raise AssertionError("the server didn't read everything")


def to_old(home):
    """As a hound before this one kept chats: outputs in the lines, one length."""
    chats = home + "/projects/birds/chats/"
    for name, all in steps(home).values():
        text = "".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) + "\n" for s in all.values())
        done = json.load(open(chats + name + ".json"))
        del done["words"], done["outs"]
        open(chats + name + ".jsonl", "w").write(text)
        json.dump({**done, "size": len(text.encode())}, open(chats + name + ".json", "w"))
        if os.path.exists(chats + name + ".out"):
            os.remove(chats + name + ".out")


try:
    os.makedirs(logs), os.makedirs(top + "/.hound")
    json.dump({"name": "birds"}, open(top + "/.hound/project.json", "w"))
    ours, count = box + "/home", {c: 400 for c in "abcd"}
    for c in count:
        open(f"{logs}/{c}.jsonl", "w").write("".join(line(c, n) for n in range(count[c])))
    new_home(ours)
    read_all(ours, sum(count.values()) // 2)
    kill(server(ours))
    to_old(ours)
    asked = wrong = packed = again = hits = 0
    span = 0.3
    for i in range(KILLS):
        for c in count:
            with open(f"{logs}/{c}.jsonl", "a") as log:
                for _ in range(rng.randrange(0, 10)):
                    log.write(line(c, count[c]))
                    count[c] += 1
        # Known before the work begins, because finding it takes longer than the work.
        hound(ours, "show", "project").communicate()
        pids = server(ours)
        tidy = hound(ours, "tidy")
        c, n = rng.choice("abcd"), rng.randrange(200) * 2 + 1
        find = hound(ours, "find", f"mark{c}x{n}", "--outputs")
        time.sleep(rng.random() * span)
        kill(pids)
        hits += len(pids)
        said = find.communicate(timeout=30)[0]
        # A command whose server is gone says so, and the next server has to know the answer.
        if "stopped while it worked on this" in said:
            again += 1
            said = hound(ours, "find", f"mark{c}x{n}", "--outputs").communicate(timeout=60)[0]
        asked += 1
        wrong += f":{(n - 1) // 2 + 1} " not in said
        if f":{(n - 1) // 2 + 1} " not in said:
            print(f"kill {i}: mark{c}x{n} wasn't found:\n{said[:600]}")
        through = tidy.wait(timeout=30) == 0
        packed += through
        # However fast the machine is, about half of the kills come in the middle of the work.
        span *= 0.9 if through else 1.1
    read_all(ours, sum((v + 1) // 2 for v in count.values()))
    assert hound(ours, "tidy").wait() == 0
    left = [f for f in os.listdir(ours + "/projects/birds/chats") if f.endswith((".jsonl", ".out"))]
    # An untouched copy: one server that reads the same logs in one go.
    other = box + "/other"
    new_home(other)
    read_all(other, sum((v + 1) // 2 for v in count.values()))
    a, b = steps(ours), steps(other)
    for c in count:
        for n, step in b[c][1].items():
            assert a[c][1].get(n) == step, f"step {n} of {c}: {str(a[c][1].get(n))[:300]} instead of {str(step)[:300]}"
        assert len(a[c][1]) == len(b[c][1])
    assert not left, f"not packed: {left}"
    assert not wrong, f"{wrong} of {asked} searches missed something"
    assert not [f for f in os.listdir(ours + "/mail") if f.endswith((".taken", ".json"))]
    # Damage is said, and stays as it is.
    name = ours + "/projects/birds/chats/" + a["a"][0]
    with open(f"{logs}/a.jsonl", "a") as log:
        log.write(line("a", 100_000) + line("a", 100_002))
    until = time.monotonic() + 20
    while not (os.path.exists(name + ".jsonl") and os.path.getsize(name + ".jsonl") > 5) and time.monotonic() < until:
        time.sleep(0.1)
    os.truncate(name + ".jsonl", os.path.getsize(name + ".jsonl") - 5)
    cut = open(name + ".jsonl", "rb").read()
    for words, wanted in [(["show", a["a"][0]], "1 step can't be read"), (["find", "smew", "--chats"], "could not read 1 part"), (["tidy"], "not packed   chats/"), (["tidy"], "damaged      ")]:
        said = hound(ours, *words).communicate()[0]
        assert wanted in said, f"{words}: {said[:600]}"
    assert open(name + ".jsonl", "rb").read() == cut
    print(f"ok: {hits} of {KILLS} kills hit a server, {sum(len(s) for _, s in a.values())} steps are the same, {asked} searches found their step, {again} of them when asked again, tidy was through {packed} times")
finally:
    for home in ("/home", "/other"):
        kill(server(box + home))
    shutil.rmtree(box, ignore_errors=True)
