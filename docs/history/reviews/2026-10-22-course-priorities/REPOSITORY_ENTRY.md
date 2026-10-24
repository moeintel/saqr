# Course plan in the main repository

The root page is [`ai-production-course-plan.html`](../../../ai-production-course-plan.html), beside `five-agents-concepts.html`.

The editable source remains this folder. Both views use the same stylesheet, resize script and saved widths. The original course decision table remains separate and retains its choices and filters.

Rebuild the review and root entry together from the repository root:

```sh
python3 docs/reviews/2026-10-22-course-priorities/build.py
```

To refresh only the root entry from the already rendered review:

```sh
python3 docs/reviews/2026-10-22-course-priorities/publish_entry.py
```

Edit the source rather than the generated root HTML. The new entry links to the Five Agent Concept; that file and the other chat’s implementation remain unchanged by this publication.
