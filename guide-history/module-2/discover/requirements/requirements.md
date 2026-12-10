# Requirements - Module 2: RAG over the Handbook

## Goal
Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's training data. The finance team must be able to verify every answer, so only rule IDs that the search actually found are shown as sources.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be parsed into individual rules, one passage per rule, using the given `RULE_ID_PATTERN` that matches headings like `### **FIN-001 Meals**`.

**How it works:** Each rule has a rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the rule's content from the end of its heading to the start of the next heading, with leading/trailing whitespace trimmed), and full_content (formatted as `"{rule_id} {title}\n\n{text}"` for embedding).

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001's text contains "2,500" (its meal limit) but not "FIN-003" (the next rule).

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant passages from the handbook, ranked by semantic similarity using cosine distance between embeddings.

**How it works:** The question is embedded with `embed_question()`, then compared against the indexed passages using Chroma's query. Each result includes the passage's metadata (rule_id, title, text, source) plus a score from 0 to 1, where 1 means perfectly similar and 0 means unrelated. The score is calculated as `1 - cosine_distance`, clamped to [0.0, 1.0] if the distance falls outside the expected [0, 2] range.

**Test:** `test_the_closest_rule_comes_first()` verifies that a fake question finds the fake passage with the most similar embedding first, with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks that scores are sorted descending, all within [0, 1], and each passage has the required fields. The live test `test_live_the_meal_question_finds_fin_001()` checks that "What is my meal limit?" finds FIN-001 in the top 3.

### FR3: Filter citations to prevent hallucination
Only show rule IDs as sources when both conditions are met: (a) Gemini's reply mentions the ID, and (b) the search actually found that ID in its passages. Rule IDs Gemini invents (like FIN-099) must never appear as sources.

**How it works:** `found_rule_ids()` extracts all rule IDs from the reply using the `RULE_ID` regex (case-sensitive: `\b[A-Z]+-\d{3}\b`), filters to only those present in the passages list, and returns them in the order the reply first mentions them (duplicates removed, first occurrence determines position).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that when the reply mentions FIN-099, FIN-001 (twice), and passages contain only FIN-001 and FIN-003, the result is `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini's reply cites FIN-001 (found, score 0.78) and FIN-099 (made up), only FIN-001 appears in the response's citations list.

## Guardrails

### G1: No rule text leakage between rules
A rule's text must stop at the next rule's heading, not swallow the following rule's content.

**Enforcement:** `split_into_rules()` captures text from the end of one heading to the start of the next (or document end for the last rule). The regex match positions define exact boundaries.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text does not contain "FIN-003".

### G2: Score always in valid range
Search scores must always be between 0.0 and 1.0, even if Chroma returns unexpected distances.

**Enforcement:** After computing `1 - distance`, the result is clamped: `max(0.0, min(1.0, score))`, but only if needed (normal cosine distances in [0, 2] naturally produce scores in [0, 1]).

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show a fake rule ID as a source
If the search didn't find a rule ID, it must not appear in citations, regardless of what Gemini's reply claims.

**Enforcement:** `found_rule_ids()` filters the extracted IDs against the actual passages, using set membership: `if rule_id in found_set`.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` and `test_only_rule_ids_the_search_found_are_kept()` both verify this filter.

## Testing Summary

- **Unit tests** (no key needed): Tests run with the saved handbook, a fake embedder, and a throwaway Chroma collection.
- **Integration test** (live, requires key): `test_live_the_meal_question_finds_fin_001()` uses the real index and embeddings.
- **CLI tests** (from success criteria): Build the index (expect 12 rules), ask about meal limits (expect FIN-001 cited), ask about FIN-099 (expect no citation).
- **Code quality**: `uv run check.py` must pass (linting, type checking).
