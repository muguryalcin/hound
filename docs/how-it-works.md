# How hound works

The contract between the parts of hound. If the code and this page disagree, one of them has a bug.

## The idea

Everything that happens in a project is written down as a list of entries. Entries belong to threads, and
threads sit inside threads: the project holds questions, a question holds experiments, an experiment holds
runs. Whatever hound tells anybody is worked out from that list at the moment they ask. So there is one
thing to store, nothing to keep in step, and no summary that can grow old.

## Words

Use these words in code, commands and texts, and no others for the same things.

| Word | Meaning |
|---|---|
| project | a folder with `.hound/project.json`. Its copies and git worktrees are the same project |
| thread | the project, a question `q9`, an experiment `e48` or a run `r213`. Any thread can hold others |
| entry | one line of the record. In its thread it is a post: `e48.7` |
| step | one thing in a chat, numbered: `c5:120`. An entry of an agent names the step whose command wrote it |
| owner | the one person whose words count. Only what they typed or clicked is theirs |
| agent | a program such as Claude Code that works for the owner. A chat, `c5`, is one session of it, the fifth that hound met in this project |
| mark | an entry that points at a place: mistake, decision, request, look, checked, wrong |
| turn | who has to say the next word in a conversation: the owner, an agent or nobody |
| check | somebody asked for a reader. It is over when one has ended a reading that began after that |
| result | what somebody says came out, with the runs it stands on: those that its text or `--runs` names, else all that ended well since the last result. An experiment can have several, the last one counts |
| doubt | "check again": a result stands on a run, a file or a result that was marked wrong or deleted. It ends when the owner or a known chat that did no work there says that it holds |
| rule | one sentence of the owner about runs or answers, as a small Blood program in `.hound/rules` |
| fence | keeps the runs of a thread away from the network, from writing outside the project, or from a folder |
| machine | another computer that ssh reaches, `~/.hound/machines/lab.json`. Its job is what runs there |
| reader | a fresh agent that reads one experiment and leaves marks |

## One program, three roles

| Role | Started by | Does |
|---|---|---|
| command, `hound new ...` | an agent or the owner | sends its words, its folder and who called to the server, prints the answer. Starts a server if there is none |
| server, `hound serve` | the first command | the only one that writes the record. Keeps all projects in memory, answers commands and the page, reads chats |
| holder, `hound hold` | `hound run` | one per run. Holds the program and writes what it prints. Outlives everything else |

A crash of one role never takes another one with it. After an update the server ends as soon as no command waits,
and the next command starts the new one. If the server can't be reached, `hound run` still runs
the program and says that nothing was recorded.

## On disk

```
~/.hound/                      or $HOUND_HOME
  server.lock                  held as long as a server lives
  server.json                  port and key of the page. They stay the same
  mail/                        commands on their way to the server
  rules/                       every rule that was tried, by its content, and its program
  machines/lab.json            how to get to another machine. An agent writes it once, `hound help run` says what stands in it
  closed                       an empty file that nobody may read. On Linux a fence puts it over a closed file
  projects/concepts/
    options.json               its folder, what is switched on, since when and by whom
    record.jsonl               the record, one entry per line
    seen.json                  what the owner and each chat have heard of, what the owner saw of each thread,
                               and when they last looked at the page
    same.json                  how many rows two files have in common, each pair once
    code.git                   the exact code of every run and every kept file, stored once each. Beside it, in index-*, how the
                               files of a folder looked last. These may be lost
    runs/r213/                 out (packed: out.zst, out.json), out.idx, end.json, files.json, around.json, numbers.json, points.json, fence,
                               and in, a pipe for messages to the holder. On another machine also away.json, what to do there,
                               and job.json, what the job does
    packages/                  lists of installed packages, each content once
    reads/c7-e48.json          the parts that a reader is reading, until the end of the reading
    chats/c5.*                 the steps of a chat in .jsonl, what its tools printed in .out, the packed part of both in .zst.
                               c5.json says how much of each counts, and how far the log is read
    copies/hound-e48           a copy of the project for an agent, or a link to the one that ovnfs made
concepts/.hound/               in the project
  project.json                 the name, and the commands that check the project. In git, so that copies know where they belong
  rules/  views/               the owner's own. In git
  files/e48/                   files of a thread. Ignored by git
  mail/                        commands from inside a sandbox. Ignored by git
```

