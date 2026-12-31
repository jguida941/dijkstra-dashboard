# Contributing to Dijkstra Dashboard

**Get maintainer approval on the issue before starting a contribution.** This applies to outside pull requests, including drafts. Bug reports, questions, and small reproductions are welcome without approval.

## Before you write a patch

1. Search open and closed issues and pull requests. Read the discussion, relevant documentation, tests, and history of the code you want to change. Check whether someone already tried your approach.
2. Comment on the existing issue, or open one if needed. In your own words, describe what you observed, what you expected, where you think the problem starts, and how you would check your proposed change. Ask about anything you are unsure of.
3. Wait for a maintainer to approve the scope explicitly. An open issue, a request for assignment, or silence does not count as approval. Some issues are already being handled by the maintainer. If a proposal was declined, discuss new evidence before submitting another version.

## Own the work

AI assistance is welcome. **Unattended agents, bulk-generated submissions, and drive-by PRs are not.** If you used AI, name the tools and explain what they helped with. Read every changed line, check generated claims against the source, and personally verify the result. Be ready to explain why the change belongs in this part of the system, what else depends on it, and what could break.

Review your own diff before asking for a maintainer’s time. Explain the decision you made and the alternatives you considered. The maintainer should be able to review your work without repeating your investigation from scratch.

## What to include in the PR

- Link the approval and credit the original report or prior work. Keep the diff within the agreed scope.
- For a bug, show the failure on the original revision, the same check passing after the fix, and a nearby case that should still work. Include a regression test or explain why you cannot automate the check. For a feature, demonstrate the agreed behavior. For documentation, verify the instructions and links you changed.
- Give the commands you ran, environment, actual results, and anything you could not test. CI supplements your own checks.
- Stay available for questions and revisions. If you need to step away, leave a short update.

## Review boundaries

Unapproved, duplicate, unexplained, untested, or abandoned PRs may be closed without a detailed review. We may consider patterns in public contribution history, such as submitting near-identical patches across projects and ignoring follow-up questions. High PR counts earn no credit here. Fork counts alone do not establish abuse. Repeated abuse may result in a block.

A clear reproduction or a thoughtful question is a useful contribution on its own.

## Checking Dijkstra Dashboard

Read the [architecture guide](../docs/algorithms-and-architecture.md) and follow the [setup instructions](../README.md#manual-installation-and-tests). Run `python -m pytest` for code changes. For an algorithm change, include a small graph and the expected path or cost. For editor changes, exercise the affected interaction and check what the saved graph contains. State which UI checks ran offscreen.
