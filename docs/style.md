# How our code reads

Read this before you write code here. The first eight rules prevent what went wrong most often. The other four keep a file
readable for somebody who sees it for the first time. What a program can judge stands in `./check`.

## Decide

1. **Ask the function in `core/` that decides it already, and change a rule only there.** `p.checked_since`: does the end of
   a reading count as a check? `p.is_no_check`: a mark "checked"? `p.settled`: is a comment done? `p.waits_for`: whose turn
   is it? `p.fell_in`: did the repair fail, or does it still run? `p.holding`: which rules and limits hold? A second answer
   forgets the exceptions of the first. If you need another one that is nearly the same, both comments say how they differ.
2. **Decide on the entry or an enum, and make the words last.** `p.ended_well(run)`, not `row.end.starts_with("ok")`.
   Else a better wording changes what hound does.
3. **Give "not known", "missing" and "only a guess" a case of their own in the type.** Never 0, an empty text or an empty
   list that can also be real. The next reader takes it for the truth.
4. **Name the moment that you compare: began, ended, arrived or was read.** Others work in between. `p.arrived` shows how.
5. **Try a condition on what else can be there: still running, taken back, hidden, by the owner, by a helper, and two of
   everything.** `[0]`, `find` and "the last one" need a reason.
6. **Check texts from outside once, where they come in, and take no meaning out of free text.** Compare whole words or parsed
   values. `./checkpoints` counted as `./check`, and a list of words fails at the next sentence.
7. **Leave out what doesn't belong, then sort, then cut, and say beside the cut how many are missing.** Else a part looks
   like all of it.
8. **Point at a thing by its id, never by its place in a list or on the page.** Agents write while the owner looks, so the
   second one is soon another one. In `page/script.blood` and in tests too: take `r14` from what hound answered.

## Write

9. **One line, one step.** If a condition has more than three parts, leave early with `continue` or `return`, or name the
   parts with `let`. Joined lines are not less code, and their diff doesn't show what changed.
10. **Give the parts of a result names.** Three values, or two of the same type, are a struct. Take any other pair apart where
    it arrives: `for (chain, turn) in p.comments(id)`, not `c.0` and `c.1`.
11. **Make a choice an enum, and name every case of our own enums in a `match`.** Then `blood check` finds each place that a
    new case needs. `_ =>` hides it, and nobody can read the `true` in `s.held(p, id, true)`.
12. **Begin the name of a function that writes with a verb, like `keep_heard`.** Nouns, `is_` and `has_` only read, because a
    call doesn't show `mut`. Search all packages for a name before you take it: one word means one thing.