The record is written by one process, one line at a time, and flushed before the answer goes out.
A torn last line is cut off at the start and reported. Nothing in it changes later, except that the owner
can delete: the entries keep their places, names and links, and lose their texts. The first line is
`{"format":2}`, since chats and outputs are packed. The server turns a 1 into a 2 when it loads a record, before it writes
anything else. A hound that is older than a record leaves it alone and asks for an update.

`seen.json` and `reads/` are not part of the record and may be lost. Then nobody hears again what they missed,
and a reader begins again. `seen.json` also has what each chat asked about, as `c5 e12`, and
which experiment was last worked on in each copy.

## What follows from the record

`core` works these out when somebody asks. The tests in `core/project_tests.blood` are the exact rules.

- **State.** An experiment is an idea until somebody writes what they understood or runs something. A
  thread is done when its last result came after the last thing that began in it. The owner's yes or no to an idea is news for the chat
  that had it, with the command that begins it. Until somebody does, `hound` names three of those with a yes or from the owner.
- **What it is about.** The first understood text tells somebody who comes in cold what we want to find out,
  why, and how. An agent can't open a question or an experiment without it. After a new title the next one
  counts. The last result of a question is its answer so far. It stands on the experiments that it names, so
  doubt reaches it too.
- **What holds.** Notes, limits, rules, fences and views of the owner hold for everything inside a thread.
  Every limit on the way out counts. Of rules, fences and views with one name the closest counts. An agent can propose
  a limit, rule, fence or a note to the whole project, and it holds once the owner says yes. A note there that calls a chat proposes nothing. A comment there on a line of a file is no such note.
  A note of the owner to the whole project is news for every agent, and nobody has to answer it. Its view holds at once. A rule that an agent wrote needs that yes also when it came with the owner's words.
- **What it builds on.** `--from`, `hound link`, and names in what somebody understood, decided or found out make a link. A comment,
  a mark or an answer never does.
- **Who disagrees.** `hound link e2 e1 --as disagrees` stands at both and at the questions above them, until it is taken back or one is deleted.
- **Who works on it.** Whoever has a run going there or did something in the last hour, since the last pause of an hour. Nobody, once it is done.
- **Whose words.** The owner's own, or passed on by an agent from a message that hound found. Where hound
  can't look, it is a quote, and a quote is only a proposal. What the owner pasted is a quote too, with its message: "pasted by the owner in c1:3".
- **Doubt.** It starts at a wrong run, result or content of a file, goes to every result that stands on it,
  and stops where the owner or another chat than its author checked since. An author's own check is only told. Links go to a result, not to an experiment, so an old result can
  be wrong while the new one is fine.
- **Whose turn.** A comment and what answers it are one conversation. A mistake or a request of a reader, and what the
  owner writes at a post, a run or a line, is for the agent that last worked there. A question and a decision are for the
  owner. A note to a thread itself asks for nothing. `core/talk_tests.blood` has the exact rules.
  - `@c7` in a note, a mark or an answer calls that chat, and nothing else does. It reaches only a chat that wrote an entry here before, by typing a command or starting a run. For any other name hound says so. In backticks it is an example. What somebody understood,
    decided or found out calls nobody. A call stays open until c7 answers there, or does anything in that experiment or its runs after it
    was shown the call, whatever others write meanwhile. Of two chats each has its own. A call by the owner takes the turn from the
    others. One by an agent takes it from nobody, is news and holds nobody up. An owner's yes or no ends the calls before it.
  - A question can have two to four choices, none of them only a number. The answer is the text of the choice, however the owner chose it.
  - An agent settles a comment of another agent with `--fixed` or `--no` and a sentence. With `--fixed` hound says what it
    saw: whether the run ended well and what changed since the run before. It never says that something is repaired.
  - Nothing that an agent answers counts as the owner's yes or no, also not a quote that hound can't find. After an agent's no, a comment
    of the owner is theirs again.
  - After two answers from each side it is the owner's turn, whatever was said last. `--fixed` is always possible.
  - A note of the owner stays until they take it back. What an agent answered with `--fixed` is only shown short, with `(done: q1.19)`.
  - What is older than the first command of this hound has nothing that says who saw it. It counts as answered if another agent wrote
    anything into that thread later. Questions and decisions still wait.
