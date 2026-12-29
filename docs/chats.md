# Chats, search, readings and deleting

## A chat

Only if the owner switched it on for the project, the server looks once a second at the logs of the agent
programs and turns new lines into numbered steps: typed, told, said, ran, edited, looked, helper, other. A
number never changes. `hound show c5` leaves out calls without any input, `--full` has them, and counts the lines that no reader understands. Only what the owner really
typed counts as their words.

- **Which chats.** Those whose folder is in the project, a copy or a worktree, or in one that the owner added
  (`hound options --chats-from FOLDER`), and their helpers. Each gets its number when hound finds it. A chat from elsewhere
  that types a command here gets a number too, but it is never read, and its `-w` stays a quote.
- **Reading.** Beside the loop, one part of 8 MB after the other, the chat that changed last first. The
  steps are written before the place in the log, so a crash in between repeats a part with the same numbers.
  Databases are asked beside the loop too, with the program `sqlite3`, read only.
- **Words.** `-w` is looked up in the chat that typed the command, then in the one that started it, for up to a
  second, and for `hound new`, `note` and `done` then in what the owner wrote into hound itself ("owner in e4.7"). Words in a block that the owner pasted count only as pasted, and only if the whole second brought no typed ones. If hound
  is still behind then, the command is refused and says so. A message named by its number is pasted if any part of it is. If the words stand in several messages, the command is refused and says what to do.
  One or two words have to be the whole message. If they are only a part of one, the command is refused and asks for more.
  If they stand nowhere, `hound new`, `note` and `done` keep them as words of the agent, "not found in the chat", and nothing counts them as the owner's. A command that needs the owner, such as `limit`, is refused. It
  stays a quote if the chat isn't read or its program doesn't tell who typed. In a helper only what the owner typed
  straight into it counts, and only Claude Code tells that.

- **Which step.** A call is in the log before its command runs. If one call holds the words of the command together, the entries that
  the command writes get `"from":"c5:120"`. A call that has its answer can go on in the background, so it keeps its step, but only if no
  command began after it and no other is open. Otherwise, or if its log isn't read to the end, the step isn't said.
- **Which helper.** Only Claude Code gives its helpers the id of the main chat. A script can type the same words, and a log holds what a
  script typed only once it is over. So while another chat of the family runs something, hound says "or a helper". It also does if no call holds the words together, as with a text in a variable. The
  time alone never counts. One case isn't noticed: a script types the words that another call holds at that moment. In the same chat the
  step is wrong then. In another one the name is, but only if the script goes on in the background after its call had an answer.
- **Who typed it, later.** An answer to "c1 or a helper" always names what was written: `written as e4.7`, `e4 opened in q1`,
  `r5 started for e4`. Once the log of a script holds that line, its step typed the command. One new entry of the kind `typed`
  then gives all that the command wrote its chat and its step, and whose turn it is, news and pages follow. It counts only for an entry
  that is unsure, in the same family, and if the step (in a script: the script) began before the entry. The starter's log comes
  before that of its helpers, because a fork begins with a copy. hound puts `| ` in front of a shown text that looks like such a line.
  An answer that was cut away stays unsure.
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

**A word is found by its beginning,** without `-s`, `-es`, `-ed` or `-ing` if enough of it stays, and by seven letters at most: `searching`
finds "search", and `visu` finds "visual". One that stands there exactly as typed counts more, and words close together in one post
count more than words far apart. Names, settings, numbers and words of one or two letters are only found whole. Whoever types nothing but the name of something, such as `r435` or
`e23.4`, gets it on top, and on the page is taken there.

## A reading

hound starts no agents. One line is enough for whoever goes on, always the same, because what the author says about the work would
change what a reader finds: "Go on with e48: type hound read e48 and do what it says." `hound wait` and `hound done` end with it, and `hound answer` once no comment is left to repair.
`hound read e48` says what is to do now and has what that needs. It is put together once, at the first part that somebody opens, so that no part moves while they read. The order of the parts is free. Part 1 opened again begins anew.

| It stands | Who types it gets |
|---|---|
| not begun, or no result | what was asked and is known, what ran last, the change so far |
| done | a check: what was asked and decided, how to try it, the whole change, the report last |
| comments to repair | a repair: the comments with the code around them, then the same. Whoever worked there only the comments |
| repaired | a second check: each comment with its answer and run, and only what changed since the code that the last check saw. Where hound didn't note that, since the last run before it, else the whole branch, and it says why |

In a copy the change comes from git: against where the branch began, also what isn't committed, without what a merge brought. A file with more than
1,500 changed lines is only named. Of more than 60,000 characters only the first files are shown, those with a comment before the others. The rest is named, with `hound read FILE@PRINT` for each and a git command for what
changed. Both work also for files that were never committed. The record keeps those names until a checker opens every part of the file with `hound read`: so long it says
"16 changed files not opened" instead of "nothing open", and the next check names them again. What somebody opens with another program hound doesn't see. Elsewhere it is what differs between the runs, with what they printed. If your own chat worked on it, a check is
one line to pass on. Every opened part of a check is an entry, so the thread can say how much was opened. It never says that something is fine.
A reading is a check, and a mark `checked` takes a doubt away, only by one rule: hound knows which chat it was, and that chat did no work there before.
It counts for the code that the reading began with, also a mark whose writer hasn't ended theirs but opened every part. A mark without a reading counts from itself.
A reading also needs every part opened. "c1 or a helper" is no check yet, and `--end` says so. Once a log names the chat, the same entries count, or the thread says why not.
hound can't count how many marks each of several unsure helpers left, so the limit of five doesn't hold for them. A chat and its helpers share the parts that hound keeps of an experiment.
Until `--end` whoever checks isn't told the open marks of others, only that there are some. What was declined or repaired it sees, with the reason.

A mark is a note with a kind: `hound note train.py:41 "..." --on e48 --as mistake`. A mistake that begins with "Can wait" is kept as a look. Its form is free. If it has quotes and none of them is at the place, the answer says so. On a line of a file the answer
always says what stands there. A file is taken as the runs of the experiment had it, the latest first, then as it is now. A quote tells which of them is meant. One reader leaves at most five marks on an experiment, and none on work of its own chat, except
`checked`. A helper with a chat of its own may check the work of its main agent, and its marks say whose helper it is.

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
write cuts it off. A file with a line over
8 MB stays plain. `hound tidy` packs everything now, and `code.git` too. A delete waits until a packing is over: both take `.tidy.lock`.

Of a damaged file only what can't be read is left out. `show` counts the missing steps, `find` the missing parts, and `hound tidy`
names the chats and whatever it couldn't pack. Nothing is written over them. If `c5.json` itself can't be read, the files get the
ending `.lost`, the next time `.lost2`, and the log is read again. What was cut off a plain file is filled with lines `[lost]`,
and `c5.jsonl.lost` or `c5.out.lost` keeps where that was. `show`, `find` and `hound tidy` name all of these.

Without hound: unpack the first `words.packed[last]` bytes of `c5.jsonl.zst` with `zstd -dc` and add the first `words.plain` bytes
of `c5.jsonl`. The same with `outs` gives the outputs, and `out.at` and `out.len` of a step are bytes in that text. The last line
with the same `n` counts.
