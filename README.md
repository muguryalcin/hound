# hound

hound keeps track of your experiments, so that you and your coding agents can ask what was tried, what
came out, and what you wanted.

Agents open a thread for every experiment and start their programs through hound. It keeps your words, what
the agent understood and decided, the exact code, everything that was printed, and what came of it.
If something turns out wrong, hound shows everything that stands on it.

It runs on your Mac or Linux machine and starts no agents. It sends nothing anywhere, with one exception:
`hound run --on lab` takes the code to a machine that you name, over ssh.

## Getting it

You need [Blood](https://github.com/anomalyco/blood) 0.0.28 and Clang 16 or newer.

```
./check                             tests everything and builds build/hound
mkdir -p ~/.local/bin
install build/hound ~/.local/bin/   or into another folder of your PATH
```

## Using it

```
cd your-project
hound init      keeps track from now on, and tells your agents how in AGENTS.md
hound open      the page: what needs you, what is new, and how sure each answer is
hound           the same in the terminal
```

Then ask your agent for an experiment. Its programs, decisions and results show up by themselves. hound
reads your chats only if you allow it, with `hound options --chats on`: then it also knows your words.

`hound off` ends it in a project and deletes nothing. What hound knows is in `~/.hound`. The folder `.hound` of
the project has your rules and views, which belong into git, and the files of the experiments, which don't.

[How it works](docs/how-it-works.md) · [Working on it](AGENTS.md)
