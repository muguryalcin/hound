# Working on hound

hound keeps track of experiments for one person and their coding agents: what was asked, what the
agent understood and decided, what ran, what came out, and what was said. The base never changes:
**it knows and keeps track of everything by itself, and people and agents can ask it.** Everything
else is extra.

`docs/` is the contract. Read the sections about what you change: `grep -n "^#" docs/*.md`.

## The code

| Folder | What is in it | Rule |
|---|---|---|
| `core/` | names, entries, threads, everything that can be decided from data | pure: `caps: []`, no files, clock or network |
| `app/` | the program: command line, server, runs, chats | thin: reads, asks core, writes |
| `chat/` | readers for the logs of agent programs | pure: lines in, steps out |
| `page/` | the web page: finished HTML from the server, one small script | no build step, no framework |
| `tests/` | tests that start the whole program | in a temporary home, never the real one |

It is Blood. Load the skill `blood` first, then `blood guide TOPIC` and
`blood map --sig 'NAME.*'`. Trouble with Blood goes into `docs/blood.md`.

## How a change gets in

1. One task, one branch, one checkout: `cd "$(ovnfs new ~/Development/hound --name hound-NAME --rev origin/dev)"`,
   then `git switch -c NAME`.
2. Your experiment is the task: `hound read e26`. Start at the places it names, look up the rest when
   needed. What you decide goes there: `hound note e26 -d "..."`.
3. Test what the change promises, by function or command. Try `./prove FILE`.
4. `./check` passes. `./see` shows what it changes.
5. Push the branch and open a pull request to `dev`. `.github/pull_request_template.md` says how
   title and text look, also of commits.
6. Fresh agents check it, repair it and check the repair, each with `hound read e26`.
7. The orchestrator merges it and removes the checkout.

Nobody pushes to `dev` or `main`, or force-pushes. `main` is what the owner accepted.

## What good means here

- **The smallest complete change.** First look for something to delete or reuse.
  Two ways to do the same thing are a bug. A cleanup that adds lines is no cleanup.
- **Wrong states can't be written down.** Fix the type before you add a check.
- **Texts from outside are checked once,** where they come in, and refused there.
- **Say what was seen, never more.** "Changed while r1 was going", not "r1 wrote it". "Not known" is better
  than a wrong name, a false alarm or a false yes.
- **Nothing holds up or ends the server.** Programs and people write any bytes. Read in parts what can be
  big. What takes long runs beside its loop.
- **An error says what to type next.**
- **Comments say why,** never what.
- **Tests never pass by luck.** No sleeps, no real clock or file times, no race: wait for the event.
  A fix brings a test that failed before it.
- **The owner, an agent, its helper or one without a known name** can type a command. Test what differs.
- **No new dependency** without its reason in the pull request.
- **Every number in a text was measured,** or the text says that it wasn't.
- **Text for people and agents:** short plain English sentences, the important thing first, words from
  the list in `docs/how-it-works.md`, no long dashes, no praise or filler.

## Checking

In this order: does it do what was asked, can it lose or invent data, what happens when it fails
halfway, can it be smaller, is it tested through its promise. A comment needs a failing example.
Taste is not a finding. The same kind of problem in a third round: stop patching, make it simpler.

## This Mac belongs to somebody

- Heavy commands go through `./slot`, `./check` does by itself.
- Temporary files go into `tmp/` of your folder. Clean up what you start: programs, folders, ports.
- The owner's chats, sessions, settings and other projects are off limits, also for reading or counting.
  Tests and trials use made-up data. Never stop Tern or Rex.
- Nothing private goes into the repository, a pull request or a web search.

## Changing these rules

A mistake that happened twice becomes a type, else a line in `check`, else a test, only then a line
here. Delete the line once something checks it. Plans stay out of the repository: the pull request
says why, `docs/` what is true now.

<!-- hound -->
Record every experiment with hound: `hound new` starts it, `hound run e48 -- COMMAND` runs each program, `hound done` ends it.
Run `hound skill` once, right before your first experiment.
<!-- /hound -->
