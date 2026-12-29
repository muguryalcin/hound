# Runs, checks and other machines

## A run

1. The server saves the code, checks limits and rules, gives out the name, and says in one line what is different from the
   last run in the same experiment that did the same: every setting, how many files, and three of them at most that nobody mentioned there.
2. The command starts the holder itself, so the program gets the caller's own variables, folder, input and
   permissions. The holder leaves the caller completely (new session, second fork), then starts the program.
   What is a terminal at the caller becomes a terminal, everything else becomes a pipe.
3. The holder writes every byte to `out`, and to `out.idx` when it came and from where. The command, the page
   and `hound attach` read these files at their own pace, so a slow reader never stops the program.
   Line 41, `r213:41`, is the 41st that a terminal would show, so a whole progress bar is one line.
4. The command passes the output through and ends with the program's exit code. Lines of hound itself go to
   the error output.
5. The holder writes `end.json` and rings the server's bell. If it is gone without one, the run is lost. `in`
   tells whether it lives: without a holder nobody can open it for writing.
6. The server writes down the end, also of runs that ended while there was no server, and what the run builds on:
   earlier runs that were going when a file changed that was read during this one.

**A word of the owner.** What they wrote and the agent hasn't seen stands above the output of its next `hound run`, before the program
starts. hound holds nothing back for it, only the owner's own rules do that. `hound wait r213` ends with exit code 1 when the owner writes, and says that
the run goes on. `hound wait e48` ends when it is the agent's turn there, when a result, a repair or a check is new, when a check broke off, or when it was checked and nothing is open. Its last lines say where e48 stands and what to give to a fresh agent.
`hound wait` alone ends as soon as the owner or a reader says something to any agent of the project.

When the caller is killed, the holder waits three seconds. If the agent is still there, it meant the program,
and the program is stopped. If the agent is gone too, the program goes on. Ctrl-C always goes to the program.

On a disk that is full at the start, the program runs without being recorded, and the command says so. Only where a fence, a
used-up limit or a rule with `--ask` or `--stop` of the owner holds, nothing starts, because hound can't keep it then. If the
disk fills up later, the program goes on, what can't be written is lost, and `end.json` counts it as `missing`.

Known limits:

- `hound run x &` and then `fg`: what is typed after that never reaches the program.
- `hound stop` doesn't reach a child that began a session of its own, and doesn't say so.

**The same again.** If an earlier run had the same command in the same folder, every file that it read or wrote is as it was, no
other file came or went since, none changed while it ran and its packages are the same, hound says just that and starts the run. If it
couldn't see all the files, it says nothing. If it can't know the packages, it says that.

**What it runs with.** At the start hound reads which Python the command starts, its version, and the names of the
`*.dist-info` and `*.egg-info` folders beside it, in PYTHONPATH and in the owner's own folder. Nothing is started for that. A
difference is one like that of a setting: in `diff`, "changed", rules and the check. hound knows them only if the command itself is a Python,
or for `uv run`, which takes the `.venv` of the project. If that is another one at the end of the run, hound can't know what it ran with. Whatever else starts one can choose any: `conda run`, `poetry run`, `env`, `make`, a script,
`pytest`, the `python` of pyenv, `uv run` with options. Then hound says nothing about packages. It doesn't see
what another machine has, a package without such a folder, one from conda that isn't for Python, and one that was changed by hand.

**Settings in files.** What stands in a config file is a setting like one of the command, with the name `optim.lr` or `layers.0.size`: in
"changed", `diff`, charts, tables, views and rules. A word of the command with that name wins, whether as `optim.lr` or `--optim.lr`, and where runs are compared all have the name as it was typed. `hound show r1` and its page name those that only came from files. hound takes the
files that the run read or its command names, if they end in `.yaml`, `.yml`, `.toml` or `.json`, have at most 64 KB and are in the saved code. A
`.json` counts if `config` or `settings` is in its name or the command names it, and never if a run wrote it. Manifests such as `pyproject.toml` don't.
At most 20 files and 200 settings for a run, a file that brings more is data. At the start hound goes by what the last run of the program
read, and the end corrects that. Left out are names with two values, aliases, texts over several lines, and names with a part that ends like a key or a password. `max_tokens: 5` and `attention.key.dim: 64` stay, because they are numbers, but no number in a list under such a name.
A setting in a file is compared only between runs that have it, and what is new in a file is told with its line.

