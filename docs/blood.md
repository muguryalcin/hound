# Blood, what we ran into

One line per bug or missing piece, with the version and the way around it. Remove a line when it is fixed.

| Version | What happens | What we do |
|---|---|---|
| 0.0.25 | after `with_timeout` in a function, calling a closure that is a parameter of it is refused as "reading from an uninitialized slot" | `http.hear` has the timeout in a function of its own |
| 0.0.25 | the help that `cli.Command` makes shows only the first line of the comment above an option | long help stands in one long line. `--check` and `--from-sandbox` still lose their second one |