- **What somebody saw.** When an answer shows an agent the owner's words for the first time, hound writes that down as an
  entry. It means shown, not understood. The words are shown whole up to 1,000 characters. Longer ones are cut, with the command that
  shows the rest, and count as shown only after that. Words that no agent was shown yet are the turn of the next one that works there.
  A post that calls a chat reaches it wherever it works, and counts as seen once that chat was shown it. While hound isn't sure whether a helper typed, it stays unseen and is shown again. After that hound names the first run or
  experiment that the chat began in the thread. That says what came next, not why.

## A command

Commands travel as files, because files also work from inside a sandbox, where sockets don't.

1. The command writes `mail/ID.json` with `{args, dir, caller, ...}` and waits for `mail/ID.reply`. The server
   renames it to `mail/ID.taken` until it has answered, so the next server can tell whoever still waits. It tries
   `~/.hound/mail/` first. If it may not write there, it sits in a sandbox and uses `.hound/mail/` of the
   project. So the folder tells the server whether a caller was fenced in, and nobody can lie about it.
2. The server takes one command after the other. A command waits a minute for its turn, or `HOUND_PATIENCE` seconds. It first writes down which runs have ended, so that a
   `done` right after a `run` knows how it went. The page puts its clicks into the same line, as the owner.
3. `app` gathers what the command needs from outside: the changed code, a chat message, a file.
4. `core` decides. It gets the project and plain data, and returns the entries to write and the answer,
   or a refusal that says what to type instead.
5. `app` writes the entries and sends the answer. What a run printed can have gigabytes, so for
   `hound show r213 --full` the answer only names the file, and the command reads it itself.

Under an answer an agent finds `YOUR TURN`, two comments at most with the command that answers each, and then `NEWS`, first the calls by other agents.
News are calls, answers to the chat, words of the owner, a question or an idea that they open (for every main chat, no helper), a doubt about its results, and what others wrote in the experiment it works on.
That is the last one where it did more than comment. All else is one line with a count and a command. A chat's own words are no news to it. If hound
wasn't sure who wrote an entry in a copy, it is no news to that chat's helpers in that copy, unless it calls them.
`hound done` lists what is open in its experiment. Only a rule of the owner can refuse an answer.

The most important line of an answer comes first. What is left out is counted. `--json` gives the same as data for `show` and `find`,
with text only for lines and files. It tells no news, the next command does.

**Who called.** The agent programs set variables with the id of their chat. If two are set, the closest agent
among the parent processes counts. No agent anywhere means the owner. Claude Code gives its helpers the id of
the main chat, and nothing else in their variables tells them apart. If hound reads the chats, the one whose last calls
hold the command typed it. If no call holds it, or only one that is over while another chat runs something, hound says "claude c1 or a helper".
Such a reading or mark counts for nothing until a log says who it was, and no helper of c1 can check what that command wrote.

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
the run goes on. `hound wait e48` ends when it is the agent's turn there, when a check is over, or when nothing is open.
`hound wait` alone ends as soon as the owner or a reader says something to any agent of the project.

When the caller is killed, the holder waits three seconds. If the agent is still there, it meant the program,
and the program is stopped. If the agent is gone too, the program goes on. Ctrl-C always goes to the program.

On a disk that is full at the start, the program runs without being recorded, and the command says so. If the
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
or for `uv run`, which takes the `.venv` of the project. Whatever else starts one can choose any: `conda run`, `poetry run`, `env`, `make`, a script,
`pytest`, the `python` of pyenv, `uv run` with options. Then hound says nothing about packages. It doesn't see
what another machine has, a package without such a folder, one from conda that isn't for Python, and one that was changed by hand.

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
After it, a newer access time means read, a changed file means written, until the end of the run. The real last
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
What a merge from the main branch brought is counted, but nobody is asked about it. An untracked file over 1 MB is named with its content but not kept.

**The end.** What `hound stop` or an agent that gave its command up ended is "stopped", whatever its exit code was.
The start of a run keeps the commit it stands on, and whether something wasn't committed. `hound show 3f2a9c1`
lists the runs of a commit.

**Numbers.** When a run is over, hound reads the .json, .jsonl, .csv and .tsv files that changed while it was
going, and the printed lines that are nothing but names and numbers. That happens beside the loop of the
server, line by line. `numbers.json` has a series for every column: count, first, last, lowest and highest
value. `points.json` is only for plots: at most 258 points of the 100 most telling columns, among them every
spike. A run that still goes is read again whenever somebody asks. What wasn't read is said: a file that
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
which the result doesn't name isn't enough, and hound says whose it can be. If one is nowhere, a line says so,
with what the runs reached. Then it asks about runs that failed and experiments that the chat looked
at, if nobody mentioned them. That a number is the result of another experiment is only said if it has three digits or more. A short number can match by chance, so this proves nothing. A number right behind a word such as
"chapter" or "version", or "(4.7)" alone in brackets, isn't looked for. This check never refuses a result, and waits 20 seconds at most. A result that comes right after another one, with no new run, stands on the same runs.

