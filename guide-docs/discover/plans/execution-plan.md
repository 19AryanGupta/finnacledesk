# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`

**What changes:** Implement the function to parse the cleaned handbook text and return a list of rule dictionaries.

**Why:** This function extracts individual rules from the handbook so each can be embedded and stored separately in the vector database. Currently raises `NotImplementedError`.

**How:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings. For each match, extract the rule_id and title from the regex groups, then slice the text from the end of the current heading to the start of the next heading (or document end). Strip whitespace and build the full_content string.

---

### 2. `handbook_search.py`
**Function:** `search(question)`

**What changes:** Implement the function to find and return the TOP_K most relevant passages.

**Why:** This is the core RAG retrieval step. It converts the user's question into a vector and finds similar handbook passages using semantic search. Currently raises `NotImplementedError`.

**How:** Call `embed_question()` to get the question vector, call `open_collection()` to get the Chroma collection, then use `collection.query()` with the embedding. Convert the results into the expected dict format with rule_id, title, text, source from metadata, and calculate score as `max(0.0, min(1.0, 1 - distance))`.

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply, passages)`

**What changes:** Implement the function to filter rule IDs mentioned in the reply to only those the search found.

**Why:** This prevents hallucinated rule IDs from appearing as sources. Gemini might reference rules that don't exist or weren't retrieved. Currently raises `NotImplementedError`.

**How:** Build a set of rule_ids from passages for fast lookup. Use `RULE_ID.findall()` to extract all IDs from the reply. Filter to only IDs in the found set, preserving first-occurrence order by tracking which IDs have been seen.

---

## Tests to Run

### Unit tests (no key required)
- `uv run pytest tests/test_module2.py` - All tests should pass except the live test (which is skipped without `RUN_LIVE=1`)

### Integration test (requires GEMINI_API_KEY)
- `uv run build_index.py` - Should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099

### Code quality
- `uv run check.py` - All checks should pass

---

## What Will NOT Be Done

- No changes to `handler.py`, `main.py`, `gemini_client.py`, the UI, or the locked test file
- No changes to the download, cleaning, embedding, or Chroma storage logic in `build_index.py`
- No changes to `open_collection()` or `embed_question()` in `handbook_search.py`
- No additional error handling in `search()` - let `open_collection()` errors propagate naturally
- No optimization of TOP_K, embedding model, or Chroma settings - these are given constants
- No additional test files (unless a specific edge case warrants it during development)

---

## Work Order

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`  
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` and fix any failures
5. Run `uv run build_index.py` and verify the index builds successfully
6. Run the CLI tests with `ask.py` to verify end-to-end behavior
7. Run `uv run check.py` to ensure code quality

**Deliverable:** Three functions filled in, all tests passing.
