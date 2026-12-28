# Working on hound

hound keeps track of experiments for one person and their coding agents: what was asked, what the
agent understood and decided, what ran, what came out, and what was said. The base never changes:
**it knows and keeps track of everything by itself, and people and agents can ask it.** Everything
else is an extra and stays one.

Read `docs/how-it-works.md` before you change code. It is short and it is the contract.

## The code

| Folder | What is in it | Rule |
|---|---|---|
| `core/` | names, entries, threads, everything that can be decided from data | pure: `caps: []`, no files, clock or network |
| `app/` | the program: command line, server, runs, chats | thin: reads, asks core, writes |
| `chat/` | readers for the logs of agent programs | pure: lines in, steps out |
| `page/` | the web page: finished HTML from the server, one small script | no build step, no framework |
| `tests/` | tests that start the whole program | everything in a temporary home, never the real one |

It is written in Blood. Load the skill `blood` first, then `blood guide TOPIC` and
`blood map --sig 'NAME.*'`. Trouble with Blood goes into `docs/blood.md`.

## How a change gets in

1. One task, one branch, one checkout: `cd "$(ovnfs new ~/Development/hound --name hound-NAME --rev origin/dev)"`,
   then `git switch -c NAME`. First look at the open pull requests, `gh pr list --json number,title,files`.
   If one changes the same file, tell the orchestrator.
2. Test what the change promises, through the public function or the real command.
3. `./check` passes.
4. Push the branch and open a pull request to `dev`. The comments in
   `.github/pull_request_template.md` say how title and text look. Commits too.
5. A fresh agent reviews it. Fix every point or say why not.
6. The orchestrator squash-merges with the title and the **New** part as the text, and removes the checkout.

Nobody pushes to `dev` or `main`, and nobody force-pushes. `main` is what the owner accepted.
The orchestrator tags each version there: `v0.0.1`.

## What good means here

- **The smallest complete change.** Look for something to delete or to reuse before you add.
  Two ways to do the same thing are a bug. A cleanup that adds lines, tests included, is no cleanup.
- **Wrong states can't be written down.** Fix the type before you add a check.
- **Fail loudly at the edge, never inside.** Texts from outside are checked once, where they come in.
- **Say what was seen, never more.** "Changed while r1 was going", not "r1 wrote it". What couldn't be
  seen is said too.
- **Nothing holds up the server.** Read in parts what can be big. What takes long runs beside its loop.
- **An error says what to type next.**
- **Comments say why,** never what. A function that needs a long comment needs a better shape.
- **Tests don't wait.** No sleeps and no real clock: pass the time in, or wait for the event. A fix
  brings a test that failed before it.
- **No new dependency** without its reason in the pull request.
- **Every number in a text was measured,** or the text says that it wasn't.
- **Text for people and agents:** short plain English sentences, the important thing first, words from
  the list in `docs/how-it-works.md`, no long dashes, no praise, no filler.

## Reviewing

Read the task first, then the change, then run it. Look for, in this order: does it do what was asked,
can it lose or invent data, what happens when it fails halfway, can it be smaller, is it tested through
its promise. Say what you ran. Report at most seven points, the worst first, each with a place and
a failing example. "Nothing found" is a good answer. Taste is not a finding.

If the third round still finds the same kind of problem, stop patching: make it simpler.

## This Mac belongs to somebody

- Heavy commands go through `./slot`. `./check` does that by itself.
- Temporary files go into `tmp/` of your folder. Clean up what you start: programs, folders, ports.
- The owner's chats, sessions, settings and other projects are off limits, also for reading or counting.
  Tests and trials use made-up data. Never stop Tern or Rex.
- Nothing private goes into the repository, a pull request or a web search.

## Changing these rules

A mistake that happened twice becomes a type, else a line in `check`, else a test, and only then a line
here. Delete the line here once something checks it. Plans and task lists stay out of the repository: the
pull request says why, `docs/how-it-works.md` says what is true now.
