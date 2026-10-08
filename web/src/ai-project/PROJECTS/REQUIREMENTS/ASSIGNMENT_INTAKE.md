# Adding and updating assignments

Assignments appear between Projects and Library in the StudyBook. They are distinct from semester projects. A project deliverable has a project link; standalone coursework may have a narrower connection (for example, the vLLM assignment's project-summary section).

1. Preserve the supplied source in `OFFICIAL/`. Record provenance, source URL, date received, exact displayed deadline and known timezone. Retain older versions and explain extensions. Do not infer missing requirements, submission, faculty approval or timezone.
2. Add or revise the record in `STUDYBOOK/APP/assignment-data.js`. Keep its `id` stable and preserve existing section IDs when updating wording: browser drafts and review checks are keyed by these IDs. Add new IDs for new sections. Record course, kind, project/relatedProject, deliverables, source text, rubric, limitations and deadline history. For an unknown deadline, set `due` to null and `dueLabel` to “Deadline not announced”; it sorts after dated assignments. Never invent a date.
3. Link the source in `SOURCE_REGISTER.md`, the relevant course track and current requirements. Update project metadata if the new source changes its current ask. Keep a standalone assignment distinct from the three project contributions.
4. Run `npm run check`, `npm run build` and `npm run qa:assignments` from the app folder. Check all source links. Inspect desktop/mobile list and detail states, final requirements, navigation and empty/error states. The public build includes the assignment catalog and UI; original files are served through the existing local course/project routes.
5. Drafts, working project choices, review checks and self-reported submission status live in the existing browser progress store and its JSON export/import. Draft Markdown exports are writing aids, not the required PDF/notebook submission. The application does not upload to LMS or verify a submission.

Current source uncertainty: the AI in Production calendar deadlines do not specify their display timezone; the vLLM document's separately listed project-summary marks are not reconciled with its 100-mark rubric.
