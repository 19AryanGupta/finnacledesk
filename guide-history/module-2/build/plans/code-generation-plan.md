# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing `RULE_ID_PATTERN` regex from the file
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches with their positions
- [x] For each match, extract `rule_id` from group 1 and `title` from group 2
- [x] Calculate text boundaries: from `match.end()` to the next match's `match.start()`, or to `len(text)` for the last rule
- [x] Extract the text slice and call `.strip()` to remove leading/trailing whitespace
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection (let errors propagate)
- [x] Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to get results
- [x] Extract `ids`, `distances`, and `metadatas` from the query result
- [x] For each result, build a passage dict with metadata fields: `rule_id`, `title`, `text`, `source`
- [x] Calculate score as `1 - distance`, then clamp with `max(0.0, min(1.0, score))`
- [x] Add the `score` field to each passage dict
- [x] Return the list of passages (already sorted by Chroma, best first)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Build a set of rule IDs from passages: `found_set = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Create an empty list `result` and an empty set `seen` to track already-added IDs
- [x] Iterate through the found IDs: if the ID is in `found_set` and not in `seen`, append to `result` and add to `seen`
- [x] Return the `result` list (preserves first-occurrence order, no duplicates)

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all non-live tests pass
- [x] If failures occur, read test output and fix the implementation

## Step 5: Build the handbook index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes successfully
- [x] Confirm the final line shows "Rules indexed: 12"

## Step 6: Run CLI integration tests
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 in the citations list
- [x] Verify only rules mentioned in the reply appear as citations
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in the citations (it's made up)

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass (linting, type checking, formatting)
- [x] Fix any issues reported

## Step 8: Write test report
- [x] Document test results with quoted output from each command
- [x] Confirm all success criteria are met