**What looks better than it is.** Each is one line, stops nothing, and is only said if hound saw it. In doubt it says nothing.

- `same rows`: "64 of 200 rows of data/test.csv also stand in data/train.csv". A run read both files, and their names differ only in a word
  such as train and test, val or holdout. It counts in .csv, .tsv and .jsonl up to 64 MB beside the loop, for 20 pairs of a run at most. Files with a word
  such as class, label, user, item, vocab, log, metric or result in their path are lists and logs, so they are left out. A first line that both have is a head, and rows
  that the training file has several times can be labels, so neither counts. The first run that read a pair gets a post, `hound done` and `hound show` say it for every
  run, until somebody answers that post, or writes in the run or its experiment that the overlap is meant ("overlap", "on purpose", "same rows").
  It misses compressed files, and rows that are quoted in one file only or have another index in front. Rows under 20 bytes don't count, because
  a few small numbers are often the same by chance.
- `seeds`: "r5 is the best of 5 seeds: acc 0.906 to 0.917, middle 0.911". The result gives a number of one run, and others of its
  experiment differ from it in nothing but a setting called seed or random_state. If the result stands on all of them, only the highest or lowest gets the line, because
  the middle can be a mean. It is silent if the text speaks of seeds or of the best of several, if it gives the others too, if the code changed in between, or with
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
- Compared is the content of all files that git would see, in the folder where the experiment ran last, or in its copy if that was the project's own. A run on the same content counts wherever it was, so a squashed commit keeps its check.
- A file that git ignores or that lies in a data folder counts if the check read it and it has another size or time now. So
  does the folder of such a file if something came or went there. What the check wrote itself doesn't.
- An experiment has the line only if the check ran for it or it is worked on in a copy. Plain `hound` always has it. If the
  code lies in another folder than yours, the line names it.
- Only the exact command counts, started from the top. One that was stopped or lost says nothing.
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
  came with the check and went before hound looked, a moment after its end, one that git ignores and that changed while the check ran, and what is in `.venv`,
  `node_modules` and the like, or outside of the project and its data folders.
- "Saw no run" doesn't mean that nobody tested it, for example in a sandbox.

`hound show e48 --pr` prints Decisions and Verification for a pull request: what was decided and by whom, this line, the runs
behind the result, and the result as it is.

A run without a name in the copy of e48 belongs to e48. In another checkout it belongs to the experiment of the last run, result or
decision (`-u`, `-d`) that was typed there. A plain note doesn't count, because reviewers write them too. Every program that hound starts has its
run and the first word of its command in `HOUND_RUN`, as in "r31 ./check".
All of this works the same on Linux.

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

## A copy

`hound copy e48` prints the folder of a copy for an agent that changes code. `ovnfs` makes it if it is there, with
everything that lies in the project. Else it is a git worktree, with only what is committed. `--remove` refuses as long as
a file in it is neither committed nor the same in the project, also one that git ignores or one of a repository inside. It
refuses if a run is going there or no branch holds the last commit. Commits stay: git keeps them on the branch
`hound-e48`, and `ovnfs` refuses. If the project is a folder of its repository, the copy has all of the repository.

## Deleting

`hound delete` is for the owner. First it only says what goes, what stands on it and how much disk that frees,
and `--yes` or a second click does it. The answer has a key, and with `--seen KEY` nothing
is deleted if something else would go by then. The page always sends it. The files of the threads and runs go first, then the code that no other run or mark
needs, all of `reads/`, and the record is written again without the texts. If that breaks off, the same command goes on.

- What a chat wrote about a deleted thread stays in `chats/`. The answer names those chats. A deleted chat keeps its number
  and isn't read again. The logs of the agent programs themselves aren't hound's, and it never touches them.
- Something that was only taken back keeps its text.
- While the code is put together again, other commands wait.

