"""Runs on another machine, with the real program and a stand-in for ssh: it runs the command in a made-up home, and
breaks the line at a random place as often as the file "breaks" says. With --slurm nothing is made up: the machine is
this one, over its own ssh server and its real queue. That is only for the machine of .github/workflows/away.yml."""
import concurrent.futures, contextlib, hashlib, json, os, pathlib, random, re, shutil, signal, subprocess, sys, tempfile, time

HOUND = pathlib.Path(__file__).resolve().parent.parent / "build/hound"
SSH = r'''#!/usr/bin/env python3
import os, pathlib, random, subprocess, sys, threading
far, words = pathlib.Path(os.environ["FAR"]), sys.argv[1:]
while words[0].startswith("-"): words = words[2 if words[0] == "-o" else 1:]
assert words[0] == "lab", words
# "off" can let only a stop through, which is in a hurry.
if (far / "off").exists() and not ("ConnectTimeout=3" in sys.argv and (far / "off").read_text()): sys.exit("ssh: connect to host lab: Operation timed out") or 255
left, room = far / "breaks", 1 << 60
talk = "bash -ls" in words[1]
if talk: (far / "line").write_text(str(os.getpid()))
if talk and left.exists() and int(left.read_text()) > 0:
    left.write_text(str(int(left.read_text()) - 1))
    room = random.randrange(12000)
job = subprocess.Popen(["/bin/sh", "-c", " ".join(words[1:])], cwd=far, stdin=0, stdout=subprocess.PIPE, start_new_session=True,
    env={"HOME": str(far), "USER": "me", "PATH": os.environ["PATH"]})
while room > 0 and (data := os.read(job.stdout.fileno(), min(room, 65536))):
    os.write(1, data)
    room -= len(data)
os._exit(255 if room <= 0 else job.wait())
'''
# A queue that lets a job wait until the file "go" is there.
QUEUE = {
    "sbatch": '[ ! -e ~/busy ] || { echo "Socket timed out on send/recv operation" >&2; exit 1; }; for f; do :; done; for a; do case $a in --output=*) o=${a#*=} ;; esac; done; set -m; (while [ ! -e ~/go ]; do sleep 0.1; done; exec bash "$PWD/$f") >>"$o" 2>&1 & echo $! >~/pid; echo 4711',
    "squeue": 'if ! kill -0 "$(cat ~/pid)" 2>/dev/null; then echo "slurm_load_jobs error: Invalid job id specified"; exit 1; elif [ -e ~/go ]; then echo RUNNING; else echo PENDING; fi',
    "scancel": 'kill -KILL -- "-$(cat ~/pid)"',
}
# What a login there does: it talks, and it can hold a script back before its first line or at its checkout.
LOGIN = r'''echo no module file found
export PATH=~/bin:$PATH
if [ -e ~/hold ] && mkdir ~/held 2>/dev/null; then echo $$ >~/held/new; mv ~/held/new ~/held/pid; while [ -e ~/hold ]; do sleep 0.05; done; fi
'''
GIT = r'''#!/bin/bash
n=1
case "$*" in *read-tree*) while [ -e ~/hold$n ] && ! mkdir ~/checkout$n 2>/dev/null; do n=$((n + 1)); done; while [ -e ~/hold$n ]; do sleep 0.05; done ;; esac
PATH=${PATH#~/bin:} exec git "$@"
'''.replace("~/bin:", '"$HOME"/bin:')
PROGRAM = '''import csv, json, os, pathlib, random, sys, time
r = random.Random(7)
for i in range(300):
    sys.stdout.buffer.write(bytes(r.randrange(256) for _ in range(r.randrange(1500))) + b"\\n")
    sys.stdout.flush()
    if i % 10 == 0: time.sleep(.05)
print("data", open("data/birds/a.txt").read().strip(), "code", open("settings.txt").read().strip(), os.environ["HOUND_RUN"], sys.argv[1:])
pathlib.Path("out").mkdir()
with open("out/loss.csv", "w") as f: csv.writer(f).writerows([["step", "loss"], [1, 0.5], [2, 0.25]])
pathlib.Path("out/model.pt").write_bytes(bytes(2_000_000))
sys.exit(3)
'''
failed = 0
LONG = f"9{os.getpid()}" # seconds, and nobody else sleeps so long

