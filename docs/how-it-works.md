# How hound works

The contract between the parts of hound. If the code and this page disagree, one of them has a bug.

This page holds for all parts. Each part has its own: [runs](runs.md), [the page](page.md), [chats, search and readings](chats.md).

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
| mark | a note with a kind, which points at a place: mistake, decision, request, look, checked, wrong |
| turn | who has to say the next word in a conversation: the owner, an agent or nobody |
| check | a reading that opened every part and was ended by a known chat that did no work there, or a mark `checked` of such a chat or the owner on the experiment or its result |
| stands | where the work on an experiment is, as `core/stand.blood` works it out: not begun, in work, done, being checked, comments to repair, repaired, checked. Every command and the page say it in the same words |
| result | what somebody says came out, with the runs it stands on: those that its text or `--runs` names, else all that ended well since the last result, else those of the last result. An experiment can have several, the last one counts |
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
    reads/c7-e48.json          the parts that a chat or its helpers read, until the end of the reading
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
A torn last line is cut off at the start and reported. A whole one that only lacks its line break gets one. Nothing in it changes later, except that the owner
can delete: the entries keep their places, names and links, and lose their texts. The first line is
`{"format":2}`, since chats and outputs are packed. hound leaves a record with any other number alone and says so.

`seen.json` and `reads/` are not part of the record and may be lost. Then nobody hears again what they missed,
and a reader begins again. `seen.json` also has what each chat asked about, as `c5 e12`, and
which experiment was last worked on in each copy. As `/checkouts/birds-split 97` it has what one of a family wrote from a
copy, until a log tells who it was or the copy is gone.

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
- **What it builds on.** `--from`, `hound link`, and names in what somebody understood or found out make a link. A decision, a comment,
  a mark or an answer never does, nor does a name in backticks, in quotes or right behind a command: "type hound read e26". "The hound run r1" does.
- **Who disagrees.** `hound link e2 e1 --as disagrees` stands at both and at the questions above them, until it is taken back or one is deleted.
- **Who works on it.** Whoever has a run going there or did something in the last hour, since the last pause of an hour. Nobody, once it is done.
- **Whose words.** The owner's own, or passed on by an agent from a message that hound found, in a chat or among the posts here ("owner in e4.7"). Where hound
  can't look, it is a quote, and a quote is only a proposal. What the owner pasted is a quote too, with its message: "pasted by the owner in c1:3". What isn't in the chat at all is no quote but the agent's own word, shown with "not found in the chat".
- **Doubt.** It starts at a wrong run, result or content of a file, goes to every result that stands on it,
  and stops where the owner or another chat than its author has said since, with a mark `checked`, that it holds. An author's own is only told, and who read it to the end
  without that mark is asked for it. Links go to a result, not to an experiment, so an old result can be wrong while the new one is fine.
- **An open mistake.** Every answer that rests on it names it, on the page and in `hound show`, until it is repaired or declined, also while it waits for the owner because
  two agents can't agree. An answer rests on what it names, on what its experiment builds on, on everything inside it, hidden or not, and so on. Guessed links don't count,
  nor does what only an older answer to a question named. A comment on a program without an experiment counts for that program only.
  An answer that is marked wrong or has to be checked again counts like an open mistake. Nobody repairs it, so there it ends as a doubt does. A new answer alone doesn't end it,
  because its writer may not have heard of it. `tests/signs.py` has these two rules a second time and compares them with what hound says, so change them there too.
  An answer that is taken back or deleted takes the links along that hound made from its words, unless a later answer of the same experiment, or of the project, can need them.
- **Whose turn.** A comment and what answers it are one conversation. A mistake or a request of a reader, and what the
  owner writes at a post, a run or a line, is for the agent that last worked there. A question and a decision are for the
  owner. A note to a thread itself asks for nothing.
  A comment of an agent is open until somebody else than its writer has spoken after it. Then a second check is due. What somebody says about their own work is no comment, but what the lead says is one. `core/talk_tests.blood` has the exact rules.
  - `@c7` in a note, a mark or an answer calls that chat, and nothing else does. It reaches only a chat that wrote an entry here before, by typing a command or starting a run. For any other name hound says so. In backticks or quotes it is an example. What somebody understood,
    decided or found out calls nobody. A call stays open until c7 answers there, whatever others write meanwhile. One by an agent also ends when c7
    does anything in that experiment or its runs after it was shown the call. One by the owner doesn't, so their words don't get lost, and whom they call may answer there also under a question. Of two chats each has its own. A call by the owner takes the turn from the
    others. One by an agent takes it from nobody, is news and holds nobody up. An owner's yes or no ends the calls before it.
  - A question can have two to four choices, none of them only a number. The answer is the text of the choice, however the owner chose it.
  - An agent settles a comment of another agent with `--fixed` or `--no` and a sentence. With `--fixed` hound says what it
    saw: whether the run ended well and what changed since the run before. It never says that something is repaired.
  - Nothing that an agent answers counts as the owner's yes or no, also not a quote that hound can't find. After an agent's no, a comment
    of the owner is theirs again.
    `--fixed last` is the last run of the experiment in this folder since the last word there. It has to have ended well, and if somebody
    else can have run something there since, hound names the runs and refuses. In a copy "c1 or a helper" counts as one.
  - After two answers from each side it is the owner's turn, whatever was said last. `--fixed` is always possible.
  - A note of the owner stays until they take it back. Then no agent hears of it any more, and one that was shown it hears that it doesn't hold. What an agent answered with `--fixed` is only shown short, with `(done: q1.19)`.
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
   Before that a word that models type first, such as `hound search`, becomes ours. The table is `GUESSES` in `core/command.blood`, and only
   what stands before `--` changes. The help shows one word for each thing. A guess that could write something else than was meant is refused.
4. `core` decides. It gets the project and plain data, and returns the entries to write and the answer,
   or a refusal that says what to type instead.
5. `app` writes the entries and sends the answer. What a run printed can have gigabytes, so for
   `hound show r213 --full` the answer only names the file, and the command reads it itself.

Under an answer an agent finds `YOUR TURN`, two comments at most with the command that answers each, or only their number if that chat was shown them in the last ten minutes, and then `NEWS`, first the calls by other agents.
News are calls, answers to the chat, words of the owner, a question or an idea that they open (for every main chat, no helper), a doubt about its results, and what others wrote in the experiment it works on.
That is the last one where it did more than comment. All else is one line with a count and a command. A chat's own words are no news to it. If hound
wasn't sure who wrote an entry in a copy, it is no news to that chat's helpers in that copy, unless it calls them.
`hound done` lists what is open in its experiment, and tells an agent once in a thread that a result begins with eight words or fewer. Only a rule of the owner can refuse an answer.

The most important line of an answer comes first. What is left out is counted. `--json` gives the same as data for `show` and `find`,
with text only for lines and files. It tells no news, the next command does.

**Who called.** The agent programs set variables with the id of their chat. If two are set, the closest agent
among the parent processes counts. No agent anywhere means the owner. Claude Code gives its helpers the id of
the main chat, and nothing else in their variables tells them apart. If hound reads the chats, the one whose last calls
hold the command typed it. A script can type the same words. So if no call holds them together, if another chat of the family runs something too, or if it did so since a call that is over, hound says "claude c1 or a helper".
Such a reading or mark counts for nothing until a log says who it was, and no helper of c1 can check what that command wrote.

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
