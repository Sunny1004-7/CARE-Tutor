# Anonymous review release

The source tree is prepared without author names, affiliations, personal account links, contact details, local absolute paths, embedded credentials, or inherited research-repository history. All documentation, comments, prompts, and identifiers are in English. A populated experience repository can contain learner information and must not be published.

## Hosting

A private development repository on a personal GitHub account is not itself an anonymous reviewer-facing artifact. Do not give reviewers its personal-account URL or collaborator invitations. Prepare a separate snapshot of this source tree for an approved anonymous hosting service or an anonymous GitHub account controlled by the authors, subject to the venue's policy. Private source repositories may be unsupported by some anonymous mirroring services; verify support before choosing one.

Export the source snapshot without `.git`, local configuration, credentials, input files, generated outputs, caches, or IDE metadata. Review the final file list and the anonymous service's rendered page before using its link in the submission. Keep the source repository private during review. This release does not require making the private development repository public.

## Metadata

Use a fresh repository history with an anonymous commit identity. Do not attach a personal email, signed commit identity, author-linked citation file, repository badge, or personal-account clone command. A source archive should omit Git metadata entirely. No software license is selected in this review package; the authors can decide licensing separately.

## Included and excluded material

Include the `CARE-Tutor` and `Demo` source trees, documentation, environment template, and offline tests. Exclude experimental datasets, raw records, transcripts, screenshots, result tables, logs, human-evaluation forms, output archives, original manuscript files, and populated experience banks. The `.gitignore` provides a guardrail; it does not replace inspecting the actual exported tree.

Offline test fixtures are synthetic values constructed in memory to check code behavior. They are not experimental records or reported results.