def has(name, wanted, found):
    global failed
    if wanted in found: return
    failed = 1
    print(f"FAIL {name}\n  wanted: {wanted}\n  found:  {found[-1500:]}")

def until(name, what, seconds=60):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if found := what(): return found
        time.sleep(.05)
    has(name, "it happens", f"not in {seconds}s")

@contextlib.contextmanager
def project(slurm):
    box = pathlib.Path(tempfile.mkdtemp(prefix="hound-away.")).resolve()
    far, birds, home = (pathlib.Path.home() if slurm else box / "far"), box / "birds", box / "home"
    for d in far, birds / "data/birds", box / "bin", home / "machines", box / "user": d.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "HOUND_HOME": str(home), "FAR": str(far)}
    if not slurm:
        env |= {"HOME": str(box / "user"), "PATH": f"{box}/bin:{os.environ['PATH']}"}
        for name, text in {"ssh": SSH, **{n: "#!/bin/bash\n" + t for n, t in QUEUE.items()}}.items():
            (box / "bin" / name).write_text(text)
            (box / "bin" / name).chmod(0o755)
        (far / ".bash_profile").write_text(LOGIN)
        (far / "bin").mkdir()
        (far / "bin/git").write_text(GIT)
        (far / "bin/git").chmod(0o755)
    (box / "there").mkdir()
    (box / "there/a.txt").write_text("64 birds")
    m = {"ssh": "localhost" if slurm else "lab", "dir": f"hound-{box.name}", "data": {"data/birds": str(box / "there")}}
    (home / "machines/lab.json").write_text(json.dumps({**m, **({"start": ["sbatch", "--time=5"]} if slurm else {})}))
    (home / "machines/queue.json").write_text(json.dumps({**m, "start": ["sbatch", "--time=5"]}))
    subprocess.run("git init -q && printf 'data/\nold/\n' >.gitignore && git add .gitignore && git -c user.name=me -c user.email=me@here commit -qm first", shell=True, cwd=birds, check=True)
    (birds / "data/birds/a.txt").write_text("only here")
    (birds / "train.py").write_text(PROGRAM)
    (birds / "settings.txt").write_text("not committed")
    def hound(*words, **more): return subprocess.run([HOUND, *words], cwd=birds, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=300, **more)
    hound("init")
    hound("new", "the split", "--own", "to see it", "-u", "We want to know whether a run on another machine looks like one here, so we start some and compare what hound says of them.")
    try: yield box, far, birds, hound
    finally:
        for pid in subprocess.run(["lsof", "-t", home / "server.lock"], capture_output=True, text=True).stdout.split(): os.kill(int(pid), signal.SIGKILL)
        shutil.rmtree(far / m["dir"], ignore_errors=True)
        shutil.rmtree(box, ignore_errors=True)

def text(done): return (done.stdout + done.stderr).decode(errors="replace")

