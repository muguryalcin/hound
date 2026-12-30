# Blood, what we ran into

One line per bug or missing piece, with the version and the way around it. Remove a line when it is fixed.

| Version | What happens | What we do |
|---|---|---|
| 0.0.28 | after `with_timeout` in a function, calling a closure that is a parameter of it is refused as "reading from an uninitialized slot" | `http.hear` has the timeout in a function of its own |
| 0.0.28 | the help that `cli.Command` makes shows only the first line of the comment above an option | long help stands in one long line. `./check` refuses a second one in `core/command.blood` |
| 0.0.28 | a closure in a closure is refused as "arguments alias one another" if both look at the same list and it is a local one. 0.0.25 took it | the outer one is a list comprehension, or the list is a parameter |
| 0.0.26 | `std.hash.wyhash` gives other numbers than in 0.0.25 | what stays on disk is hashed with `xxh64` or `blake3` |
