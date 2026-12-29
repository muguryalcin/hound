# The page

The server serves it on 127.0.0.1. Twelve desks read and write the sockets, each serves one browser at a time.
A request becomes a job in the same line as the commands, so a slow browser never holds one up. Each desk waits
5 s at most for a request and for every 64 KB of an answer. So a program of this machine that sends many half
requests can make the page wait, but not the commands.

| Address | What it is |
|---|---|
| `/`, `/P/` | all projects, and what needs the owner now in one |
| `/P/project` | what is known in the project, its questions, and the experiments without one |
| `/P/q9`, `/P/e48`, `/P/r213` | the page of a question, an experiment or a run. `?all` shows what is cut |
| `/P/e48?to=e48.7` | the same page with this post and what was said about it beside the text, and a field that answers it. `?to=r213:41` or `?to=train.py:41` writes to a line, and `&wrong` asks why it is wrong |
| `/P/graph?at=e48` | how the experiments hang together, with `e48` in short beside it |
| `/P/c5?at=120#120` | a chat, with the 200 steps around this one. `?out=120` is all of one step as plain text |
| `/P/find?q=leak` | the threads, runs and posts that have these words. Outputs, files and chats only `hound find` reads |
| `/P/r213?line=41#out` | a run with what it printed around line 41. Lines count as a terminal shows them, everywhere |
| `/P/compare?of=e2,e3,r9` | their curves in one plot, the pictures with the same name, of each thread the newest, and a row for each run |
| `/P/e48?plot=val.loss` | the same page with the plot of this number first |
| `/P/own?at=r7:view.html@3fa9...` | the page of an agent in a post, for its frame |
| `/P/view?name=loss`, `/P/rows?view=loss&of=e48` | a view of the owner for the frame, and its runs as JSON |
| `/P/file?at=train.py:41` | a file of the project now, with `&of=r213` as this run found it |
| `/P/changes?since=N&of=e48` | waits until the page of `e48` would look different, 25 s at most |
| `/P/do`, `/P/seen?e48=N` | a click as a list of words, and up to where the owner has read. `seen?all=N` counts for every thread, and `seen?looked=` only says that they looked |

Four pages can wait at the same time, the next one is told to come again. With `HOUND_CLOCK=2026-12-28T17:40:00Z` a server
takes that for now on its pages, so that `./see` can compare pictures. Everything else keeps the real time. Without Chrome
or Chromium `./see` compares only what commands print, and says so. `tests/clicks.py` clicks and types in a real Chrome
while an agent goes on with its work.

**What it says.** Every sentence comes from the record. Only what a project is about can also come from outside: if nobody
wrote it with `hound`, it is the first paragraph in the first 8 KB of its `README.md`.

**One page shows one thing.** On the left (`#rail`) are the ways through a project: Now, Questions, Graph, Find, the questions
without an answer, and who is at work, which Now itself has in its middle. The rest (`#main`) is one thing, with the way to it above.

**Now** says what needs the owner, with the buttons that answer it, and how many answers came since their last visit.
Half an hour without a look ends a visit, so what is new stays new while they read it. A card that was answered turns into one line in its place, with "Take it back", until an agent has seen the answer. The
headline only counts what an agent asked. Then: what was found to be wrong and what stands on that, the answers since the
last visit, five of them in sight, a button for the older ones that they never opened, up to three answers with a mistake
that nobody has repaired yet ("Has an open mistake"), and last where a program runs ("At work now") or somebody did
something a moment ago ("Last steps"). An answer stays in the list until the next visit. It is grey once its page was open
or somebody clicked "Mark all as read", which is only about the answers of that list. At work is a
thread where something runs, or where an agent did something in the last 15 minutes and no answer or end of a check came
since. The page of all projects shows what needs the owner and the new answers of each project, and changes
nothing.

**A thread** always has the same order. Under its title stands a coloured label that says how far one can trust it, with
who worked on it, how much there is and when somebody last did something. Then come whose idea it was and what the agent
understood, once there is an answer in one line that opens, the answer with what nobody tested, what needs the owner here, what others found in their words (what is
open, and the rest behind a click), what is different from the experiment before (settings and
lines, and more than five files behind one line), its experiments or its output, plots, pictures and
views, what was decided without them, how it went, and the field to write. Everything one only looks up is behind
"Details" (`#beside`): how sure the answer is, what it rests and builds on, which rules hold, and everybody who worked
here. When somebody opens a comment it stands beside the text, with all that was said about it and the field to answer it.
In a narrow window both lie over the text as a card. Closing it leads one step back,
so the next step back leaves the page. The answer of a question says how many results of its experiments are newer. Until somebody has checked the answer, the line of the project's own
checks stands under it. A list has the question, what came out and when somebody last worked there, the latest first.

**How it went** is told in rounds (`core/round.blood`). A round is what one agent did without a break of an hour. It is
one line that says what came of it, with the first words of a question or a comment, and opens to its programs, comments, decisions and texts. What the owner wrote
stands open between them. Of more than six only the last three are in sight. If at least two took turns, a table before the
earlier ones shows who did what in which round, for the last 15 rounds that brought something, but not in a narrow window. `core/room.blood` decides what is one
post and what stands below what: runs of one author in a row, the comments of a check, what an agent wrote within ten
minutes. An answer stands below its comment. What the owner says about anything else stands for itself, so nobody has to
open something to find it. A message of the owner that started several experiments stands in full only in the question. A
long text shows its beginning, and a page only the newest part of a long talk. The rest is behind "show all".