def tries(slurm, breaks):
    with project(slurm) as (box, far, birds, hound):
        # What it has to print: the same program, started here in a folder like the one there.
        alone = box / "alone"
        shutil.copytree(birds, alone, ignore=shutil.ignore_patterns(".git", ".hound"))
        (alone / "data/birds/a.txt").write_text("64 birds")
        wanted = subprocess.run([sys.executable, "train.py", "--lr", "a 'b' $c"], cwd=alone, env={**os.environ, "HOUND_RUN": "r1 python3"}, capture_output=True).stdout
        if not slurm: (far / "breaks").write_text(str(breaks))
        began = time.monotonic()
        done = hound("run", "e1", "--on", "lab", "--", "python3", "train.py", "--lr", "a 'b' $c")
        took = time.monotonic() - began
        has("its end code", "3", str(done.returncode))
        has("the same bytes", hashlib.sha256(wanted).hexdigest(), f"{hashlib.sha256(done.stdout).hexdigest()} {len(done.stdout)} of {len(wanted)} bytes, {done.stderr}")
        if not slurm: has("so many breaks", "0", (far / "breaks").read_text())
        shown = text(hound("show", "r1")) + text(hound("show", "r1.2"))
        for words in "failed with 3", " on lab", ".hound/files/e1/r1/out/loss.csv", "0.25", "work/out/model.pt, 2.0 MB", "hound can't see what it read": has("show", words, shown)
        print(f"{len(wanted)} bytes over {0 if slurm else breaks} breaks in {took:.1f}s")

        has("one that works", "[0] fine", f"[{(ok := hound('run', 'e1', '--on', 'lab', '--', 'echo', 'fine')).returncode}] {ok.stdout.decode()}")
        has("only what is missing is sent", "r1-", " ".join(os.listdir(far / f"hound-{box.name}/birds")))
        hound("run", "e1", "--bg", "--on", "lab", "--", "sh", "-c", f"echo begun; sleep {LONG} & wait")
        until("it runs", lambda: "1  begun" in text(hound("show", "r3")))
        has("stop", "r3 is stopped", text(hound("stop", "r3")))
        has("it was stopped", "stopped, ", text(hound("show", "r3")))
        alive = lambda: f"sleep {LONG}" in subprocess.run(["ps", "-A", "-o", "args="], capture_output=True, text=True).stdout
        until("nothing of it goes on there", lambda: not alive(), 40)

        # A job that is ended behind the back of hound.
        hound("run", "e1", "--bg", "--on", "lab", "--", "sh", "-c", "echo x,y >a.csv; echo 1,2 >>a.csv; echo begun; sleep 100 & wait")
        until("it runs too", lambda: "1  begun" in text(hound("show", "r4")))
        job = next((far / f"hound-{box.name}/birds").glob("r4-*/job")).read_text().strip()
        subprocess.run(["scancel", job] if slurm else ["kill", "-KILL", "--", f"-{job}"], check=True)
        shown = text(hound("wait", "r4"))
        for words in "lost, ", "nobody saw how it ended", "r4/a.csv": has("a job that vanished", words, shown + text(hound("show", "r4")))

        if slurm:
            # There is one processor, so the second has to wait for the first.
            hound("run", "e1", "--bg", "--on", "lab", "--", "sleep", "20")
            hound("run", "e1", "--bg", "--on", "lab", "--", "echo", "after it")
            until("it waits", lambda: re.search("r6 .* waits in the queue of lab, job \\d+\n", text(hound("show", "runs"))))
            has("then it runs", "r6  echo after it   ok, ", text(hound("wait", "r6")))
            return
        waits = lambda: "waits in the queue of queue, job 4711" in text(hound("show", "runs"))
        hound("run", "e1", "--bg", "--on", "queue", "--", "echo", "from the queue")
        until("it waits", waits)
        has("so does the first look", "r5          waits in the queue of queue, job 4711", text(hound()))
        (far / "go").touch()
        has("then it runs", "r5  echo from the queue   ok, ", text(hound("wait", "r5")))
        has("what it printed", "from the queue", text(hound("show", "r5")))

        hound("run", "e1", "--bg", "--on", "lab", "--", "sh", "-c", "echo begun; sleep 100")
        until("it runs again", lambda: "1  begun" in text(hound("show", "r6")))
        (far / "off").touch()
        said = text(hound("stop", "r6"))
        has("a machine that is away", "r6 is over here, but lab couldn't be reached to stop job ", said)
        subprocess.run(["kill", "-KILL", "--", said.split("kill -- ")[1].split()[0]], check=True)
        has("nothing starts there", "nothing was started on lab. ssh: connect to host lab: Operation timed out", text(hound("run", "e1", "--on", "lab", "--", "true")))
        has("an unknown machine", "hound knows no machine mars, only ", text(hound("run", "e1", "--on", "mars", "--", "true")))
        record = box / "home/projects/birds/record.jsonl"
        lines = record.read_text().count("\n")
        with record.open("a") as f: f.write(json.dumps({"n": lines, "at": "2026-12-28T12:00:00.000Z", "in": "e1", "by": {"who": "owner"}, "what": {"kind": "fence", "off": "network", "open": False}}) + "\n")
        has("a fence", "not started: a fence holds for this run, and it wouldn't hold on lab", text(hound("run", "e1", "--on", "lab", "--", "true")))
        has("options", "lab, ssh lab. To run there: hound run e48 --on lab -- ...", text(hound("options")))

