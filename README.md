# Shipyard

**The coordination hub for the [riverside-pirates](https://github.com/riverside-pirates) GitHub org.**

Shipyard is where Riverside High School CS students find work to do, track progress, and collaborate across all of our projects. Think of it as the dock where every ship gets built, inspected, and launched.

## How It Works

All of our code lives in separate repos across the `riverside-pirates` GitHub org. Shipyard ties them together. You come here to find **bounties** (tasks to work on), then head to the right repo to build your contribution.

```
 +-----------------+     +-------+     +----------+     +-----------+     +---------+
 | Pick a Bounty   |---->| Build |---->| Dry Dock |---->| Sea-      |---->| Ship It |
 | (find an issue) |     |       |     | (PR      |     | Worthy!   |     |         |
 |                 |     |       |     |  review)  |     | (approved)|     |         |
 +-----------------+     +-------+     +----------+     +-----------+     +---------+
```

1. **Pick a Bounty** -- Browse open issues labeled `bounty` to find something that interests you.
2. **Build** -- Fork or branch, write your code, test it, and commit.
3. **Dry Dock** -- Open a Pull Request. Reviewers (classmates and Mr. Byers) check your work.
4. **Sea-Worthy** -- Your PR passes review and meets the checklist below.
5. **Ship It** -- Your code gets merged. Nice work, pirate.

## Pick Your Job

Shipyard is not graded. Join in because something here interests you.

There are four jobs. Try each one once, then stick with the ones you like.

| Job | What you do | Start here |
|-----|-------------|------------|
| **Pitch** | Tell the crew about something confusing or missing. | [Submit an idea](https://github.com/riverside-pirates/shipyard/issues/new?template=improvement-idea.yml) |
| **Fix** | Pick an open bounty and fix it. | [Open bounties](https://github.com/riverside-pirates/shipyard/issues?q=is%3Aissue+is%3Aopen+label%3Abounty+no%3Aassignee) |
| **Review** | Read a crewmate's fix. Leave one thing you checked and one question. | [Fixes waiting for review](https://github.com/pulls?q=is%3Apr+is%3Aopen+draft%3Afalse+review%3Anone+-author%3A%40me+repo%3Ariverside-pirates%2Fshipyard+repo%3Ariverside-pirates%2Fcomputer-science) |
| **Vote** | Open an idea and click 👍 if it matters to you. | [Ideas, most votes first](https://github.com/riverside-pirates/shipyard/issues?q=is%3Aissue+is%3Aopen+label%3Aidea+label%3Aeasy%2Cmedium%2Chard%2Clegendary+-label%3Abounty+sort%3Areactions-%2B1-desc) |

Mr. Byers turns ideas into bounties. The ideas with the most 👍 go first.

New to fixing? Start with [Your First Fix, in the Browser](CONTRIBUTING.md#your-first-fix-in-the-browser). New to reviewing? Read [Review Like an Engineer](skills/review-like-an-engineer.md).

## Steady Pace

- **Nothing here is due.** You never need to stay up late for Shipyard.
- **One bounty at a time.** Finish it or hand it back before you take another.
- **Small is good.** An `easy` bounty should fit in one class period. If yours is growing, say so on the issue and we'll split it.
- **Nobody keeps score.** There are no points and no leaderboard.
- **Handing back is fine.** If a claimed bounty has no pull request after five class days, Mr. Byers checks in with you, and it may go back on the board. No penalty. You can claim it again.

## What Are Bounties?

Bounties are GitHub Issues that describe a piece of work that needs to be done. Each bounty includes:

- **A clear description** of what to build or fix
- **Labels** that tell you the difficulty, the repo it belongs to, and the type of work (bug fix, new feature, documentation, etc.)
- **Acceptance criteria** so you know exactly when you're done

To claim a bounty, comment on the issue saying you'd like to work on it. Mr. Byers or a reviewer will assign it to you. One bounty per person at a time -- finish what you start before grabbing the next one.

## Got an Idea?

Browse the crew's ideas at **[riverside-pirates.github.io/shipyard](https://riverside-pirates.github.io/shipyard/)** and pitch your own with the **Submit an idea** button. A new idea shows up after Mr. Byers reviews it.

How the site works: [docs/idea-incubator.md](docs/idea-incubator.md).

## Our Repos

Shipyard coordinates work across these repositories:

| Repo | What It Is |
|------|-----------|
| [`repac`](https://github.com/riverside-pirates/repac) | Our main application project. |
| [`computer-science`](https://github.com/riverside-pirates/computer-science) | Student guides for Riverside CS courses. |
| *More coming soon* | As we grow, new repos will appear here. |

Each repo has its own setup instructions in its README. Shipyard just helps you find what to work on and tracks progress across all of them.

## Sea-Worthiness Checklist (Quick Reference)

Before your PR can be merged, make sure you can check all of these off:

- [ ] Code runs without errors
- [ ] You tested it yourself and it does what the bounty asked for
- [ ] No leftover debug code (`console.log`, `print("test")`, commented-out junk)
- [ ] Your commit messages are clear and describe what you changed
- [ ] You followed the style and conventions of the repo you're contributing to
- [ ] PR description explains what you did and links to the bounty (issue)

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full checklist and detailed steps.

## Getting Started

1. **Join the org.** Mr. Byers will add you to the `riverside-pirates` GitHub org.
2. **Read [CONTRIBUTING.md](CONTRIBUTING.md).** It walks you through everything step by step.
3. **Find a bounty.** Look for issues labeled `bounty` in this repo or any of the project repos.
4. **Ask questions.** If you're stuck, comment on the issue or ask in class. Nobody expects you to know everything already.

Welcome aboard.
