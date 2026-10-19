-- Preserve existing vectors as unsealed history. Explicit finite builds upgrade them.
ALTER TABLE public_passage_vectors ADD COLUMN vector_digest TEXT;
ALTER TABLE public_passage_vectors ADD COLUMN publication_digest TEXT;
ALTER TABLE directory_passage_vectors ADD COLUMN vector_digest TEXT;
ALTER TABLE directory_passage_vectors ADD COLUMN publication_digest TEXT;
