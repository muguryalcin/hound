# hound

hound keeps track of your experiments, so that you and your coding agents can ask what was tried, what
came out, and what you wanted.

Agents open a thread for every experiment and start their programs through hound. It keeps your words, what
the agent understood and decided, the exact code, everything that was printed, and what came of it.
If something turns out wrong, hound shows everything that stands on it.

It runs on your Mac or Linux machine, starts no agents and sends nothing anywhere.

**Not usable yet.** The first parts are being built.

## Building it

You need [Blood](https://github.com/anomalyco/blood) 0.0.25 and Clang 16 or newer.

```
./check          tests everything and builds build/hound
```

[How it works](docs/how-it-works.md) · [Working on it](AGENTS.md)
