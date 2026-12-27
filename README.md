# Somnoire

A legal engineering stack for coding agents. It turns a rough request into a precise legal instruction, chooses a method, calls specialist skills in the right order, records what was checked, and stops where a lawyer must decide.

[![Watch the 60 second video](docs/tour.jpg)](https://kevanwee.github.io/somnoire/tour.mp4)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/stack-dark.svg">
  <img alt="Animated walkthrough from a request to the lawyer's decision" src="docs/diagrams/stack-light.svg">
</picture>

### How a request is routed

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/routing-dark.svg">
  <img alt="Animated walkthrough of how a workflow is chosen and what stops the work" src="docs/diagrams/routing-light.svg">
</picture>

## Use it

Start with one of these:

- **`frame-request`** rewrites a rough request. It identifies the jurisdiction, corrects the legal terms and adds the sources and checks the work needs.
- **`matter`** runs work with several steps. It chooses one of sixteen workflows and uses the other skills as needed.

```text
/somnoire:frame-request ex staff took our client list and joined a competitor. can we sue and get discovery? singapore
```

```text
/somnoire:matter Review the attached services agreement for us as customer against our SaaS playbook. Singapore law. We sign on Friday.
```

Type the command. A plain request such as "review this contract" does not reliably start `matter`, because a specialist skill may answer first.

## Install

| Host | Install | Tested |
|---|---|---|
| Claude Code | `/plugin marketplace add kevanwee/somnoire`<br>`/plugin install somnoire@somnoire` | Installed and used on synthetic matters |
| OpenAI Codex | `codex plugin marketplace add kevanwee/somnoire`<br>`codex plugin add somnoire@somnoire` | Installed, and the skills used on synthetic matters |
| GitHub Copilot CLI | `copilot plugin marketplace add kevanwee/somnoire`<br>`copilot plugin install somnoire@somnoire` | Installed only |
| Cursor and others | `npx skills add kevanwee/somnoire` | Installed only |

The commands in this README are for Claude Code. In Codex, type `$` and choose the skill instead of `/somnoire:`. OpenAI's documentation says that the ChatGPT desktop app uses the same plugins as Codex. We have not tested that. See the [test results](docs/test-results.md) for what worked and what did not.

The same marketplace lists sixteen component plugins at fixed commits. Install the ones your work needs. They install in Claude Code and Codex, but not in Copilot, which needs a manifest that their repositories do not have. Several also need a command installed with pip. To see what a workflow uses and what is missing:

```sh
python skills/matter/scripts/matter.py tools contract-review
```

The scripts need Python 3.11 or later and no other packages. Component commands have their own requirements.

## Skills

| Skill | Use it to |
|---|---|
| `frame-request` | Turn a rough request into a precise legal instruction |
| `matter` | Run legal work from instruction to hand-over |
| `challenge` | Test finished work by trying to prove it wrong |
| `alternatives` | Compare different structures, arguments or strategies |
| `document-set` | Divide a large collection between reviewers with full coverage |
| `knock-on` | Trace what a change affects elsewhere |
| `trace-position` | Explain from the record why wording is as it is |
| `matter-plan` | Design a method for work no workflow covers |
| `visual-brief` | Show a finished analysis as a page with issues, comparison tables, decision diagrams and timelines |
| `plain-language` | Clarify writing without changing its legal effect |
| `lessons` | Review the whole chat for corrections and preferences, and save the ones you approve |
| `stack-guide` | Choose a skill or fix the setup |

## Your own workflows and house style

Save your own workflows as Markdown files in `~/.somnoire/workflows/`. `matter` looks there first. Ask it to "save this as my own workflow", or write the file yourself using [this format](skills/matter/references/own-workflows.md).

`lessons` saves approved writing preferences in `~/.somnoire/house-style.md`, which `matter` reads at the start of each task. Client names and facts are kept out of both.

## Incoming requests

```text
/somnoire:matter Sort the requests in inbox.md. We are the in-house legal team, Singapore.
```

Paste the messages or name a file. `matter` uses [your intake rules](skills/matter/references/intake-rules.md) to choose the type, owner and route, drafts the questions to send back, and keeps a register of what is open. Save your own copy of the rules as `~/.somnoire/intake-rules.md`.

It works when you run it. It does not watch a mailbox or chat channel, and it sends nothing.

## Controls

- **Evidence.** Findings carry exact quotations. Law carries an authority that was opened.
- **Record.** `matter.py` stores the hash of each source and checked document. If a file changes, its earlier checks no longer count.
- **Authority.** Sending, filing, signing and conceding wait for a lawyer.
- **Disclosure.** Skipped checks appear in the hand-over.

`matter.py ready` shows that the required checks were recorded and are current. It does not show that the legal work is correct. Every result is a draft for a qualified lawyer, not legal advice.

## Documentation

- [Website](https://kevanwee.github.io/somnoire/) and [visual guide](https://kevanwee.github.io/somnoire/guide.html): animated routes, diagrams and searchable tables
- [Design](docs/design.md): how the parts fit and why
- [Component map](docs/component-map.md): the specialist skills, where each fits, overlaps and gaps
- [Test results](docs/test-results.md): what was tested, what failed and what remains untested

## Development

```sh
python -m pip install -r requirements-dev.txt
python -m tools.check
```

## Licence

[MIT](LICENSE). Component plugins have their own licences.

Music in the video: Sascha Ende, [ende.app](https://ende.app) (CC BY 4.0).