def alive(pid):
    try: os.kill(int(pid), 0)
    except ProcessLookupError: return False
    return True

def troubles():
    """What a review found. Each of these went wrong once."""
    with project(False) as (box, far, birds, hound):
        there, runs = far / f"hound-{box.name}/birds", box / "home/projects/birds/runs"
        begin = lambda command, on="lab": hound("run", "e1", "--bg", "--on", on, "--", "sh", "-c", command)
        def cut(): os.kill(int((far / "line").read_text()), signal.SIGKILL)
        def read(path): return path.read_text().strip() if path.exists() else ""
        def folder(run): return next(there.glob(f"{run}-*"), there / "none")

        # e23.19: the first script still logs in when the stop is through. It may not start the job afterwards.
        (far / "hold").touch()
        begin("echo ran >~/ran")
        pid = until("r1 logs in", lambda: read(far / "held/pid"))
        has("a stop before the start", "r1 is stopped", text(hound("stop", "r1")))
        (far / "hold").unlink()
        until("the first script ends", lambda: not alive(pid))
        has("nothing starts after a stop", "[]", str([p.name for p in far.glob("ran")]))

        # e23.21: a login that talks. Every run here has one.
        done = hound("run", "e1", "--on", "lab", "--", "sh", "-c", "echo fine; exit 4")
        has("a login that talks", "[4] fine\n.", f"[{done.returncode}] {done.stdout.decode()}." + text(done))

        # e23.22: the line breaks at the checkout, and the second checkout ends after the job.
        for n in "12": (far / f"hold{n}").touch()
        begin("echo x,y >late.csv")
        until("the first checkout", (far / "checkout1").exists)
        cut()
        until("the second checkout", (far / "checkout2").exists)
        (far / "hold1").unlink()
        if not until("the job ends", lambda: read(folder("r3") / "end")): # it happened once, and nobody knows why
            for f in folder("r3").glob("*"): print(f"  {f.name}: {f.read_bytes()[-400:]}" if f.is_file() else f"  {f.name}/")
        (far / "hold2").unlink()
        has("a file from before the second checkout", "r3/late.csv", text(hound("wait", "r3")) + text(hound("show", "r3")))

        # e23.23: a queue that fails after it took the job.
        (far / "busy").touch()
        has("a queue that fails", "Socket timed out on send/recv operation The job may be in the queue all the same. Look with: ssh lab squeue --name=hound-r4", text(hound("run", "e1", "--on", "queue", "--", "true")))

        # e23.24: a stop without a line, before the number of the job is known.
        shutil.rmtree(far / "held")
        (far / "hold").touch()
        begin("true")
        pid = until("r5 logs in", lambda: read(far / "held/pid"))
        (far / "off").touch()
        has("a job without a number", f"Its number is then here: ssh lab cat hound-{box.name}/birds/r5-", text(hound("stop", "r5")))
        for name in "hold", "off": (far / name).unlink()
        until("its script ends", lambda: not alive(pid))

        # e23.25: words of a shell are programs that don't exist, as here.
        for words in ("exit", "3"), ("exec", "echo", "x"):
            has(f"-- {words[0]}", "[127]", f"[{(done := hound('run', 'e1', '--on', 'lab', '--', *words)).returncode}] {text(done)}")

        # It ended while the line was away, and then somebody stops it.
        begin("echo begun; while [ ! -e ~/enough ]; do sleep 0.05; done; echo more; exit 3")
        until("r8 runs", lambda: "1  begun" in text(hound("show", "r8")))
        (far / "off").write_text("only a stop")
        cut()
        (far / "enough").touch()
        until("r8 ends there", lambda: read(folder("r8") / "end"))
        (folder("r8") / "out").write_text("begun\n") # as a network disk that shows the rest later
        has("a stop after the end", "r8 had ended with 3 already", text(hound("stop", "r8")))
        has("it isn't stopped", "failed with 3, ", text(hound("show", "r8")))
        (far / "off").unlink()

        # What stays here, and what is big.
        (birds / ".env").write_text(f"KEY={box.name}")
        (birds / "big.bin").write_bytes(bytes(50_000_001))
        subprocess.run("git add big.bin && git -c user.name=me -c user.email=me@here commit -qm big", shell=True, cwd=birds, check=True)
        said = text(hound("run", "e1", "--on", "lab", "--", "ls", "-A"))
        has("a key stays here", "1 file: .env, because the name looks like a key or a password", said)
        has("a big file is said", "1 file: big.bin, over 50 MB each, go to lab first", said)
        has("only the key is missing", "['.env']", str([p.name for p in birds.iterdir() if p.name != ".git" and not (folder("r9") / "work" / p.name).exists()]))
        key = subprocess.run(["git", "hash-object", birds / ".env"], capture_output=True, text=True).stdout.strip()
        has("the key isn't in the code there either", "1", str(subprocess.run(["git", f"--git-dir={there}/code.git", "cat-file", "-e", key], capture_output=True).returncode))
        has("a big file is said once", "nothing", "said" if "big.bin, over" in text(hound("run", "e1", "--on", "lab", "--", "true")) else "nothing")

        # Its holder is gone, and the job goes on.
        begin(f"echo begun; sleep {LONG}")
        until("r11 runs", lambda: "1  begun" in text(hound("show", "r11")))
        job = read(folder("r11") / "job")
        for pid in subprocess.run(["pgrep", "-f", f"hound hold {runs}/r11 "], capture_output=True, text=True).stdout.split(): os.kill(int(pid), signal.SIGKILL)
        until("r11 is lost", lambda: "lost, " in text(hound("show", "r11")))
        has("a job that nobody follows", f"its job may still run on lab. To look: ssh lab ps -p {job}", text(hound("show", "r11")))
        until("nothing of it stays here", lambda: subprocess.run(["pgrep", "-f", f"hound away {runs}/r11"], capture_output=True).returncode)
        os.killpg(int(job), signal.SIGKILL)

        # e23.50: the stop gets through, but the line breaks again and again while the rest is copied.
        lines = []
        for run, last in ("r12", "exit 3"), ("r13", f"touch ~/full; sleep {LONG}"):
            begin(f"echo begun; while [ ! -e ~/more ]; do sleep 0.05; done; head -c 5000000 /dev/zero | tr '\\0' x; {last}")
            until(f"{run} runs", lambda: "1  begun" in text(hound("show", run)))
            lines.append(int((far / "line").read_text()))
        (far / "off").write_text("only a stop")
        for pid in lines: os.kill(pid, signal.SIGKILL)
        (far / "more").touch()
        until("r12 ends and r13 has printed", lambda: read(folder("r12") / "end") and (far / "full").exists())
        (far / "breaks").write_text("100000")
        with concurrent.futures.ThreadPoolExecutor() as both:
            stops = both.map(lambda run: text(hound("stop", run)), ("r12", "r13"))
            # The rest comes only after the stop got through. From then on there is no line at all.
            until("both stops get through", lambda: all((runs / run / "out").stat().st_size > 100 for run in ("r12", "r13")))
            (far / "off").write_text("")
            ended, stopped = stops
        has("its own end", "r12 had ended with 3 already", ended)
        has("it is stopped there", "r13 is stopped", stopped)
        for run, end in ("r12", "failed with 3, "), ("r13", "stopped, "):
            has(f"the end of {run}", end, shown := text(hound("show", run)))
            has(f"{run} doesn't go on there", "nothing", "said" if "couldn't be reached" in shown else "nothing")
            has(f"{run} has only what it printed", "nothing", "more" if b"hound: " in (runs / run / "out").read_bytes() else "nothing")

if __name__ == "__main__":
    tries("--slurm" in sys.argv, 20)
    if "--slurm" not in sys.argv: troubles()
    sys.exit(failed)