**From inside a sandbox,** such as that of Codex, a command can't write into `~/.hound`, so `hound run` starts
nothing there and says why. The owner can switch it on for a project: `hound options --from-sandbox on`. It is not
tested against attacks: hound's own fence keeps a normal program where it belongs, and nobody has tried to get out of
it on purpose. With it on, the server starts the holder, outside. The command sends its folder and its variables
along and follows `out` and `end.json`, which it may read. What the caller types goes nowhere, and the program
never gets a terminal.
`CODEX_SANDBOX` is left out, because programs read it to know that there is no graphics chip. If the command is
killed, the server does what the holder does for others. After a restart of the server nobody does. If holder and
server both die, the command waits until somebody uses hound again.

**On another machine.** With `hound run e48 --on lab` the holder holds hound itself, in the role `hound away`. So what the
job prints there is what the run prints here, and the end code of the job is its own.

- It pushes the saved code of the run into `hound/PROJECT/code.git` on the machine. Only what is missing travels. It tries once,
  and if that fails nothing was started. Files that look like keys or passwords by their name (`.env`, `*.pem`, `id_rsa` and
  the like) stay here, also if git knows them. hound names them, and files over 50 MB that go for the first time. Each run has
  a folder of its own there, `r213-TIME`, with the code in `work` and links to the folders of data that lie there.
- Then it sends one script over ssh. That starts the job if nobody did, tells what the job printed from a byte on, its end, and
  its files. If the line breaks, the job goes on, and the same script is sent again with the next byte, after pauses that
  grow from a quarter of a second to a minute. The job writes its end code into a file itself.
- A job that is gone for a minute (4 seconds without a queue) and left no such file is "lost", with the last word of the queue.
- At the end, files that the job made or changed come into `.hound/files/e48/r213/`: 50 at most, each under 1 MB, tables first.
  Place and size of up to 1000 others stand in a note of the run.
- `hound stop` ends the job there too. If it can't reach the machine in ten seconds, it says how to end the job by hand.
  A job that had ended before the stop keeps its own end code.
- While it doesn't run, `hound` and the page say what it does instead, as "waits in the queue of lab, job 4711".
- hound can't see there which files were read. A thread with a fence runs nothing there, because the fence wouldn't hold.
- Error output and output come as one. The time of a run counts its wait in the queue. If the holder dies or this Mac restarts,
  the run is "lost" here and the job goes on there. A note of the run says so, with the command that looks for it. Nothing is ever deleted there, also not by `hound delete`.
- If no server of hound answers, such a run isn't started, unlike others.

**Fences.** `sandbox-exec` of macOS or `bwrap` (bubblewrap) on Linux starts the program with what stands in `fence`, and everything
that it starts is in it too. Without a fence there is no sandbox and no lost time.

- The owner's: `hound fence e48 network`, `writes` or a folder. The machine itself stays reachable without a network.
  `--open` lifts one for a thread.
- Every run from inside a sandbox has one, because hound must not be a way out. It writes only in the project
  and the temporary folders, not in `.git`, `.codex` and `.agents`, has no network, reads none of the usual places
  for keys and chats, and reaches no other program or service. It sees the graphics chip. The owner can open the
  network and folders for it, but not writing.

