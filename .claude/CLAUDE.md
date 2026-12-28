# CLAUDE.md

House rules for this workspace, from [kw-coding-conventions](https://github.com/kevanwee/kw-coding-conventions). They favour care over speed; scale them down for trivial tasks.

## 1. Settle the problem first

- Write down what you are assuming. When a request can be read in more than one way, lay out the readings and ask.
- Object when a simpler route would do, and name it.
- When a missing requirement or an upstream constraint blocks a clean solution, stop and report the blocker. A hack with an explanation is still a hack.

## 2. Small code that explains itself

- Build what was asked and nothing more: no speculative features, no abstraction with one caller, no unrequested options, no handling for states that cannot occur.
- No comments and no docstrings, including `TODO`, `FIXME` and `HACK`. Names of functions, variables and types carry the meaning.
- Put a reason that a name cannot carry where a tool or reader will meet it:
  - in tests: the test name, a case `id`, or the assertion message;
  - design decisions: `docs/`;
  - everything else: the reply to the user.
- Three exceptions:
  - a tool directive (`noqa`, `type: ignore`, `@ts-expect-error`, `eslint-disable-next-line`) that names its rule where the tool allows it, followed by an issue link or `constraint: <what forces it>`;
  - a licence or compliance header at the top of a file;
  - documentation of a public interface that a tool publishes to users, such as an SDK reference or OpenAPI descriptions. It says what callers need, never how the code works.

## 3. Narrow changes, at the root cause

- Every changed line serves the request. Follow the file's existing style, clean up what your change orphaned, and report other dead code without removing it.
- Narrow does not mean superficial. Fix the cause, even in another file. Never turn a check green with a sleep, a retry loop, a longer timeout, a cast, a blanket ignore or a swallowed exception.
- The comment ban covers lines you write or change. It does not license rewriting the rest.

## 4. Done means the checks pass

- State a checkable goal before starting. For a bug, that is a failing test. For several steps, write `step -> check` for each.
- `python -m tools.check` must exit 0 before a task is finished. It runs the comment check, Ruff, mypy and pytest. Install its tools with `python -m pip install -r requirements-dev.txt`.
- When the same correction comes up twice, propose a lint rule, compiler flag or test. Do not lengthen this file.

---

# Project: somnoire

A plugin of skills that routes legal work to specialist skills, records the checks and stops where a lawyer must decide. It contains no substantive legal rules apart from a sourced terminology list.

## Layout

- `skills/matter/`: the entry point. `workflows/` holds one file per kind of work and `references/principles.md` settles open choices.
- `skills/matter/references/workflows.json`: the components and required checks for each workflow. `components.json`: each specialist repo with its pinned commit.
- `skills/matter/scripts/matter.py`: the record of sources and checks. `intake.py` is the register of incoming requests.
- `skills/frame-request/`: turns a rough request into a legal instruction. `references/foreign-terms.json` drives `scripts/check_instruction.py`.
- `skills/lessons/scripts/read_chat.py`: prints the current chat for review. It must never open another one.
- `skills/visual-brief/scripts/build_brief.py`: turns a finished analysis into an offline page. It refuses quotations that are not in the source.
- Other folders in `skills/`: methods that several workflows share.
- `.claude-plugin/marketplace.json`: this plugin and the installable components.
- `.claude-plugin/plugin.json` is the manifest for Claude Code. `plugin.json` at the root is the portable one that Copilot and other hosts read. A test keeps their versions the same.
- `command-line/`: the companion plugin that provides the component commands in Claude Code. `python -m tools.build_commands` writes its `bin/` and `commands.json`.
- `docs/`: design, component map, test results and diagrams.

## Changing the stack

- Specialist skills live in their own repos under `kevanwee/`. Fix a fault there, then update the commit here. Do not copy their text into this repo.
- A pinned commit appears in `components.json` and in `marketplace.json`. Change both, then run `python -m tools.build_commands`. Tests compare them.
- A new workflow needs its file, its entry in `workflows.json` and a row in the `matter` skill. Its text must name every required check and end with the hand-over.
- Keep one skill per job. If two skill descriptions could answer the same request, narrow one.
- `docs/index.html` is the landing page, `docs/guide.html` the visual guide and `docs/404.html` the page for bad addresses. GitHub Pages serves `docs/` from `main`. `docs/shapes.js` defines the dot figures and `docs/universe.js` moves between them, one figure for each `data-scene`. `docs/tour.mp4` is the 60 second video, with its poster in `docs/tour.jpg`. After changing a workflow, component, skill table or diagram story, run `python -m tools.build_site`. A test fails if `docs/site-data.js` is out of date.
- Write in plain, professional language.
- "Playbook" means a negotiation playbook of preferred and fallback positions. The steps for a kind of work are a "workflow".
- Each diagram has a `.workflow.json` (the boxes) and a `.story.json` (the animated steps). Edit those, then render with Archify: `finalize workflow` for the `.html`, and `story svg --theme both` for the light and dark `.svg`. Then run `python -m tools.finish_diagrams`. It applies the charcoal and cream palette, plays the story in 10 seconds, then shows the whole diagram with dots following each path. Do not edit the output.

## Testing skills

- The check command tests structure and scripts. It does not test whether a skill works.
- Test live with `claude -p --setting-sources project` in a scratch folder with the skills in `.claude/skills/`. Use plain requests that do not name the skill, so triggering is tested too. Run each at least three times.
- Use real document formats: `kevanwee/legal-templates` (US style, unnumbered headings) and the VIMA model agreements from svca.org.sg (Singapore, Word style-based numbering).
- Compare the result with an answer key written before the run. Read what the agent opened, not only its reply.
- Test installation with `CLAUDE_CONFIG_DIR` set to an empty folder.
- Do not set `PYTHONUTF8`. Lawyers' Windows machines won't have it.
- Record failures as well as passes in `docs/test-results.md`.

## Legal output

- Never invent a citation, clause number or quotation. "Could not verify" is a valid result.
- Add a term to `terminology.md` only after opening an official source, and link it.
- A tool must report what it could not read or check. A silent omission is a bug.
- Label synthetic parties, documents and approvals as synthetic. Never put client documents or a `.matter/` folder in this repo.
- Output is a first pass for a qualified lawyer, not legal advice.
