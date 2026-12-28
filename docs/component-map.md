# Component map

Reviewed on 28 December 2026. Commits are in [components.json](../skills/matter/references/components.json).

## How the components connect

| Stage | Component | What it passes on |
|---|---|---|
| Know the law | `sg-legalresearch-skill` | Authorities with exact passages, for drafting, privacy and filing |
| | `ipatlas` | Rules by country, with verification state |
| Read the documents | `legal-extraction-skill` | Values tied to exact text |
| | `tabular-review` | A spreadsheet of answers, each with its quotation and clause |
| | `chronology` | Dated events with page or paragraph references |
| Analyse | `playbook-as-code` | Assessment, memo and change set |
| | `sg-pdpa-skill` | Findings by obligation |
| | `licence-diff`, `data-flow-diff`, `lease-plan-check` | Differences with evidence and a review page |
| Draft | `sg-drafting-skill` | A clause and note built only from the research supplied |
| | `word-redline` | A Word copy with tracked changes and comments, and a full account of the mark-up that comes back |
| Check | `citecheck` | Existence and support of every citation |
| Employ and approve | `employment-legal`, `corporate-legal` | Reviews of dismissals, offers and policies; resolutions, minutes and closing checklists. Published by Anthropic |
| Compute | `sg-deadline` | A date with its rule and derivation |
| | `oblig-register` | Duties, dates and a calendar. Uses `sg-deadline` for business days |
| Assemble | `bundlebuild` | A paginated bundle, and an authorities list that `citecheck` can read |
| Make repeatable | `bpmn-workflow-skill`, `legal-eng-workbench` | Process model, released workflow |

Four connections already work through files: research into drafting, the `playbook-as-code` change set into `word-redline`, `bundlebuild` into `citecheck`, and `sg-deadline` into `oblig-register`. The rest are handled by the workflows.

## Overlaps

| Skills | Which to use |
|---|---|
| `tabular-review`, `source-span-extraction` | A table for people to read, or data for another program |
| `tabular-review`, `document-set` | `document-set` plans who reads what in a large collection. `tabular-review` records and checks the answers |
| `tabular-review` here and in `corporate-legal` | This one. It needs no setup and finds every quotation by script |
| `playbook-review`, `tabular-review` | One contract against your positions, or many contracts against the same questions |

## Gaps

1. **Some document checks have no tool.** Definitions, cross-references and personal data are checked by reading. Versions without tracked changes are compared as plain text.
2. **No component covers** privilege review, conflicts checks, signature packs, or research outside Singapore.

## Not included

| Repositories | Reason |
|---|---|
| `legal-engineering-workspace`, `legal-processmodelling-meta-skill` | A full workflow platform. `legal-eng-workbench` is the route to it |
| `sg-legal-corpus` | Early stage. Several of its tools report that they are not available |
| `sal-citation-generator`, `sightstone`, `copycat` | Applications for people, with no agent interface |
| `scrum-skill`, `human-led-scrum-skill` | Written for software teams. They continue without waiting for a person, which conflicts with the points where a lawyer decides |
| `legal-bom`, `sg-law-eval`, `legal-engineering-defined`, `seofon` | Research and reference |
| `sgstatutescraper`, `elitiscraper`, `pdpcscraper`, `hansardscraper`, `codeoflaw` | Data collection, replaced by `sg-legal-corpus` |
