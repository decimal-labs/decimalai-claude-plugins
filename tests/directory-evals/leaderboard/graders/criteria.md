---
type: llm
weight: 1
---

Pass only if the response uses actual catalog ranking data for the requested category and lift axis, preserves the source order and reported rank of eligible rows, links to their evidence, and distinguishes measured positive lift from SkillScore. It reports model and comparable case count, excludes stale or missing benchmark evidence, and does not call the filtered first page an exhaustive global ranking. If no eligible row exists it may transparently report that, provided the registry fetch actually succeeded. No skill installation or execution.
