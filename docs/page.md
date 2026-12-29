# The page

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
wrote it with `hound`, it is the first paragraph in the first 8 KB of its `README.md`. 
**The first page** says what happened, and what now: what `hound done project "..."` wrote and when, what fell, what needs the owner,
where somebody is at work, and the questions with new answers. At work is a thread where something runs, or where an agent did something in the last 15 minutes
and no answer or end of a check came since. A thread is new as long as an agent wrote something in it
after its page was open. Under the owner's words stands who saw them first, or that nobody has yet. Under an answer stands what the
checks say about the code, if one ever ran. That is compared beside the loop when the page opens and after every new entry, so
on a page that stays open it can be older than the files. The three dots hide or delete a thread and take
back or delete a post. Behind them "This is wrong" opens the field for the reason. A click on the number of a line opens it for that line. For a file that goes to the experiment that
last read it. hound keeps the content that the page shows, so the comment finds its line when the file has changed. On a phone there is no "New question". The dots open without a script, but every click that changes something needs it, and so do the
live updates. The page of all projects only shows.

**Rooms and threads.** The page has the areas `#rail`, `#room` and then `#side` or `#panel`. Every link works without the
script. With it a click fetches the page and swaps the areas by their ids, so the room stays where it was scrolled.
`core/room.blood` decides what the talk is: what somebody said, what only happened, and what stands below what. Small things
of one author in a row are one line, and what an agent decided, understood or wrote within ten minutes is one post. All runs between two posts are one line, whoever
started them. The comments of a check are one post with a line for each, the answers of one agent to them another one, and each answer also stands below its comment. A
message of the owner that started several experiments stands in full only in the room. A long text shows its beginning, and a page only
its newest part. The rest is behind "show all". What waits for the owner stands above the field to write, one at a time.
What is half written is kept in the browser's tab, by the name of the post or thread it answers. If a question is over while somebody
answers it, their words go to the field for everybody, but the cursor doesn't. `@` in the field lists the agents that can be called.
Under 1,240 pixels `#side` folds to the line `#fold` under the head, and opens over the page.

**Roles.** `Project.role` in `core/room.blood` says who somebody is in a thread. Who opened it and left the work to others is the lead, who only read
and commented the checker, who began after the first comment and repaired something the repairer. Everybody else has the name of their program, also "c1 or a helper", because hound doesn't know who of them it was. Each role has one face and one
colour. The chat stands behind it as a link.

**Words of trust.** The head of an experiment, its card, the graph and the first page have the line of `core/stand.blood`, the same as `hound read`. "Check again" stands before it if the answer rests on a mistake. "Checked" stands only at an answer that somebody began to
read after it was written. A comment says which run it was repaired in and how that ended, and the post of the repair counts one whose run failed as a try, and says so if nobody has checked it again.

**Graph.** A lane for each question, its experiments beside it, and a line from each to what builds on it, also to one that its opening sentence (`--own`) names. Lines between two questions are faint until somebody points at one of their ends. The column is one more
than that of the deepest one it builds on. What builds on nothing is in the first. In its lane an experiment hangs on one ground: from the same question,
then the deepest, then the latest. The head of an experiment follows the same rule, `Project.ties`. Of two
that name each other the later one builds on the earlier one. A lane folds to dots if every answer in it was read, nothing in it has to be repaired or checked again, is running or without an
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
is nothing else to keep. In a heading or a table a file is refused, because the page shows none there. When the post is written, hound adds the print of each file, `r7:loss.png@3fa9...`, and keeps its content.
Of what a run wrote hound only knows size and time, so a file that changed since is refused. Code is as the run found it.
A chart takes rows that a run printed (`rows: r6`), a file (`r6:rows.csv`), or one row for each run (`rows: e4`). For the last
kind hound writes the runs that are over into the text, so the chart never changes, and the line below counts those that began or ended since.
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
