# ForkTown · How a town takes shape

**Public beta v0.5.0** · [Italiano](design.it.md) · [Play in English](../README.en.md) · [How to play](play.md#english) · [Contribute](../CONTRIBUTING.md)

The last meadow by the river has room for a garden, a market or a park.
The community can choose just one. If you find yourself wondering “What if we’d picked
the market?”, you can fork the town from that very day and see where a different choice leads.

## A light on the bridge

On the [interactive map of the public village](https://0x0dc.github.io/ForkTown-Live/?lang=en),
Ada welcomes everyone who crosses the bridge. During founding, one lantern lights up per
registered player up to ten, without displaying any names. A ring of stars appears when
eleven or more players sign up. Sign-up checks run about every half hour and may be delayed.
Daylight follows Rome time. Exploring the houses, noticeboard, bell tower or animals leaves
the game unchanged.

## Before the village gets a name

Open **Join the village** in the [English README](../README.en.md). Under the opening
post, click 🎉 or choose 🎉 from the smiley menu. Posting the emoji in a comment won’t sign you up.
Reactions are public. The game saves only the number
of distinct personal accounts that signed up. You can withdraw by removing your reaction
before the first poll opens.

The valley starts with ten simulated residents. Each evening, a new resident arrives
with seven rations and a trade. The farmer comes first, followed by the carpenter,
builder, scout and medic. The fifth arrival brings the population to fifteen.
While the village waits, the game stays on turn zero and the food stores remain untouched.

The first evening check with **at least ten registered players and all five trades**
opens the poll to name the village. From then on, anyone with a personal GitHub account
can vote. Sign-ups and the naming poll take place in separate issues.

## A seed for 2027

On 1 January 2027 the founder opened the first [citizen proposal](play.md#citizen-proposals),
[A seed for 2027](https://github.com/0x0DC/ForkTown-Live/issues/2).
A symbolic seed on the map grows with the village. It sprouts when the scout
arrives and becomes a sapling when the medic arrives. The tree reaches maturity when
the village is founded and the naming poll opens.

A mature tree blooms at the first update on or after **1 January 2028**. A younger tree
waits until it reaches maturity. Updates follow Rome time (`Europe/Rome`). The tree
grows and flowers without using any resources or votes.

## An evening in the valley

Evening checks start at **21:00 Rome time**. During founding or a pause, the game can retry
the previous evening’s check until **just before 06:00**. Repeating a check for the same
evening never adds a second resident. The game never plays through several missed days at once.

Each new public poll stays open for at least **18 hours**. The target close is the first
21:00 that gives players the full voting window. Suppose a poll opens at 03:06 on 29 December.
That leaves just 17 hours and 54 minutes until 21:00 that evening. The poll will therefore
stay open until 21:00 on 30 December, or later if the count is delayed.

The newspaper records the actual time of the count. After the overnight retries,
**Actions → Village health** checks the village’s progress and flags delays with a failed run.
The [guide to running a village](play.md#english) explains how to resume play.

## Design decisions

The tables below distinguish the rules of the beta from plans for the future.
When proposing a change, you can refer to a specific rule by number.

### Identity and simulation

| No. | Topic | Rule or goal |
| --- | --- | --- |
| 01 | Name | The game is called ForkTown. The community votes on the village’s name. |
| 02 | Motivation | Players should be able to see the effects of today’s vote in the days ahead. |
| 03 | Accessibility | Even players who rarely use GitHub should be able to vote in a minute. |
| 04 | Tone | The valley is a welcoming place, with the occasional absurd surprise and some very pushy geese. |
| 05 | Languages | Italian and English speakers share one poll and one result. |
| 06 | Duration | The game has no fixed end date. Every thirty turns, the community takes stock. |
| 07 | Founding | Player sign-ups and residents’ trades are two separate requirements. |
| 08 | Indicators | Population, food, wood, coins and happiness guide decisions. |
| 09 | Responsibilities | The community chooses public works, laws and responses to crises. The simulation handles daily tasks. |
| 10 | Construction | The map highlights the proposed plot before the vote. |
| 11 | Development | Public works and laws shape the village’s future options. |
| 12 | Ruin | Three consecutive food shortages trigger a vote on how to rebuild. The village records remain available. |

### From the vote to the newspaper

| No. | Topic | Rule or goal |
| --- | --- | --- |
| 13 | Schedule | The goal is one vote a day, allowing for the minimum voting window and any delay in the count. |
| 14 | Voting rights | Each personal account gets one vote. Bots are excluded. |
| 15 | Ballot | You can change your reaction until the count. Leaving two or three choices invalidates your ballot. |
| 16 | Options | Each day, the game offers three choices based on conditions in the village. |
| 17 | Ties | Only the options tied for first place enter the draw. The newspaper gives you what you need to verify the result. |
| 18 | Inactivity | The village covers basic needs. After seven consecutive turns without a valid vote, the game pauses until someone casts one. |
| 19 | Information | Players see immediate costs and benefits before voting. Clues hint at future risks. |
| 20 | Surprises | Past choices help shape events. Warning signs give players a chance to see a crisis coming. |
| 21 | Newspaper | Ada and Nilo tell the story of the vote. The figures show what has changed since the previous day. |
| 22 | Recognition | The optional titles of Founder and Cartographer carry no extra voting power. |
| 23 | Mayor | A future version could let players elect a mayor who can propose a public work but has no veto. |
| 24 | Disputes | Whenever moderators void a poll, they explain why in public and call a new vote. |

### The map, the archive and parallel towns

| No. | Topic | Rule or goal |
| --- | --- | --- |
| 25 | Access | Anyone can explore the public map. Players sign up, propose ideas and vote in GitHub issues. |
| 26 | Art | The pixel art map changes colour with the seasons. |
| 27 | Land | The valley has eight building plots and twelve possible projects. |
| 28 | Mobile | The daily question, explanation and voting link appear above the map. |
| 29 | Archive | Each turn preserves the map, story, vote totals and changes in the village’s indicators. |
| 30 | Weekly summary | Every seven turns, the archive sums up what has changed in the village. |
| 31 | First fork | A new community can follow the step-by-step instructions to activate its own town. |
| 32 | Branching point | Players can start from any saved turn, including one before the most recent decision. |
| 33 | Inheritance | A fork inherits the map, resources and history up to the branching point. At turn zero, it keeps existing trades and collects new sign-ups. |
| 34 | Independence | Each town keeps its own saves and chooses which updates to adopt. |
| 35 | Comparison | In a future release, towns could join a public family tree and compare results after an equal number of turns since the split. |
| 36 | Relations | Future plans include optional trade and diplomacy between towns. War is off the table. |

### The beta and how to contribute

| No. | Topic | Rule or goal |
| --- | --- | --- |
| 37 | Public game | The community plays at [0x0DC/ForkTown-Live](https://github.com/0x0DC/ForkTown-Live). |
| 38 | Hosting and costs | GitHub Actions runs the beta. Whether to use a dedicated server and how much to budget remain open questions. |
| 39 | Licences | The code uses the [MIT licence](../LICENSE). Original artwork and text use [CC BY 4.0](../CREDITS.md). |
| 40 | Contributions | Anyone can propose a change. Maintainers review and test each proposal before merging it. |
| 41 | Testing | The local demo simulates seven turns, then compares two towns that branch from the same point. |
| 42 | Documentation | This page records the design decisions. The [rules](play.md#english) explain how to play and run a fork. |

## One meadow, two stories

The [local demo](demo/README.en.md) simulates votes and skips sign-ups, starting with the vote
to name the village. At the end of turn 7, the village has 20 rations, 15 units of wood
and 12 coins. The next day, the community decides what to build.

> “The geese have already taken over the meadow,” says Ada the baker. “Someone tell them we’re voting today.”

| Reaction | Project | Wood required | Immediate benefit |
| --- | --- | ---: | --- |
| 👍 | Garden | 8 | 4 rations |
| ❤️ | Market | 10 | 6 coins |
| 🚀 | Park | 4 | 8 happiness points |

In the first town, the Garden wins with 9 votes to the Market’s 6 and the Park’s 3.
In the second town, forked from the turn 7 save, the Market wins. Six harvests and one flood
later, the two editions of the village newspaper tell different stories.

| Town | Food on turn 8 | Coins on turn 8 | Food on turn 14 | Coins on turn 14 |
| --- | ---: | ---: | ---: | ---: |
| Garden | 24 | 12 | 34 | 12 |
| Market | 20 | 18 | 20 | 30 |

> “The geese,” Ada adds, “stayed in both towns.”

Have an idea for the meadow? [Suggest it in English](play.md#citizen-proposals)
or join the discussion on the Noticeboard. If you also want to build it,
see the [guide to contributing code](../CONTRIBUTING.md).
