"""The holder and everybody who follows a run, without a server. tests/run goes the whole way."""
import fcntl, json, os, pty, resource, select, shutil, signal, struct, subprocess, sys, tempfile, termios, time, unittest
from concurrent.futures import ThreadPoolExecutor

HOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "hold_try")
SWEEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep")
PIPE = subprocess.PIPE


def until(what, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if found := what():
            return found
        time.sleep(0.01)
    raise AssertionError("waited too long")


def read(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return b""


def ended(folder):
    return until(lambda: json.loads(read(folder + "/end.json") or "null"))


class Screen:
    """A program in a terminal of its own."""

    def __init__(self, command, size=(33, 101), **more):
        self.fd, theirs = pty.openpty()
        fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("HHHH", *size, 0, 0))
        take = lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0)
        self.p = subprocess.Popen(command, stdin=theirs, stdout=theirs, stderr=theirs, start_new_session=True, preexec_fn=take, **more)
        self.theirs, self.seen = theirs, b""

    def more(self):
        new = b""
        if select.select([self.fd], [], [], 0.05)[0]:
            try:
                new = os.read(self.fd, 65536)
            except OSError:  # how Linux says that the terminal is over
                pass
        self.seen += new
        return new

    def see(self, text):
        until(lambda: (self.more(), text in self.seen)[1])

    def type(self, text):
        os.write(self.fd, text)

    def end(self):
        until(lambda: (self.more(), self.p.poll() is not None)[1])
        while self.more():
            pass
        os.close(self.theirs)
        os.close(self.fd)
        return self.p.returncode, self.seen