A closed folder can't be read, written or renamed, and neither can the folders around it be renamed. A fence is against
slips. A program can still copy a folder's files before the fence is there, or change what others run later. It doesn't limit memory or processor time. On Linux
hound tries the mounts of a run once before it starts. There a fence costs 14 ms (20 runs of `true` on GitHub's machine). If `bwrap` isn't there or the system forbids it, as Ubuntu
does from 24.04 on, nothing starts, and hound says what the administrator has to type.

When a run in a fence fails, hound looks for the usual words in the last 16 KB that it printed, and says in
one line that the fence may be the reason, and what to type. macOS keeps a list of what it blocked, but a search in it takes
over a second. A sandbox can't start inside another one, so a program that brings its own, as some browsers do,
fails in a fence, and hound says that too. If the server can't be reached, nobody knows of a fence: the
program runs without it, and the command says that nothing was recorded.

**Rules.** `hound rule e48 NAME --tell|--ask|--stop` compiles `.hound/rules/NAME.blood`, asks it about every run that is over,
and proposes it with the outcome. The entry names the content of the file, so a changed file changes nothing before a new yes.

- A rule gets one run as data, and says fine, broken or can't tell. What can be missing is an `Option`. One that holds runs
  back is compiled without the end, because nobody knows that before a start. "Can't tell" is said and holds nothing back.
- A rule that takes a `hound.Answer` instead is asked at `hound done`, before anything is written. It gets the text, also that of the file, the experiment and its runs (one
  that still goes has no exit code), also those of other experiments that the answer names, with settings, code and the first, last, lowest and highest value of each number. If the numbers of a run aren't read yet, `done` waits for them.
  With `--ask` the reason after `--because` becomes a decision. Such a rule is not asked at a start.
- `tags` are the owner's, `agent_tags` those of agents, so that no agent opens a rule by a tag.
- It is asked in the loop at a start and at a move, and beside the loop at the end. If the server ends in that second, the end isn't checked.
- It is compiled in a package without files, network and clock, and compiler and program sit in fences. A second or 100 million
  steps for a run end it. Until then its own process can take gigabytes. hound reads 4 KB for a run and keeps 200 bytes of a reason.
- Rules need a fence, so on Linux `bwrap`, and a Blood compiler, `~/.blood/bin/blood` or one in the PATH of the server.

**Files.** Before a run the server sets the access time of the project's files to before their last change.
After it, a newer access time means read, a changed file means written, until the end of the run. One that was put back as it was, moved
away and back, or given other rights counts as changed too, because the time of its entry is another. No program can set that one,
except on a disk that keeps none of its own, as in every copy that ovnfs makes. The real last
access is lost, so keep hound away from disks that are cleaned by access time. A file written through mapped memory
is only seen if the program flushes it. What hound reads itself leaves the access times alone on a Mac. On Linux
reads during a save count for nobody.

**Who used a file, nobody can see.** So hound never says it. It says "out/a.csv changed while r1 was going and was
read while r2 was", and links r2 to r1 if that first read came in the first minute of r2, when programs read their
files. If runs of several experiments were going when the file changed, the link goes to the one in the reader's own
line of work, else to all of them with a "perhaps", which carries no doubt. All the rest is told when it matters:
`hound wrong r1` lists every experiment that had a run going when such a file was read. Programs, settings and
notes are never taken for the output of a run, because people and agents write them all the time. A run that waits
for a file of another one isn't tied to it: `hound link` says it.

**Code.** `code.git` is a git repository of our own. The owner's index, branches and commits stay untouched.
What git ignores is left out, except files in `.hound/files` that the command of a run names, and the scripts next to them, up to 1 MB each.
What a merge from the main branch or a rebase on it brought is counted, but nobody is asked about it. An untracked file over 1 MB is named with its content but not kept.

**The end.** What `hound stop` or an agent that gave its command up ended is "stopped", whatever its exit code was.
The start of a run keeps the commit it stands on, and whether something wasn't committed. `hound show 3f2a9c1`
lists the runs of a commit.

**Numbers.** When a run is over, hound reads the .json, .jsonl, .csv and .tsv files that changed while it was
going, and the printed lines that are nothing but names and numbers. That happens beside the loop of the
server, line by line. `numbers.json` has a series for every column: count, first, last, lowest and highest
value. `points.json` is only for plots: at most 258 points of the 100 most telling columns, among them every
spike. A run that still goes is read again whenever somebody asks. If they can't be written down, a page that stays open tries it three times, then once a minute. What wasn't read is said: a file that
changed since, over 2 GB, with a line over 64 MB, broken, or with more than 200 columns.

**Whose number.** What a run printed is its own. A file that changed while several runs were going in its folder can be of any of them that
was going at its last change, and then "(r7 or r8)" stands at its numbers. It is said to be of one, "going by the name", if its path names a setting with
the value that just this run had: `seed-3`, `seed_3`, `seed=3`, `seed3` or `seed/3` for `--seed 3`. Any other number in a name can be a fold or a round.
A chart over a setting leaves out what can be of two. As long as a run goes, the files of others count for its limit of 100 files.
`core/owners_tests.blood` has the rules.

**Pictures.** When a run is over, hound keeps the newest six pictures that were made while it was going, together at most 10 MB, because
the next run writes over them. The page of the run shows three, links to the others and says how many there were. Runs from before hound did that have none.

**A result.** `hound done` looks for the numbers of the text that have a point, a percent sign or an
exponent, each with its own rounding: in the numbers of its runs, the results that the experiment builds on,
their commands, then in everything that the runs printed and the files that changed. Differences and factors
are left out: "by 0.15", "± 0.01", "2.3x". The mean of the last values of runs that differ in one setting
only, such as the seed, is fine too if the text has a word of their name. A number out of a file that can be of a run
which the result doesn't name isn't enough, and hound says whose it can be, also if the name of the file speaks for another run. If one is nowhere, a line says so,
with what the runs reached. Then it asks about runs that failed and experiments that the chat looked
at, if nobody mentioned them. That a number is the result of another experiment is only said if it has three digits or more. A short number can match by chance, so it is said to be nowhere in the runs. A number right behind a word such as
"chapter" or "version" on the same line, or "(4.7)" alone in brackets, isn't looked for. This check never refuses a result, and waits 20 seconds at most. A result that names no run, with none that ended well since the last one, stands on the same runs as that. The answer to a question never does.

**What looks better than it is.** Each is one line, stops nothing, and is only said if hound saw it. In doubt it says nothing.

- `same rows`: "64 of 200 rows of data/test.csv also stand in data/train.csv". A run read both files, and their names differ only in a word
  such as train and test, val or holdout. It counts in .csv, .tsv and .jsonl up to 64 MB beside the loop, for 20 pairs of a run at most. Files with a word
  such as class, label, user, item, vocab, log, metric or result in their path are lists and logs, so they are left out. A first line that both have is a head, and rows
  that the training file has several times can be labels, so neither counts. The first run that read a pair gets a post, `hound done` and `hound show` say it for every
  run, until somebody answers that post, or writes "the overlap is on purpose" in the run or its experiment.
  It misses compressed files, and rows that are quoted in one file only or have another index in front. Rows under 20 bytes don't count, because
  a few small numbers are often the same by chance.
- `seeds`: "r5 is the best of 5 seeds: acc 0.906 to 0.917, middle 0.911". The result gives a number of one run, and others of its
  experiment differ from it in nothing but a setting called seed or random_state. If the result stands on several of them, only the best gets the line, because
  the middle can be a mean and the worst makes nothing look better. Then it is also silent if the text gives a limit, such as "at most" or "never above". It is silent if the text speaks of seeds or of the best of several, if it gives the others too, if the code changed in between, or with
  more than 40 such runs. "Best" is only said of numbers where hound knows which way is good, else "highest" or "lowest". hound doesn't see it if data that git ignores changed between the seeds.

`hound new --under q5` shows the titles of what is in the question already, eight at most, the closest words first.

## A check

`hound options --check "./check"` writes into `project.json` which command checks the whole project. From then on `hound`,
`hound read e48`, `hound show e48`, `hound done e48` and `hound show COMMIT` have a line about it:

```
check   ./check passed on exactly this code, r31
check   ./check passed in r31, then 2 files changed: app/runs.blood, docs/blood.md
check   ./check failed on exactly this code, r33. It passed in r31, since then: app/runs.blood +3 -1
```

- Nobody writes this down, and no agent's word counts for it. It follows from the runs and the files when somebody asks.
- Compared is the content of all files that git would see, in the folder where the experiment ran last, or in its copy if that was the project's own. What somebody who didn't work on it ran after its result doesn't count there. A run on the same content counts wherever it was, so a squashed commit keeps its check.
- A file that git ignores or that lies in a data folder counts if the check read it and it has another size or time now. So
  does the folder of such a file if something came or went there. What the check wrote itself doesn't.
- An experiment has the line only if the check ran for it or it is worked on in a copy. Plain `hound` always has it. If the
  code lies in another folder than yours, the line names it.
- Only the exact command counts, started from the top. One that was stopped or lost says nothing.
- If one of the files that git would see changed while the check ran, the line says that instead, also if it is as before again.
- Where hound can't tell, it says "passed in r31, but hound didn't see all of it" and why: links that lead out of the project,
  a repository inside it, files that were used after the run before hound could look, a lost
  list of files, or a check that read an ignored file in another folder.
- If hound knows the packages of the check and one is another now, the line says which.
- If a test, the check itself or `project.json` is not as in the first good run of the experiment or the last good one with other
  code, the line names them, but not if a merge from the main branch brought them. A test is a file with "test" or "spec" as a word in its path.
- If the check read files that git ignores, or hound couldn't see that, the line ends with "(files that git ignores aside)".
- Beside the loop hound notes the size, the number on the disk and the time of the last change of the files that git doesn't
  ignore, and of their folders. Nobody can set that time back. As long as all are the same it doesn't ask git for the code.
- It doesn't see: a change in the ignore file of your home folder, a new ignored file at the top of the project, a file that
  came with the check and went before hound looked, a moment after its end, one that git ignores and that changed while the check ran, a whole folder that somebody moved away and back while the check ran, and what is in `.venv`,
  `node_modules` and the like, or outside of the project and its data folders.
- "Saw no run" doesn't mean that nobody tested it, for example in a sandbox.

`hound show e48 --pr` prints Decisions and Verification for a pull request: what was decided and by whom, this line, the runs
behind the result, and the result as it is.

A run without a name in the copy of e48 belongs to e48. In another checkout it belongs to the experiment of the last run, result or
decision (`-u`, `-d`) that was typed there. A plain note doesn't count, because reviewers write them too. Every program that hound starts has its
run and the first word of its command in `HOUND_RUN`, as in "r31 ./check".
All of this works the same on Linux.

## A copy

`hound copy e48` prints the folder of a copy for an agent that changes code. `ovnfs` makes it if it is there, with
everything that lies in the project. Else it is a git worktree, with only what is committed. `--remove` refuses as long as
a file in it is neither committed nor the same in the project, also one that git ignores or one of a repository inside. It
refuses if a run is going there or no branch holds the last commit. Commits stay: git keeps them on the branch
`hound-e48`, and `ovnfs` refuses. If the project is a folder of its repository, the copy has all of the repository.

## Mac and Linux

hound does the same on both. The check of every pull request runs on Ubuntu 24.04. What is different:

| What | Mac | Linux |
|---|---|---|
| What a fence needs | nothing | `bwrap` 0.5, coreutils 8.31 and leave to make user namespaces |
| No network | the machine's own servers can be reached | the run has a `localhost` of its own: its programs reach each other, but no server that runs outside |
| A closed folder | also if it comes later, and nobody renames a folder around it | has to be there at the start, else nothing starts and hound names it. A folder around it can be renamed, and then the next run doesn't start. If a program outside of the fence puts another file or folder in its place, that one is open |
| A run that would begin in a closed folder | begins there and can't read it | doesn't start |
| Moving files | as always | from the project into the temporary folder is a copy, `rename` alone says "cross-device" |
| Reads in data folders | seen | not seen if writing is closed, and `show` says so |
| A program that a signal ends in a fence | the signal | its number and 128 as the code |
| A run from inside a sandbox | reaches no service | reaches sockets in the temporary folders. It could make a missing `.git`, `.codex` or `.agents` |
| A sandbox inside a fence | fails | the system decides. Ubuntu with the profile that hound names says no |
| Access times | what hound reads leaves no trace | reads while the code is saved count for nobody |
| `./slot` | four heavy commands at once | no limit, because there is no `lockf` |

Not tried on Linux: a graphics chip in a fence, other systems than Ubuntu, a container, and `ovnfs`.
