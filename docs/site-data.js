const STACK = {
 "workflows": [
  {
   "name": "intake",
   "request": "Sort requests from the business, or see which are open",
   "components": [],
   "checks": [
    "rules-applied",
    "escalation-checked",
    "request-recorded"
   ]
  },
  {
   "name": "legal-question",
   "request": "Answer a question of law, or find authority",
   "components": [
    "sg-legalresearch-skill",
    "citecheck"
   ],
   "checks": [
    "authorities-retrieved",
    "quotations-match",
    "treatment-checked",
    "law-as-at-recorded"
   ]
  },
  {
   "name": "contract-review",
   "request": "Review or mark up a contract",
   "components": [
    "playbook-as-code",
    "word-redline"
   ],
   "checks": [
    "source-identified",
    "clauses-read",
    "quotations-match",
    "definitions-and-references",
    "challenge"
   ]
  },
  {
   "name": "nda-triage",
   "request": "Decide how much review an NDA needs",
   "components": [
    "playbook-as-code"
   ],
   "checks": [
    "source-identified",
    "side-confirmed",
    "quotations-match"
   ]
  },
  {
   "name": "drafting",
   "request": "Draft or revise a clause or document",
   "components": [
    "sg-legalresearch-skill",
    "sg-drafting-skill",
    "word-redline"
   ],
   "checks": [
    "authorities-retrieved",
    "draft-check",
    "definitions-and-references",
    "challenge"
   ]
  },
  {
   "name": "version-comparison",
   "request": "Explain what changed between versions, or the effect of an amendment",
   "components": [
    "word-redline",
    "licence-diff",
    "oblig-register"
   ],
   "checks": [
    "source-identified",
    "comparison-run",
    "changes-explained"
   ]
  },
  {
   "name": "obligations",
   "request": "Track duties and dates in a signed contract",
   "components": [
    "oblig-register",
    "sg-deadline"
   ],
   "checks": [
    "source-identified",
    "register-valid",
    "dates-computed",
    "notice-dates-checked"
   ]
  },
  {
   "name": "deadline",
   "request": "Compute a procedural, limitation or notice date",
   "components": [
    "sg-deadline"
   ],
   "checks": [
    "trigger-confirmed",
    "date-computed",
    "rule-verified"
   ]
  },
  {
   "name": "chronology",
   "request": "Establish what happened and when",
   "components": [
    "chronology"
   ],
   "checks": [
    "source-identified",
    "all-sources-read",
    "chronology-valid",
    "conflicts-reported"
   ]
  },
  {
   "name": "filing",
   "request": "Prepare submissions or a bundle for court",
   "components": [
    "citecheck",
    "bundlebuild",
    "sg-deadline"
   ],
   "checks": [
    "citations-verified",
    "bundle-preflight",
    "personal-data-scan",
    "date-computed"
   ]
  },
  {
   "name": "privacy-review",
   "request": "Assess an activity or product against data protection law",
   "components": [
    "sg-pdpa-skill",
    "sg-legalresearch-skill",
    "data-flow-diff"
   ],
   "checks": [
    "facts-confirmed",
    "provisions-retrieved",
    "assessment-check"
   ]
  },
  {
   "name": "employment",
   "request": "Hire, manage, investigate or dismiss staff, or write a staff policy",
   "components": [
    "employment-legal",
    "sg-legalresearch-skill",
    "sg-deadline"
   ],
   "checks": [
    "facts-confirmed",
    "risks-checked",
    "provisions-retrieved",
    "challenge"
   ]
  },
  {
   "name": "corporate",
   "request": "Prepare company resolutions, minutes, closing checklists or annual filings",
   "components": [
    "corporate-legal",
    "sg-legalresearch-skill"
   ],
   "checks": [
    "facts-confirmed",
    "authority-to-approve-checked",
    "provisions-retrieved",
    "draft-check"
   ]
  },
  {
   "name": "ip-review",
   "request": "Compare or clear intellectual property rights",
   "components": [
    "ipatlas",
    "licence-diff",
    "sg-legalresearch-skill"
   ],
   "checks": [
    "facts-confirmed",
    "rights-compared",
    "authorities-retrieved"
   ]
  },
  {
   "name": "premises-review",
   "request": "Check a lease against its plan",
   "components": [
    "lease-plan-check",
    "legal-extraction-skill"
   ],
   "checks": [
    "source-identified",
    "measurements-run",
    "quotations-match"
   ]
  },
  {
   "name": "due-diligence",
   "request": "Review many documents, or compare the same terms across them in a table",
   "components": [
    "tabular-review",
    "legal-extraction-skill",
    "playbook-as-code",
    "oblig-register"
   ],
   "checks": [
    "source-identified",
    "all-sources-read",
    "quotations-match",
    "gaps-reported",
    "challenge"
   ]
  },
  {
   "name": "workflow-build",
   "request": "Turn a repeated legal task into a reusable workflow",
   "components": [
    "legal-eng-workbench",
    "bpmn-workflow-skill"
   ],
   "checks": [
    "process-confirmed",
    "rehearsal-run",
    "release-reviewed"
   ]
  },
  {
   "name": "skill-evaluation",
   "request": "Test whether a legal skill or prompt works",
   "components": [],
   "checks": [
    "answer-key-frozen",
    "baseline-run",
    "outputs-read"
   ]
  }
 ],
 "components": [
  {
   "name": "sg-legalresearch-skill",
   "purpose": "Research Singapore law and verify authorities at the paragraph or provision relied on",
   "access": "public",
   "command": ""
  },
  {
   "name": "ipatlas",
   "purpose": "Compare intellectual property rules across jurisdictions, each fact with its source and verification state",
   "access": "public",
   "command": "ipatlas"
  },
  {
   "name": "legal-extraction-skill",
   "purpose": "Extract fields from documents, each tied to its exact source text",
   "access": "public",
   "command": ""
  },
  {
   "name": "tabular-review",
   "purpose": "Ask the same questions of many documents and produce a spreadsheet with a checked quotation behind every answer",
   "access": "public",
   "command": ""
  },
  {
   "name": "chronology",
   "purpose": "Build, merge and test chronologies with a page or paragraph reference on every entry",
   "access": "public",
   "command": "chronology"
  },
  {
   "name": "playbook-as-code",
   "purpose": "Assess a contract against a negotiation playbook and produce a memo and change set",
   "access": "public",
   "command": "playbook"
  },
  {
   "name": "word-redline",
   "purpose": "Write tracked changes and comments in Word files, and account for every change in the other side's mark-up",
   "access": "public",
   "command": ""
  },
  {
   "name": "sg-pdpa-skill",
   "purpose": "Assess an activity against the PDPA, obligation by obligation",
   "access": "public",
   "command": ""
  },
  {
   "name": "licence-diff",
   "purpose": "Compare intellectual property rights between two licence versions",
   "access": "public",
   "command": "licence-diff"
  },
  {
   "name": "data-flow-diff",
   "purpose": "Detect privacy-relevant changes between two processing manifests",
   "access": "public",
   "command": "data-flow-diff"
  },
  {
   "name": "lease-plan-check",
   "purpose": "Reconcile lease claims with calibrated premises geometry",
   "access": "public",
   "command": "lease-plan-check"
  },
  {
   "name": "sg-drafting-skill",
   "purpose": "Draft a clause and drafting note from checked research only",
   "access": "public",
   "command": ""
  },
  {
   "name": "citecheck",
   "purpose": "Extract every citation, confirm it exists and test the proposition it is cited for",
   "access": "public",
   "command": "citecheck"
  },
  {
   "name": "sg-deadline",
   "purpose": "Compute Singapore procedural, limitation and deemed-receipt dates with a derivation",
   "access": "public",
   "command": "sg-deadline"
  },
  {
   "name": "oblig-register",
   "purpose": "Turn an executed contract into a dated obligations register and calendar",
   "access": "public",
   "command": "obligreg"
  },
  {
   "name": "bundlebuild",
   "purpose": "Assemble, paginate and index court bundles",
   "access": "public",
   "command": "bundlebuild"
  },
  {
   "name": "bpmn-workflow-skill",
   "purpose": "Model a process as an editable BPMN diagram",
   "access": "public",
   "command": ""
  },
  {
   "name": "legal-eng-workbench",
   "purpose": "Turn a described process into a rehearsed, reviewed and released skill",
   "access": "public",
   "command": "legal-workbench"
  },
  {
   "name": "employment-legal",
   "purpose": "Review dismissals, offers, contractors, staff policies and investigations. Published by Anthropic",
   "access": "public",
   "command": ""
  },
  {
   "name": "corporate-legal",
   "purpose": "Draft board resolutions, minutes, closing checklists and entity calendars. Published by Anthropic",
   "access": "public",
   "command": ""
  }
 ],
 "skills": [
  {
   "name": "frame-request",
   "use": "Turn a rough request into a precise legal instruction"
  },
  {
   "name": "matter",
   "use": "Run legal work from instruction to hand-over"
  },
  {
   "name": "challenge",
   "use": "Test finished work by trying to prove it wrong"
  },
  {
   "name": "alternatives",
   "use": "Compare different structures, arguments or strategies"
  },
  {
   "name": "document-set",
   "use": "Divide a large collection between reviewers with full coverage"
  },
  {
   "name": "knock-on",
   "use": "Trace what a change affects elsewhere"
  },
  {
   "name": "trace-position",
   "use": "Explain from the record why wording is as it is"
  },
  {
   "name": "matter-plan",
   "use": "Design a method for work no workflow covers"
  },
  {
   "name": "visual-brief",
   "use": "Show a finished analysis as a page with issues, comparison tables, decision diagrams and timelines"
  },
  {
   "name": "plain-language",
   "use": "Clarify writing without changing its legal effect"
  },
  {
   "name": "lessons",
   "use": "Review the whole chat for corrections and preferences, and save the ones you approve"
  },
  {
   "name": "stack-guide",
   "use": "Choose a skill or fix the setup"
  }
 ],
 "walkthroughs": {
  "contract": [
   {
    "title": "You give the instruction",
    "body": "The contract, the side you act for, and your negotiation playbook of preferred and fallback positions."
   },
   {
    "title": "Is this the right document?",
    "body": "If the file is missing or unreadable, the work stops and asks. Text hidden on the page is reported to you."
   },
   {
    "title": "Each clause meets your playbook",
    "body": "Every position is rated against your preferred and fallback terms, with the exact words quoted."
   },
   {
    "title": "Quotations and references are checked",
    "body": "Each quotation is compared with the contract. Definitions and cross-references are read for gaps."
   },
   {
    "title": "A separate reviewer tests the result",
    "body": "It argues the other side's reading and looks for what was missed."
   },
   {
    "title": "You decide",
    "body": "Accept, correct or reject each point. The original stays untouched."
   },
   {
    "title": "Agreed changes, then duties",
    "body": "Changes go into a copy of the Word file as tracked changes. After signature, duties and dates go into a register."
   }
  ],
  "routing": [
   {
    "title": "First: is the request clear?",
    "body": "Somnoire looks for the governing law, your side and the key facts."
   },
   {
    "title": "If not, it asks",
    "body": "It asks only when a missing fact would change the work. Otherwise it states its assumption and carries on."
   },
   {
    "title": "Next: which workflow fits?",
    "body": "A workflow you wrote yourself is used first."
   },
   {
    "title": "Otherwise, a built-in one",
    "body": "There are 18, from contract review and NDA triage to employment, company approvals and due diligence."
   },
   {
    "title": "Nothing fits?",
    "body": "It proposes a method for the matter and agrees it with you before starting."
   },
   {
    "title": "The steps are carried out",
    "body": "Whichever route was taken, specialist skills do each step and record the checks."
   },
   {
    "title": "A failed or missing check blocks hand-over",
    "body": "So does a file that changed after it was checked. A check left undone is allowed, but you are told."
   },
   {
    "title": "Then it comes to you",
    "body": "You approve, correct or stop."
   }
  ],
  "stack": [
   {
    "title": "You ask in your own words",
    "body": "A rough request is enough. Somnoire finds the jurisdiction and replaces foreign or vague terms with the right legal ones."
   },
   {
    "title": "It chooses one route",
    "body": "The precise instruction is matched to one workflow, such as contract review or a filing."
   },
   {
    "title": "Sources come before opinions",
    "body": "Law, clauses and events are opened and quoted. The analysis relies only on what was found."
   },
   {
    "title": "The work is checked and recorded",
    "body": "A tool computes dates and citations are verified. Each check is tied to the exact version of the file."
   },
   {
    "title": "Then it is challenged",
    "body": "The result is attacked as the other side would attack it."
   },
   {
    "title": "You decide",
    "body": "Nothing is sent, filed, signed or conceded without you. You also see what was not checked."
   }
  ]
 }
};
