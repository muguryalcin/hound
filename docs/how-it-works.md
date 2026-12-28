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
| owner | the one person whose words count. Only what they typed or clicked is theirs |
| agent | a program such as Claude Code that works for the owner. A chat, `c5`, is one session of it, the fifth that hound met in this project |
| mark | an entry that points at a place: mistake, decision, request, look, checked, wrong |
| result | what somebody says came out, with the runs it stands on. An experiment can have several, the last one counts |
| doubt | "check again": a result stands on a run, a file or a result that was marked wrong or deleted |
| reader | a fresh agent that reads one experiment and leaves marks |

## One program, three roles

| Role | Started by | Does |
|---|---|---|
| command, `hound new ...` | an agent or the owner | sends its words, its folder and who called to the server, prints the answer. Starts a server if there is none |
| server, `hound serve` | the first command | the only one that writes the record. Keeps all projects in memory, answers commands and the page, reads chats |
| holder, `hound hold` | `hound run` | one per run. Holds the program in its own terminal and writes what it prints. Outlives everything else |

A crash of one role never takes another one with it. If the server can't be reached, `hound run` still runs
the program and says that nothing was recorded.

## On disk

```
~/.hound/                      or $HOUND_HOME
  server.json                  port, key and process of the running server
  projects/concepts/
    record.jsonl               the record, one entry per line
    code.git                   the exact code of every run and every kept file, stored once each
    runs/r213/                 start.json, out (every byte), files.jsonl, end.json, sock
    chats/c5.jsonl             the steps of a chat
concepts/.hound/               in the project
  project.json                 the name. In git, so that copies know where they belong
  rules/  views/               the owner's own. In git
  files/e48/                   files of a thread. Ignored by git
  mail/                        requests from inside a sandbox. Ignored by git
```

The record is written by one process, one line at a time, and flushed before the answer goes out.
A torn last line is cut off at the start and reported. Nothing in it changes later, except that the owner
can delete: the entries keep their places, names and links, and lose their texts. The first line is
`{"format":1}`. A hound that is older than a record leaves it alone and asks for an update.

What the owner has already seen is not part of the record. It is in `seen.json` and may be lost.

## What follows from the record

`core` works these out when somebody asks. The tests in `core/project_tests.blood` are the exact rules.

- **State.** An experiment is an idea until somebody writes what they understood or runs something. A
  thread is done when its last result came after the last thing that began in it.
- **What holds.** Notes, limits, rules and views of the owner hold for everything inside a thread. Every
  limit on the way out counts. Of rules and views with one name the closest counts. An agent can propose
  one, and it holds once the owner says yes.
- **Whose words.** The owner's own, or passed on by an agent from a message that hound found. What hound
  can't find is a quote, and a quote is only a proposal.
- **Doubt.** It starts at a wrong run, result or content of a file, goes to every result that stands on it,
  and stops where somebody checked since. Links go to a result, not to an experiment, so an old result can
  be wrong while the new one is fine.

## A command

1. The command sends `{args, dir, session, ...}` to `POST /do`. The page sends the same with the owner as
   the caller, so there is one way to do everything and the page can do nothing that a command can't.
2. `app` gathers what the command needs from outside: the changed code, a chat message, a file.
3. `core` decides. It gets the project and plain data, and returns the entries to write and the answer.
4. `app` writes the entries and sends the answer.

An answer is one type with two forms: text for people and agents, JSON with `--json` and for the page.
The most important line comes first. What is left out is counted. A refusal says what to type instead.

## A run

1. The server checks limits and rules, saves the code, gives out the name and writes `start.json`.
2. The command starts a holder in the caller's own environment and passes the output through. For the
   caller it is as if the program ran directly: same output, same exit code, pipes stay pipes.
3. The holder writes `end.json`. The server adds what it learned: files read and written, numbers.
4. If a holder ends while no server runs, the next server finds the `end.json` and catches up.

## What an agent may not do

Delete something, set a limit, a rule or a note for the whole project without the owner's words, or speak
as the owner. Everything else is allowed and visible. hound is made against slips, not against cheating.
