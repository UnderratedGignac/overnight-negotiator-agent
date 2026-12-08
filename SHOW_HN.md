# Hacker News (`Show HN`) Draft

Submit at: https://news.ycombinator.com/submit (once this folder is pushed to a public GitHub repo)

**Title:**
```text
Show HN: Overnight AI browser agent that searches, verifies, and negotiates (human-only pay)
```

**URL:**
`<your-public-github-repo-url>`

**First comment (post immediately after submitting):**
```text
Hey HN — I set this up to see how far an overnight browser agent could actually get on real local marketplaces (Facebook Marketplace and OLX) without doing anything reckless.

The core constraint was simple: the agent can search, ask a fixed spec-verification checklist (battery health, dents, charger, RAM/SSD), haggle within a strict $300 ceiling, and schedule its own morning follow-up when sellers go offline—but it has zero payment access. Every deal is cash on inspection, so the morning output is just a Buy/Skip shortlist.

Two surprises from the 6-7 Dec run:
1. Giving it an explicit "wait if nothing is good" rule mattered more than the prompt itself—otherwise agents try to satisfy the goal by lowering standards.
2. Enforcing the spec checklist before pricing caught a "Sony camera" that was actually a 2010 Canon and a "never used" laptop that was dented and missing an SSD.

Happy to answer questions on the workflow, guardrails, or where browser agents still break down.
```
