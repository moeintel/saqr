# Preserve native matching metadata strings

Independent review found that the first unactivated v11 DTO inherited fact-string whitespace stripping, while native RequirementInput preserves label, unit and source_note strings. Preserve that exact prior edition by its original hash. Change only rule-metadata input configuration to keep native whitespace and add round-trip coverage plus rejection of padded invalid dates by the original native validator. No runtime or provider call occurred.