**Packing.** The server packs by itself, one file at a time beside its loop: a chat after an hour without a new step or at
8 MB, and what a finished run printed from 16 KB on. Whole lines go into zstd pieces of 1 MB, so any place is read by
unpacking one piece. The order makes a stop harmless: write the pieces, flush them, read them back and compare, write the
lengths into `c5.json` or `out.json`, then remove the plain file. What lies behind the lengths doesn't count, and the next
write cuts it off. Chats of an older hound, with the outputs in their lines, go the same way once. An output with a line over
8 MB stays plain. `hound tidy` packs everything now, and `code.git` too. A delete waits until a packing is over: both take `.tidy.lock`.

Of a damaged file only what can't be read is left out. `show` counts the missing steps, `find` the missing parts, and `hound tidy`
names the chats and whatever it couldn't pack. Nothing is written over them. If `c5.json` itself can't be read, the files get the
ending `.lost` and the log is read again. What was cut off a plain file is filled with lines `[lost]`.

Without hound: unpack the first `words.packed[last]` bytes of `c5.jsonl.zst` with `zstd -dc` and add the first `words.plain` bytes
of `c5.jsonl`. The same with `outs` gives the outputs, and `out.at` and `out.len` of a step are bytes in that text. The last line
with the same `n` counts.

## A search

`hound find` has no index and keeps nothing in memory. Each time it reads the record, what runs printed, the
project's text files, `.hound/files`, `.hound/rules` and the saved chats, in pieces, six side by side.
That happens in a process of its own, `hound serve search`, because the server would keep the memory that a search takes. It
goes on with other commands meanwhile. A message that started several experiments is one line with all of them behind it. Only threads are ranked. Long texts stand below them and never change their order.
Chats are counted until `--chats`, which shows the best place in each of ten at most. What tools printed in them is only searched with `--outputs`, and the answer says so. Of other projects only the record is counted until `--all`. The chat that asks
is left out, and in chats every command of hound with its answer.

## The page

The server serves it on 127.0.0.1. Twelve desks read and write the sockets, each serves one browser at a time.
A request becomes a job in the same line as the commands, so a slow browser never holds one up. Each desk waits
5 s at most for a request and for every 64 KB of an answer. So a program of this machine that sends many half
requests can make the page wait, but not the commands.

| Address | What it is |
|---|---|
| `/`, `/P/` | all projects, and what needs the owner now in one |
| `/P/q9`, `/P/project` | the room of a question, and the one of the project for what has no question |
| `/P/e48`, `/P/r213` | the same room with this experiment or run open beside it. `?wide` leaves the room out, `?all` shows what is cut |
| `/P/graph?open=q5&at=e48` | how the experiments hang together, with the lane of `q5` open and `e48` beside it |
| `/P/c5?at=120#120` | a chat, with the 200 steps around this one. `?out=120` is all of one step as plain text |
| `/P/find?q=leak` | the threads, runs and posts that have these words. Outputs, files and chats only `hound find` reads |
| `/P/r213?line=41#out` | a run with what it printed around line 41. Lines count as a terminal shows them, everywhere |
| `/P/compare?of=e2,e3,r9` | their curves in one plot, the pictures with the same name, of each thread the newest, and a row for each run |
| `/P/e48?plot=val.loss` | the same page with the plot of this number first |
| `/P/own?at=r7:view.html@3fa9...` | the page of an agent in a post, for its frame |
| `/P/e48?to=e48.7#e48.7`, `?ask=e48.9` | the field answers this post, the dock shows this one of the things that wait. `?to=r213:41` or `?to=train.py:41` writes to a line, and `&wrong` asks why it is wrong |
| `/P/view?name=loss`, `/P/rows?view=loss&of=e48` | a view of the owner for the frame, and its runs as JSON |
| `/P/file?at=train.py:41` | a file of the project now, with `&of=r213` as this run found it |
| `/P/changes?since=N&of=e48` | waits until the page of `e48` would look different, 25 s at most |
| `/P/do`, `/P/seen?e48=N` | a click as a list of words, and up to where the owner has read. `seen?looked=` only says that they looked, and `&all` counts for all experiments of a room |

Four pages can wait at the same time, the next one is told to come again. With `HOUND_CLOCK=2026-12-28T17:40:00Z` a
server takes that for now on its pages, so that `./see` can compare pictures. Everything else keeps the real time.
Without Chrome or Chromium `./see` compares only what commands print, and says so.