class Hold(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="hound-hold-")
        self.addCleanup(subprocess.run, [SWEEP, self.home])
        # A holder that stays after its program is a bug of its own.
        self.addCleanup(until, lambda: not subprocess.run(["pgrep", "-f", f"hold {self.home}"], stdout=PIPE).stdout)
        self.count = 0

    def held(self, *command, agent="--"):
        self.count += 1
        self.dir = f"{self.home}/r{self.count}"
        os.mkdir(self.dir)
        return [HOLD, "run", self.dir, str(agent), *command]

    def holder(self):
        return int(until(lambda: subprocess.run(["pgrep", "-f", f"hold {self.dir} "], stdout=PIPE).stdout))

    def same(self, *command, **more):
        def run(c):
            r = subprocess.run(c, stdout=PIPE, stderr=PIPE, timeout=60, **more)
            return r.returncode, r.stdout, r.stderr
        direct = run(command)
        self.assertEqual(run(self.held(*command)), direct)
        return direct

    def test_pipes_are_as_if_run_directly(self):
        self.same("sh", "-c", "echo out; echo err >&2; exit 3")
        self.same("sh", "-c", 'cat; echo "$A"; pwd', input=b"typed \x00\xff", env={**os.environ, "A": "çığ"}, cwd=self.home)
        # Each half of the letter arrives in a read of its own.
        _, out, _ = self.same(sys.executable, "-c", "import os,time\nfor b in 'şğıİ'.encode(): os.write(1, bytes([b])); time.sleep(.005)")
        self.assertEqual(out.decode(), "şğıİ")
        self.same(sys.executable, "-c", "import os\nfor i in range(3000): os.write(1 + i % 2, os.urandom(1) * 0 + bytes([i % 256]) * i)")

    def test_order_stays_when_both_channels_are_one(self):
        r = subprocess.run(self.held("sh", "-c", "for i in 1 2 3 4 5 6 7 8 9; do echo $i; echo e$i >&2; done"), stdout=PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.stdout.decode().split(), [x for i in range(1, 10) for x in (f"{i}", f"e{i}")])

    def test_ends(self):
        self.assertEqual(subprocess.run(self.held("sh", "-c", "kill -9 $$")).returncode, 137)
        self.assertEqual(ended(self.dir)["how"]["signal"]["0"], 9)
        self.assertEqual(subprocess.run(self.held("sh", "-c", "exit 7")).returncode, 7)
        self.assertEqual(ended(self.dir)["how"]["code"]["0"], 7)
        r = subprocess.run(self.held("no-such-program"), stderr=PIPE)
        self.assertEqual((r.returncode, r.stderr), (127, b"hound: no-such-program: No such file or directory\n"))

    def test_300_short_programs(self):
        for i in range(300):
            r = subprocess.run(self.held("printf", f"{i} done"), stdout=PIPE)
            self.assertEqual((r.returncode, r.stdout), (0, f"{i} done".encode()))

    def test_reader_that_leaves_ends_the_program(self):
        r = subprocess.run(f"{' '.join(self.held('yes'))} | head -2", shell=True, stdout=PIPE)
        self.assertEqual(r.stdout, b"y\ny\n")
        self.assertEqual(ended(self.dir)["how"]["signal"]["0"], signal.SIGPIPE)

    def test_terminal_is_as_if_run_directly(self):
        program = "stty size; tty >/dev/null && echo yes; read a; echo got $a; printf 'last \\033[1mbold'; exit 4"
        def run(command):
            s = Screen(command)
            s.see(b"yes")
            s.type("çay\r".encode())
            return s.end()
        direct = run(["sh", "-c", program])
        self.assertIn(b"33 101", direct[1])
        self.assertEqual(run(self.held("sh", "-c", program)), direct)

    def test_ctrl_c_reaches_the_program(self):
        s = Screen(self.held("sh", "-c", "trap 'echo caught; exit 5' INT; echo ready; while :; do sleep 0.05; done"))
        s.see(b"ready")
        s.type(b"\x03")
        self.assertEqual(s.end()[0], 5)
        p = subprocess.Popen(self.held("sh", "-c", "trap 'exit 6' INT; echo ready; while :; do sleep 0.05; done"), stdout=PIPE)
        p.stdout.readline()
        p.send_signal(signal.SIGINT)
        self.assertEqual(p.wait(20), 6)
        p.stdout.close()

    def test_child_that_prints_after_its_parent(self):
        for run in (lambda c: subprocess.run(c, stdout=PIPE).stdout, lambda c: Screen(c).end()[1]):
            go = f"{self.home}/go{self.count}"
            out = run(self.held("sh", "-c", f"(while [ -e {self.home} ] && [ ! -e {go} ]; do sleep 0.02; done; echo late) & echo now"))
            self.assertEqual(out.strip(), b"now")
            open(go, "w").close()
            until(lambda: b"late" in read(self.dir + "/out"))

    def test_holder_that_wakes_late_loses_nothing(self):
        go = self.home + "/go"
        s = Screen(self.held(sys.executable, "-c", f"import os,time\nprint('up',flush=True)\nwhile not os.path.exists('{go}'): time.sleep(.01)\nprint('x'*900+'end',flush=True)\nopen('{go}2','w')"))
        s.see(b"up")
        holder = self.holder()
        os.kill(holder, signal.SIGSTOP)
        open(go, "w").close()
        until(lambda: os.path.exists(go + "2"))
        time.sleep(1.5)  # longer than macOS waits before it drops the output of a closed terminal
        os.kill(holder, signal.SIGCONT)
        self.assertIn(b"x" * 900 + b"end", s.end()[1])

    def left_alone(self, agent):
        p = subprocess.Popen(self.held("sh", "-c", "echo up; sleep 5; echo over", agent=agent), stdout=PIPE)
        p.stdout.readline()
        p.kill()
        p.wait()
        p.stdout.close()
        return ended(self.dir)

    def test_killed_caller(self):
        dead = subprocess.Popen(["true"])
        dead.wait()
        with ThreadPoolExecutor() as pool:
            # held() counts, so the folders must be made one after the other.
            tests = []
            for agent in (os.getpid(), dead.pid, "--"):
                copy = Hold()
                copy.home, copy.count = tempfile.mkdtemp(dir=self.home), 0
                tests.append(pool.submit(copy.left_alone, agent))
            living, gone, owner = (t.result() for t in tests)
        self.assertEqual(living["how"]["stopped"]["0"], 128 + signal.SIGINT)
        self.assertLess(living["ms"], 4900)
        self.assertEqual((gone["how"]["code"]["0"], owner["how"]["code"]["0"]), (0, 0))

    def test_stop_goes_on_to_kill(self):
        p = subprocess.Popen(self.held("sh", "-c", "trap '' INT TERM; echo up; while :; do sleep 0.1; done"), stdout=PIPE)
        p.stdout.readline()
        self.assertEqual(subprocess.run([HOLD, "stop", self.dir]).returncode, 0)
        self.assertEqual(p.wait(20), 137)
        p.stdout.close()
        self.assertGreater(ended(self.dir)["ms"], 9900)
        until(lambda: subprocess.run([HOLD, "stop", self.dir]).returncode == 1)

    def test_attach_types_and_leaves(self):
        ask = "import os,time,tty\ntty.setraw(0)\nos.write(1,b'old\\x1b[c ')\nprint(repr(os.read(0,99)),end=' ',flush=True)\nwhile (k:=os.read(0,99))!=b'q': print('key',repr(k),end=' ',flush=True)"
        first = Screen(self.held(sys.executable, "-c", ask))
        first.see(b"\x1b[c")  # the terminal of the caller is asked, not the holder
        first.type(b"\x1b[?1;2c")
        first.see(b"1;2c")
        for key in (b"a", b"b"):
            s = Screen([HOLD, "attach", self.dir])
            s.see(b"1;2c")
            s.type(key)
            s.see(b"key b'" + key)
            s.type(b"\x1c")
            code, seen = s.end()
            self.assertEqual(code, 0)
            self.assertNotIn(b"\x1b[c", seen)
        first.type(b"q")
        self.assertEqual(first.end()[0], 0)

    def test_holder_answers_when_nobody_is_there(self):
        go = self.home + "/go"
        s = Screen(self.held(sys.executable, "-c", f"import os,time,tty\ntty.setraw(0)\nprint('up',flush=True)\nwhile not os.path.exists('{go}'): time.sleep(.01)\nos.write(1,b'\\x1b[6n\\x1b');time.sleep(.05);os.write(1,b'[c')\ngot=b''\nwhile not got.endswith(b'c'): got+=os.read(0,99)\nopen('{go}2','wb').write(got)"))
        s.see(b"up")
        s.p.kill()
        s.end()
        open(go, "w").close()
        ended(self.dir)
        self.assertEqual(read(go + "2"), b"\x1b[1;1R\x1b[?62;22c")

    def test_lost(self):
        p = subprocess.Popen(self.held("sh", "-c", "echo up; exec sleep 1"), stdout=PIPE, stderr=PIPE)
        p.stdout.readline()
        os.kill(self.holder(), signal.SIGKILL)
        _, err = p.communicate(timeout=20)
        self.assertEqual((p.returncode, b"is gone" in err), (125, True))
        self.assertEqual(subprocess.run([HOLD, "attach", self.dir], stdin=subprocess.DEVNULL, capture_output=True).returncode, 125)

    def full(self, size, *command):
        """Files can't grow beyond this size, which is what a full disk looks like to the holder."""
        def limit():
            signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
            resource.setrlimit(resource.RLIMIT_FSIZE, (size, size))
        return subprocess.run(self.held(*command), stdout=PIPE, stderr=PIPE, preexec_fn=limit, timeout=20)

    def test_disk_that_is_full_for_a_moment(self):
        # What is too much for the file fails, and the few bytes after it fit again.
        program = "import os,time\nfor n in (1<<20)-1000, 5000: os.write(1,b'x'*n) if n==5000 else [os.write(1,b'x'*4096) for _ in range(n//4096)]; time.sleep(.3)\nos.write(1,b'later'); os._exit(3)"
        r = self.full(1 << 20, sys.executable, "-c", program)
        out, idx = read(self.dir + "/out"), read(self.dir + "/out.idx")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(r.stdout, out)
        self.assertTrue(out.endswith(b"xlater"))
        self.assertEqual(sum(n for _, n, kind in struct.iter_unpack("<QII", idx) if kind < 3), len(out))
        printed = ((1 << 20) - 1000) // 4096 * 4096 + 5005
        self.assertEqual(len(out) + ended(self.dir)["missing"], printed)
        self.assertIn(b"are lost", r.stderr)

    def test_disk_that_is_full_at_the_start(self):
        r = self.full(0, "sh", "-c", "echo out; echo err >&2; exit 3")
        self.assertEqual((r.returncode, r.stdout), (3, b"out\n"))
        self.assertIn(b"err\n", r.stderr)
        self.assertIn(b"without being recorded", r.stderr)
        # Nobody may take the program for held: some disks keep a pipe that nobody can open.
        self.assertFalse(os.path.exists(self.dir + "/in"))
        r = subprocess.run([HOLD, "run", self.home + "/no-folder", "--", "echo", "hi"], stdout=PIPE, stderr=PIPE)
        self.assertEqual((r.returncode, r.stdout), (0, b"hi\n"))

    def test_slow_reader(self):
        # The holder is long done when the last bytes are read.
        p = subprocess.Popen(self.held("head", "-c", "30000000", "/dev/zero"), stdout=PIPE)
        ended(self.dir)
        out, _ = p.communicate(timeout=20)
        self.assertEqual((len(out), p.returncode), (30000000, 0))

    def test_who_only_looks_can_not_end_the_program(self):
        go = self.home + "/go"
        p = subprocess.Popen(self.held("sh", "-c", f"while [ ! -e {go} ]; do echo line; sleep 0.02; done; exit 4"), stdout=PIPE)
        p.stdout.readline()
        look = [HOLD, "attach", self.dir]
        r = subprocess.run(f"{' '.join(look)} | head -1", shell=True, stdin=subprocess.DEVNULL, stdout=PIPE, timeout=20)
        self.assertEqual(r.stdout, b"line\n")
        with subprocess.Popen(look, stdin=subprocess.DEVNULL, stdout=PIPE) as looks:
            looks.stdout.readline()
            looks.send_signal(signal.SIGINT)
            looks.stdout.read()
        open(go, "w").close()
        p.communicate(timeout=20)
        self.assertEqual(p.returncode, 4)

    def test_size_comes_back_after_an_attach(self):
        first = Screen(self.held("sh", "-c", "trap 'stty size' WINCH; echo up; while :; do sleep 0.05; done"))
        first.see(b"up")
        s = Screen([HOLD, "attach", self.dir], size=(20, 50))
        s.see(b"20 50")
        s.type(b"\x1c")
        s.end()
        first.see(b"33 101")
        first.type(b"\x1c")  # ends the program, it is not attached
        first.end()

    def test_no_command(self):
        self.assertEqual(subprocess.run(self.held(), stderr=PIPE).returncode, 127)

    def test_removed_folder(self):
        go = self.home + "/go"
        p = subprocess.Popen(self.held("sh", "-c", f"echo up; while [ ! -e {go} ]; do sleep 0.02; done; echo down; exit 3"), stdout=PIPE)
        p.stdout.readline()
        shutil.rmtree(self.dir)
        open(go, "w").close()
        self.assertEqual((p.stdout.read(), p.wait(20)), (b"down\n", 3))
        p.stdout.close()


def alone(name):
    r = subprocess.run([sys.executable, "-I", __file__, "Hold." + name], stderr=PIPE, text=True)
    return r.returncode and print(r.stderr) is None


if __name__ == "__main__":
    # An exit in a test still cleans up after it, a KeyboardInterrupt doesn't.
    signal.signal(signal.SIGINT, lambda *_: sys.exit(1))
    if len(sys.argv) > 1: unittest.main()
    # Most of the time they wait, so each goes in a process of its own beside the others.
    with ThreadPoolExecutor(8) as pool: sys.exit(any(list(pool.map(alone, unittest.defaultTestLoader.getTestCaseNames(Hold)))))