**Writing.** What is half written is kept in the browser's tab, by the name of the post or thread it answers. If a
question is over while somebody answers it, its card stays until they send it, empty it or go to another page. `@` in the field lists up to six agents
that can be called, and Enter takes the chosen one. The line below counts those that did something within the last hour. Find shows
results 150 ms after the last letter. A name such as `e54` waits for Enter. Under the owner's words stands who saw them first, or that nobody has yet. The three dots hide or
delete a thread and take back or delete a post. Behind them "This is wrong" opens the field for the reason. A click on the
number of a line opens it for that line. For a file that goes to the experiment that last read it. hound keeps the content
that the page shows, so the comment finds its line when the file has changed.

Links and dots work without the script. With it a click fetches the page and swaps only what is different, by the ids, so
everything stays where it was scrolled. What somebody writes in, points at or reads stays where it is when the page
changes, and a button that is new or had to move takes no click for 0.7 s: otherwise "Yes" could land on another question. Every
click that changes something needs the script, and so do the live updates. What the checks say about the code of an answer
is compared beside the loop when the page opens and after every new entry, so on a page that stays open it can be older
than the files.

**Roles.** `Project.role` in `core/room.blood` says who somebody is in a thread. Who opened it and left the work to others is the lead, who only read
and commented the checker, who began after the first comment and repaired something the repairer. Everybody else has the name of their program, also "c1 or a helper", because hound doesn't know who of them it was. Each role has one face and one
colour. The chat stands behind it as a link.

**Signs of trust.** The sign before a thread says how sure its answer is, by its shape and its colour: a full circle for
checked with nothing open, a grey ring with a tick for checked but changed since, a grey ring with a dot for not checked, half a circle
for at work, a dashed ring for no answer, red for an answer with an open mistake or one that stands on something wrong, and
a question mark for what needs the owner. Without an answer nothing is red. A question is as sure as all its answered
experiments, those that its answer names, and what is behind the questions in it or named there. A question or an experiment that rests on one with an open mistake,
however far, is grey and names it (`Project.shaky`), also while a program goes on there, and it is red only if its own answer doesn't hold. What is
marked wrong stops counting when somebody says "Still right". The page has a button for that, with the reason beside it, but not while somebody has to repair something there. A program that somebody stopped has the dashed ring. The page of the project
explains the signs at its end. The words for it are those of `core/stand.blood`, the same as in `hound read`. "Checked"
stands only at an answer that somebody began to read after it was written. A comment says which run it was repaired in and
how that ended. A repair whose run failed counts as a try until somebody has checked the answer again.

**Graph.** A map with a row for each question, the newest on top, and a sign for each experiment from left to right in the order
in which they were opened. All rows have one scale: nobody stands left of one that was opened before, in no row. Above the map
stand the days, and if it covers less than three of them also the time, every three hours. A line leads from an experiment to
each one that builds on it, also to one that its opening sentence (`--own`) names, and a fainter one into another row. It is
dotted if what the experiment builds on was opened later and so stands right of it. The signs beside the title say so then. In its row an experiment stands on the track of what it builds on, or on a new one below if that goes on already, as
in `git log --graph`. Its main ground is from the same question, then the latest. The facts beside an experiment follow the same
rule, `Project.ties`. Of two that name each other the later one builds on the earlier one. A red line passes on a mistake.
A row shows its newest 22 experiments and says how many came earlier. If the map gets too wide, those that build on nothing in
their row use up to three tracks, and then each row shows its newest 12, 6 or 3. An older one is there too if it has an open
mistake, waits for the owner or is at work, if a red line begins or ends at it, or if `?at=` names it. Pointing at a sign, or reaching it with Tab, shows what came out there, and brings out its lines. A
click shows more beside the map, and from there it opens. Where the panel leaves too little room, the questions show only their sign.
Only experiments in the lists are drawn: what builds on a run without an experiment, on a question or on something hidden has no
line for that. Its own page names it, and so does `hound show graph`.

**Plots.** The page of a run or an experiment shows the two most telling numbers, with more than 60 runs only a link to
all of them side by side. There it is one number with more than 100 runs. The others are links. `core/plot.blood` picks
them: never one that doesn't change, and one whose name says nothing only as a curve over steps. Three to nine values that
no step counts aren't drawn either, and what the checks of the project print never is: such a run shows its output first.
A number with one value in each run is a point for each run, over the setting that changes if it is only one, not counting
the seed. Everything else is a line, over the column `step` or `epoch` of its file if all runs have one that tells their
rows apart, else over the rows. A table that a run printed is no line: several columns in the same rows, and none that
counts steps, epochs or time. At most the last 300 runs are drawn, and a line above says how many there are, and which of
them have no such number, a gap of NaN in between, or no points because of too many columns. What failed, is hidden or
doesn't stand is drawn hollow, never left out. An experiment has one colour, the seventh and later ones are grey. The
server draws finished SVG from `points.json`. While somebody looks at a run that goes on, its numbers are read again every
5 s, or less often if reading takes over half a second.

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

A file of the project is never a page of ours. Texts are shown as text, a document (`.md`) is drawn like what an agent
writes and has a link to its lines, pictures get no scripts and an origin of their own, everything else is a download. Links and `..` are followed first, and what lies outside is refused.