**What it says.** Every sentence comes from the record. Only what a project is about can also come from outside: if nobody
wrote it with `hound`, it is the first paragraph in the first 8 KB of its `README.md`. The first page has an answer for every
question. A thread is new as long as an agent wrote something in it
after its page was open. Under the owner's words stands who saw them first, or that nobody has yet. Under an answer stands what the
checks say about the code, if one ever ran. That is compared beside the loop when the page opens and after every new entry, so
on a page that stays open it can be older than the files. The three dots hide or delete a thread and take
back or delete a post. Behind them "This is wrong" opens the field for the reason. A click on the number of a line opens it for that line. For a file that goes to the experiment that
last read it. hound keeps the content that the page shows, so the comment finds its line when the file has changed. On a phone there is no "New question". The dots open without a script, but every click that changes something needs it, and so do the
live updates. The page of all projects only shows.

**Rooms and threads.** The page has the areas `#rail`, `#room` and then `#side` or `#panel`. Every link works without the
script. With it a click fetches the page and swaps the areas by their ids, so the room stays where it was scrolled.
`core/room.blood` decides what the talk is: what somebody said, what only happened, and what stands below what. Small things
of one author in a row are one line, and so are decisions or remarks that they wrote within two minutes one post. A
message of the owner that started several experiments stands in full only in the room. A long text shows its beginning, and a page only
its newest part. The rest is behind "show all". What waits for the owner stands above the field to write, one at a time.
What is half written is kept in the browser's tab, by the name of the post or thread it answers. If a question is over while somebody
answers it, their words go to the field for everybody, but the cursor doesn't. `@` in the field lists the agents that can be called.
Under 1,240 pixels `#side` folds to the line `#fold` under the head, and opens over the page.

**Words of trust.** "Checked" stands only at an answer that somebody began to read after it was written. "Settled" stands at a remark
that the owner closed, or that is said to be fixed in a run that ended well. Else the page says who answered, and how that run ended.

**Graph.** A lane for each question, its experiments beside it, and a line from each to what builds on it. The column is one more
than that of the deepest one it builds on. What builds on nothing is in the first. In its lane an experiment hangs on one ground: from the same question,
then the deepest, then the latest. The head of an experiment follows the same rule, `Project.ties`. Of two
that name each other the later one builds on the earlier one. A lane folds to dots if every answer in it was read, nothing in it is doubted, running or without an
answer, and nothing waits for the owner. In each column it shows the latest 16 dots and counts the others. Only experiments in the lists are
drawn: what builds on a run without an experiment, on a question or on something hidden has no line for that. The head of its thread
names it, and so does `hound show graph`. The head names three of each and counts the others. A click on a card opens the thread beside the graph.

**Plots.** The page of a run or an experiment shows the two most telling numbers, with more than 60 runs only a link to all
of them side by side. There it is one number with more than 100 runs. The others are links.
A number with one value in each run is a point for each run, over the setting that changes if it is only one, not
counting the seed. Everything else is a line, over the column `step` or `epoch` of its file if all runs have one that
tells their rows apart, else over the rows. A table that a run printed is no line: several columns in the same rows, and none that counts steps,
epochs or time. At most the last 300 runs are drawn, and a line above says how many there are, and
which of them have no such number, a gap of NaN in between, or no points because of too many columns. What failed, is
hidden or doesn't stand is drawn hollow, never left out. An experiment has one colour, the seventh and later ones are
grey. The server draws finished SVG from `points.json`. While somebody looks at a run that goes on, its numbers are
read again every 5 s, or less often if reading takes over half a second.

**Pieces.** What an agent writes can show more than words: `![caption](r7:loss.png)` a picture, `rows.csv` a table, `split.py#40-52`
lines of code, `page.html` a page of its own, and the blocks `mermaid` and `chart`. All of it is in the text of the post, so there
is nothing else to keep. When the post is written, hound adds the print of each file, `r7:loss.png@3fa9...`, and keeps its content.
Of what a run wrote hound only knows size and time, so a file that changed since is refused. Code is as the run found it.
A chart takes rows that a run printed (`rows: r6`), a file (`r6:rows.csv`), or one row for each run (`rows: e4`). For the last
kind hound writes the runs that are over into the text, so the chart never changes, and the line below counts those that came since.
It becomes lines if `x` counts steps or time, else dots. The answer says in words what was drawn and what was left out, and a
wrong name refuses the command and says which there are. This holds for every text that an agent gives a command, `-u` and `-d`
too, and happens before the command runs. Limits: 1 MB for a file, 10 MB for a picture, 60 boxes, 2,000 dots, 24 pieces on a
page. Cards and lists show the text without its pieces and only the words for them, "chart, table". A page of an agent has the frame and the policy of a view, and gets no rows. Texts of the owner have no pieces.

