# Design

## Purpose

Specialist legal skills are strong at one task each. Work usually needs several, in order, with a check between them. Somnoire supplies the order, the checks and the points where a person decides. It contains no substantive legal rules apart from a sourced terminology list.

## Parts

| Part | Role |
|---|---|
| `frame-request` | Makes the instruction precise: jurisdiction, terms, questions, sources |
| `matter` | Chooses a workflow and applies the authority limits |
| Workflows | List the steps, skills, required checks and reply for each kind of work |
| Principles | Settle choices the workflows leave open |
| Supporting skills | Provide methods that many workflows share, such as challenge and knock-on |
| Component skills | Do the specialist work. They live in their own repositories at fixed commits |
| Matter record | Shows which checks were done, on which version of which file |

## A contract through the stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="diagrams/contract-dark.svg">
  <img alt="Animated walkthrough of a contract review" src="diagrams/contract-light.svg">
</picture>

## Decisions

**Work proceeds until it would have an effect.** Reading and drafting can be undone, so they do not wait for approval. Sending, filing, signing and conceding cannot, so they do.

**A finding needs a source, not agreement.** Several reviewers can repeat the same mistake. A quotation, an opened authority or a tool result is what counts.

**Checks belong to a version.** The common failure is a correct check on an earlier draft. The record stores a hash of the checked file and rejects the check if the file changes.

**A skipped check is allowed and disclosed.** Forcing a pass would encourage false entries. `not-checked` does not block hand-over, but it must appear in the reply.

**Terms are checked by script.** In testing, the written instruction to use local terms and avoid remembered authorities was not enough. `check_instruction.py` now rejects both.

**Matter content stays with the current provider.** Independent reviewers use the same provider unless the user approves another.

**A user's own files stay outside the plugin.** Workflows and house style live in `~/.somnoire/`, so an update cannot erase them. The required checks are copied into the matter record when it opens. Editing a workflow during a matter cannot remove a check that failed.

**A visual page is built by a script, not written by the agent.** `build_brief.py` refuses a quotation that is not in its source, marks changed words itself and escapes all document text. The page has no scripts and loads nothing from outside, so it can hold client material. See the [synthetic example](examples/tenancy/brief.json).

**A request is closed by a named lawyer.** `intake.py` refuses to mark a request done without one. It also refuses a due date without the words that set it, and an escalation without its reason, because in testing the agent invented dates and left reasons out. Each change adds a line, so earlier entries remain.

**The chat review opens one chat.** `lessons` reads the current session by its exact ID. It does not search other chats, because they may belong to other clients.

**Word files are read by script.** Text can be hidden by formatting, colour or size, and an agent that extracts the text itself does not notice. `matter.py source` and `matter.py text` warn about it. `docx_text.py` is the reader the component skills use, with types added. A correction to one goes to all.

**Commands are a separate plugin.** `command-line/` puts the component commands on the path in Claude Code and installs each one on first use. It is not part of the main plugin because claude.ai and Cowork refuse a plugin that has a `bin/` folder.

**Components are referenced, not copied.** Each keeps its own tests and releases. A test confirms that the marketplace and the component list use the same commits.

## Relationship to the workflow tools

Use Somnoire for interactive work that varies. Use `legal-eng-workbench` when a process repeats and should become a released, versioned skill with enforced approvals. `workflow-build` moves work from the first to the second.

## Limits

- The record accepts what the agent enters. It proves that a file exists and is unchanged, not that a check was done well.
- Reviewer names and approvals are not authenticated.
- Component coverage is strongest for Singapore. Other jurisdictions depend on sources available in the session.
