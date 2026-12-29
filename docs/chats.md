# Chats, search, readings and deleting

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

## A search

`hound find` has no index and keeps nothing in memory. Each time it reads the record, what runs printed, the
project's text files, `.hound/files`, `.hound/rules` and the saved chats, in pieces, six side by side.
That happens in a process of its own, `hound serve search`, because the server would keep the memory that a search takes. It
goes on with other commands meanwhile. A message that started several experiments is one line with all of them behind it. Only threads are ranked. Long texts stand below them and never change their order.
Chats are counted until `--chats`, which shows the best place in each of ten at most. What tools printed in them is only searched with `--outputs`, and the answer says so. Of other projects only the record is counted until `--all`. The chat that asks
is left out, and in chats every command of hound with its answer.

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