**Views.** `.hound/views/NAME.html` is a page of the owner's own, mostly written by an agent. It stands in a frame
without an origin and with a policy of its own: no network, no storage, no links, and nothing of the page around it or
its key. The address is its own and no `srcdoc`, because a `srcdoc` inherits our policy and that forbids its scripts.
Our policy lets frames show only this address, so a view can't go elsewhere and take something along. Our script sends
it the rows, and it sends back its height. The line above it is ours. A policy doesn't stop everything: WebRTC,
`preconnect` and `prerender` get past it. The header `Connection-Allowlist: ()` stops those, but only Chrome is known
to have it (tried with 159): in Safari, Firefox or an older Chrome a view can still send the rows out these ways.

**Who gets in.** The page lives at `http://hound.localhost:4717`. Browsers take that name for this machine, and a
cookie goes to every port of a name, so under 127.0.0.1 other servers would get the key too. A request has to name
this address as its host, a click also as its origin. That stops other sites. 127.0.0.1 and localhost are only sent
on to the right name. Everything needs the key from `server.json`, which `hound open` gives to the browser and which
stays there as a cookie. That stops other users of the machine. It doesn't stop a program of the same user: it can read
the key and then click like the owner. So a click is a record and no proof.

A file of the project is never a page of ours. Texts are shown as text, pictures get no scripts and an origin of
their own, everything else is a download. Links and `..` are followed first, and what lies outside is refused.

## A chat

Only if the owner switched it on for the project, the server looks once a second at the logs of the agent
programs and turns new lines into numbered steps: typed, told, said, ran, edited, looked, helper, other. A
number never changes. `hound show c5` counts the lines that no reader understands. Only what the owner really
typed counts as their words.

- **Which chats.** Those whose folder is in the project, a copy or a worktree, or in one that the owner added
  (`hound options --chats-from FOLDER`), and their helpers. Each gets its number when hound finds it. A chat from elsewhere
  that types a command here gets a number too, but it is never read, and its `-w` stays a quote.
- **Reading.** Beside the loop, one part of 8 MB after the other, the chat that changed last first. The
  steps are written before the place in the log, so a crash in between repeats a part with the same numbers.
  Databases are asked beside the loop too, with the program `sqlite3`, read only.
- **Words.** `-w` is looked up in the chat that typed the command, then in the one that started it, for up to a
  second. Words in a block that the owner pasted count only as pasted, and only if the whole second brought no typed ones. If hound
  is still behind then, the command is refused and says so. A message named by its number is pasted if any part of it is. If the words stand nowhere, or in several messages, the command is refused and says what to do. It
  stays a quote if the chat isn't read or its program doesn't tell who typed. In a helper only what the owner typed
  straight into it counts, and only Claude Code tells that.

- **Which step.** A call is in the log before its command runs. If one call holds all words of the command, the entries that
  the command writes get `"from":"c5:120"`. If the call is over and the chat still runs something, the step isn't said. If two
  chats of a family hold the words at once, or none does, hound says "or a helper". The time alone never counts. Claude Code logs what a script typed only when the script is over.
- **Who typed it, later.** An answer to "c1 or a helper" always names what was written: `written as e4.7`, `e4 opened in q1`,
  `r5 started for e4`. Once the log of a script holds that line, its step typed the command. One new entry of the kind `typed`
  then gives all that the command wrote its chat and its step, and whose turn it is, news and pages follow. It counts only for an entry
  that is unsure, in the same family, and if the step (in a script: the script) began before the entry. The starter's log comes
  before that of its helpers, because a fork begins with a copy. hound puts `| ` in front of a shown text that looks like such a line.
  An answer that was cut away stays unsure. `hound tidy` looks through all saved chats once more.
- **Who wrote a line.** `hound why train.py:41` reads the saved chats when somebody asks, in the process that also searches,
  and keeps nothing. It takes the oldest edit that brought the line into the file with this path, in any copy of the project. A failed
  edit, a deleted file and a line that a patch only moved don't count. "Perhaps" stands before a folder that is gone and where
  no run ever was, and before a new file in a chat read by an older hound: its steps don't say what was new. Without an edit it takes the oldest script that holds the line and has something in it that writes files, and says that this
  proves nothing. A line that changed since, or that was never in a chat, is unknown.

