---
id: KR-001
date: 2026-12-15
component: unlisted
component_version: unknown
kit_files:
  - path: .claude/setup/setup-reference.md
    blob: 03e4a0b9bc6e70726e0b7562b2ce672044bb0b34
  - path: .claude/commands/setup-repo.md
    blob: a2075ceacbaf90a654cb0bcc473cd5dba6f8fba2
source: adk-trial-1
submitted: no
---
## What happened

`.claude/setup/setup-reference.md`, section `## License` (line 60), offers
**CC-BY-4.0** as a license choice. Line 63 then tells the user to add the file via
GitHub's **Add file -> Create new file -> `LICENSE` -> Choose a license template**
and "pick the matching license". GitHub's license template picker has no CC-BY-4.0
entry. The only Creative Commons option it lists is "Creative Commons Zero v1.0
Universal" (CC0). The user chose CC-BY-4.0, followed the instructions, and could not
find a matching license. CC0 is easy to mistake for a substitute, but it is a
public-domain dedication with no attribution requirement, so picking it would
silently give the project a different license.

`/setup-repo` step 5 and step 10 (`.claude/commands/setup-repo.md`, lines 34 and 46)
repeat the "add the LICENSE file in GitHub" route, and `adopt-repo.md` step 9 uses the
same `## License` section.

A related gap: the question labels CC-BY-4.0 "(for data and docs)", but nothing asks
what the repo will hold or says why that matters. The user picked CC-BY-4.0 for a repo
that is mostly workflow scripts and markdown, then asked why it was offered at all,
given that Creative Commons recommends against its licenses for software.

## What was expected

Every license the setup offers can be added the way the setup describes. For
CC-BY-4.0 that means instructions that work without GitHub's template. The question
also makes clear which license fits which kind of repo.

## Steps to reproduce

1. Create a repo from the template and run `/setup-repo`.
2. At the license question, answer `CC-BY-4.0`.
3. On GitHub: Add file -> Create new file -> type `LICENSE` -> Choose a license
   template.
4. Look for CC-BY-4.0 in the list: it is absent; only CC0 is shown.

## Suggested fix

In `## License`, split the instructions by license:
- **MIT / Apache-2.0:** keep the "Choose a license template" route.
- **CC-BY-4.0:** Add file -> Create new file -> name it `LICENSE`, skip the template
  button, paste the plain-text legal code from
  https://creativecommons.org/licenses/by/4.0/legalcode.txt, and commit. Add a
  warning not to pick CC0 in its place.

Make the question's guidance explicit, for example: "MIT or Apache-2.0 for code;
CC-BY-4.0 for a repo that is mainly data or documentation (Creative Commons advises
against it for software)." Optionally mention that mixed repos can use MIT for code
and CC-BY-4.0 for data and docs.

## Project context

A fresh single-project repo set up with `/setup-repo` on Windows with GitHub Desktop;
license answer CC-BY-4.0. The license was eventually added by pasting the legal code
into a manually created `LICENSE` file on GitHub.
