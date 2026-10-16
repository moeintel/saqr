CREATE VIRTUAL TABLE research_passages USING fts5(case_id UNINDEXED, source_id UNINDEXED, locator UNINDEXED, passage, tokenize='unicode61');