The experiment is the one whose runs were in the copy of the edit, else the one where the chat had written down what it understood or
decided, or started a run, without a result yet. Comments, answers and readings are no work, and of several it names none. The
owner's words are those that the experiment quotes, else their last message before the step.

The page of a chat doesn't move while the chat goes on: load it again.

Known limits: a command inside a script file or behind an alias counts as typed by the main chat. A script that prints, unchanged, the answer that another one got while both ran can get its name, if its log is read first. Of an output 4 MB are kept, of any other text 200 KB. Long outputs
that Claude Code keeps in files of their own are only named, and it deletes them after about 30 days.

## A reading

hound starts no readers. `hound ask e48 --check` prints a line for a fresh agent, always the same one, because what the
author says about the work would change what a reader finds. The reader types `hound read e48`. What it shows is put together once,
at part 1, so that no part moves while somebody reads. If the work was done in a copy and git has a change there, that is one page: what was asked, understood, decided and claimed, the open comments,
the files and the command of git that shows the change. Everybody can read and mark. Every opened part is an entry, so the thread can say how
much was opened and what was cut. It never says that something is fine.
A reading is a check, and a mark `checked` takes a doubt away, only by one rule: hound knows which chat it was, and that chat did no work there before.
A reading also needs every part opened. "c1 or a helper" is no check yet, and `--end` says so. Once a log names the chat, the same entries count, or the thread says why not.
hound can't count how many marks each of several unsure helpers left, so the limit of five doesn't hold for them. If they read at the same time, they share the parts that hound keeps for them.
The first part says how to mark or why not, and names up to 200 changed files.
Until `--end` the reader isn't told the open marks of others, only that there are some. What was declined or repaired it sees, with the reason.

A mark is refused if its quote isn't at its place. A file is taken as the runs of the experiment had it, the
latest first. One reader leaves at most five marks on an experiment, and none on work of its own chat, except
`checked`. A helper with a chat of its own may check the work of its main agent, and its marks say whose helper it is. A mark has at
most 35 words, on a line of a file 60, with room for the smallest fix. The reader also gets the branch, its commits and changed files, and the check. The owner's own
marks need no quote.

A comment on a line of a file keeps the file as it was. Later hound compares that with the file of now: a line that is
the same moves along, else it says "changed since" with the old line. It looks at six files at most for one command.

## The parts of `app`

| File | Does |
|---|---|
| `main` | picks the role |
| `home` | folders, options, which project a folder belongs to |
| `record` | loads and appends `record.jsonl` |
| `caller`, `mail`, `client` | who called, the files between command and server, the command's side |
| `server` | the line of commands and the clock |
| `commands` | hands every command to its part, and gets `core` the facts it needs |
| `check` | what the checks of the project say about a folder, a commit or a pull request |
| `setup` | `init`, `options`, `off`, and the list of all projects |
| `runs` | the start and the end of a run, and what it builds on |
| `around` | which Python and packages a run has |
| `rules` | makes programs of the owner's rules and asks them |
| `fence` | the rules around a run, and the start for a command in a sandbox |
| `code` | saved code and what changed between two states of it |
| `hold` | the holder, and following a run |
| `why` | who wrote a line, and the page of a chat |
| `search` | the texts for `hound find`, read in a process of its own |
| `pack` | files in packed pieces: append, pack, read any part |
| `store` | the files of a saved chat, and what is packed when |
| `files` | which files a run read and wrote |
| `numbers` | reads the numbers of a run, and looks for those of a result |
| `views` | the files of the owner's views and the rows for them |
| `pieces` | what posts show: keeps their files, says what was drawn, gets it for the page |
| `plots` | what the page draws of the numbers, and when they are read again |
| `talk` | where commented lines are now, what a repair changed, and what the owner wrote before a run |
| `look` | `hound show` for runs, lines and files, and `hound diff` |
| `reading` | what a reader gets: code, outputs and files |
| `keep` | copies, deleting, and what hound keeps on the disk |
| `data` | the answers with `--json` |
| `chats` | follows the logs, finds the owner's words |
| `http` | as much HTTP as the page needs, and who gets in |
| `web` | the page: which address shows what |

## What an agent may not do

Delete something, switch hound off, or on again after the owner switched it off. Switch on
runs from inside a sandbox. Set a limit,
a rule, a fence or a note for the whole project, take back what is the owner's, or let hound read the chats, without the
owner's words from a chat. Speak as the owner.
Everything else is allowed and visible. hound is made against slips, not against cheating.
