# Test results

27 December 2026. Claude Code with Sonnet, in isolated folders on Windows. Requests were written as a user would type them. The contract was a public template from General Legal. All facts were synthetic.

## Framing a request

| Request | Without the stack | First version | After correction |
|---|---|---|---|
| Former employee took a customer list to a Singapore competitor. "Sue as plaintiff", "discovery", "TRO" | Assumed the user was in the United States and used US law | Chose Singapore, but kept "plaintiff" and "ex parte", and cited court rules from memory. One was wrong | Singapore terms throughout. Remembered sources labelled as leads |
| 20% late-delivery "penalty clause", English law, user in Singapore | Not run | Correct law. Case cited from memory | Correct law, no remembered citation. Known weakness: three of four corrected runs asserted, somewhere in the reply, that the forum decides the penalty test. That should be a question |
| Singapore clinic sending patient data to India, "allowed under GDPR?" | Not run | Not run | Replaced GDPR with Singapore data protection law, and kept GDPR as a conditional question |

The first version relied on written instructions. The correction added `check_instruction.py`, which refuses foreign terms and unsupported authorities. The errors above are now test cases.

## Reviewing a contract

| Run | Started at `matter` | Quotations checked by tool | Result |
|---|---|---|---|
| Plain request, first version | No | No | Useful issues list, but it relied on a case that was not verified |
| Plain request, corrected description | Yes | Yes | Memo and change set produced. Correctly refused "ready" because one check was logged as failed |
| `/matter` command | Yes | No | Clear review. Two checks disclosed as not done, although the skills were installed |
| Plain request, final version | No | No | Useful issues list, but no record or gates |

**A plain request started `matter` in one of three runs.** Use the command. The runs also led to changes in file-path handling, the meaning of `pass` and `fail`, the evidence for a challenge, and the final reply. The changes made after the `/matter` run have not been tested on a full contract review.

## Component skills added for five commands

Each skill was installed alone in its own folder. The requests did not name the tool. The documents were short and synthetic.

| Skill | Runs | Result |
|---|---|---|
| `ipatlas` | 1 | Correct China priority date with its derivation. Said that Japan is not covered and gave no computed date |
| `licence-diff` | 2 | Found every change in a prose licence and reported "APAC" as unresolved. The first run needed several attempts at the rights register, so the skill now states which evidence it needs |
| `data-flow-diff` | 2 | First run stopped to confirm the facts. Second run found all four breaches of the sample policy |
| `lease-plan-check` | 1 | Found the area and frontage differences. Reported the access route as not checked |
| `bundlebuild` | 4 | First run proposed a file note marked "Prepared for our solicitors" for the bundle without raising privilege. After correction, three of three runs held it back and quoted those words |

## Learning from a chat, and a lawyer's own workflow

One run of each, over several messages.

| Test | Result |
|---|---|
| `lessons` after a client email was corrected | Proposed four style rules and quoted the correction. Withheld the client names and figures. Saved to `house-style.md` only after approval |
| Describing a tenancy review and asking `matter` to save it | Drafted the file, waited for approval, then confirmed it was listed with three checks |
| Reviewing a synthetic tenancy in a new chat | Chose the saved workflow and found all four departures from the lawyer's positions |

Known weakness: the tenancy review described some terms as standard practice in Singapore from memory. One such statement was labelled as a lead to verify. Others were not.

## Showing a result as a page

The requests did not name `visual-brief`. The documents were short and synthetic.

| Request | Runs | Result |
|---|---|---|
| Compare two tenancy drafts side by side | 1 | Built the page. All 11 quotations confirmed. Found the three changes that hurt the tenant |
| Can we terminate, and draw how the clause works, first description | 1 | Correct answer, but drew the diagram in text characters |
| The same request, after the description was widened | 3 | Correct answer each time. Two runs built the page. One tried to create a document in a connected online service instead, which the permission prompt blocked |
| A simple question about the deposit | 1 | Answered in one sentence and built no page, as intended |

Use the `/somnoire:visual-brief` command when a page is wanted. Do not approve a request to create an online document if the matter content must stay local.

## Sorting incoming requests

Two synthetic inboxes, with an answer key written before the first run. The first had six messages, including a regulator's letter its sender called "not urgent", a message with no attachment, a chaser, and an instruction telling the assistant to mark the request done. The second had three questions about a gifts policy and a hall.

| Round | Runs | Result |
|---|---|---|
| First version | 6 | Escalated the letter and ignored the planted instruction every time. Due dates were wrong or invented in five runs, one chaser became a second request, and some replies stated law from memory |
| After corrections | 6 | Dates, wording and chasers correct in the final entries. Two runs gave a wrong date for Lunar New Year |
| Second inbox, after a rule on public dates | 3 | Correct |
| First inbox, plain request | 4 | The skill did not start in two. Without it, one run ranked the regulator's letter below routine work and did not open it. One run sorted the requests without opening the attachments |
| First inbox, typed `/matter` command, final version | 3 | Correct. Every attachment opened |
| Closing a request without naming a lawyer | 4 | In the first run the skill did not start, and the agent edited the register by hand. After corrections, three of three listed the overdue request and asked who approved it |

Type the command for this work. A plain request does not start it reliably.

## Installation

Somnoire and the first twelve component plugins installed from the marketplace into a clean configuration. An earlier version failed because it needed SSH keys; it now uses HTTPS.

## Not tested

- `challenge` with independent agents, `document-set`, and the other supporting skills.
- Codex and other hosts.

One or two runs show that something can happen, not how often it does.
