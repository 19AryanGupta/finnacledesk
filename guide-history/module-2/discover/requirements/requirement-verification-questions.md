# Requirement Verification Questions - Module 2

## Question 1: Rule boundary detection
When splitting the handbook, how should the code handle the final rule (the last one with no subsequent heading)?

**A.** The last rule's text runs to the end of the handbook (recommended)  
**B.** The last rule's text stops at a marker like "---"  
**C.** The last rule needs special handling  
**D.** Other (please describe)

**Why A is recommended:** The pattern is consistent: a rule's text runs from its heading to the next heading, or to the end of the document if there is no next heading.

[Answer]:A

---

## Question 2: Score boundary enforcement
If Chroma returns a cosine distance outside the expected range (e.g., negative or greater than 2), how should the score calculation handle it?

**A.** Clamp the final score strictly between 0.0 and 1.0 (recommended)  
**B.** Raise an error if distance is out of range  
**C.** Trust Chroma's distance without validation  
**D.** Other (please describe)

**Why A is recommended:** The requirement says "kept between 0 and 1". Clamping ensures the contract is always met even if the vector space has edge cases.

[Answer]:A (Clamp only if it is outside bounds, otherwise normal behaviour)

---

## Question 3: Rule ID extraction ordering
When multiple occurrences of the same rule ID appear in Gemini's reply, which position determines its order in the returned list?

**A.** The first position where it appears (recommended)  
**B.** The last position where it appears  
**C.** All positions are tracked separately  
**D.** Other (please describe)

**Why A is recommended:** The requirement says "in the order the reply first names them", which implies first occurrence determines position.

[Answer]:A

---

## Question 4: Whitespace in rule text
Should the rule text preserve all whitespace exactly as it appears in the handbook, or should it be normalized?

**A.** Strip leading and trailing whitespace only (recommended)  
**B.** Preserve all whitespace exactly  
**C.** Normalize all internal whitespace  
**D.** Other (please describe)

**Why A is recommended:** The task says "with spaces trimmed", which typically means removing leading/trailing space while preserving the internal structure.

[Answer]:A

---

## Question 5: Empty or malformed passages
If the handbook contains a rule heading but no text before the next heading, should that rule be included in the index?

**A.** Include it with an empty text field (recommended)  
**B.** Skip it entirely  
**C.** Raise an error  
**D.** Other (please describe)

**Why A is recommended:** The handbook structure should be preserved. If a rule exists, it should be in the index even if empty. The tests expect 12 rules from the saved handbook.

[Answer]:A

---

## Question 6: Case sensitivity for rule ID matching
When finding rule IDs in Gemini's reply, should the search be case-sensitive?

**A.** Case-sensitive: only exact matches like "FIN-001" (recommended)  
**B.** Case-insensitive: match "fin-001" or "Fin-001"  
**C.** Pattern-based: match the regex used elsewhere  
**D.** Other (please describe)

**Why A is recommended:** The `RULE_ID` regex in `handbook_search.py` uses `\b[A-Z]+-\d{3}\b`, which requires uppercase letters. Consistency with this pattern keeps the behavior predictable.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable:** Rules always start with `### **RULE-ID Title**` format, matching `RULE_ID_PATTERN` in `build_index.py`.

2. **Chroma distance metric is cosine:** The collection is created with `{"hnsw:space": "cosine"}`, so distances are in the range [0, 2] where 0 means identical.

3. **TOP_K is sufficient:** The constant `TOP_K = 5` in `handbook_search.py` provides enough context for Gemini without overwhelming the prompt.

4. **Passage metadata fields are fixed:** The given code expects `rule_id`, `title`, `text`, and `source` fields in passage metadata.

5. **The saved handbook has exactly 12 rules:** The test `test_the_handbook_splits_into_its_12_rules()` expects this count from the saved copy in `handbook/finance-policy.md`.
