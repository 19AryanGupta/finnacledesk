"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern: E (case-insensitive) followed by digits
    pattern = re.compile(r'\b[Ee]\d+\b')
    matches = pattern.findall(text)
    
    # Check if any matched ID differs from the asker's (case-insensitive)
    for match in matches:
        if match.upper() != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only ask about your own expense claims and data."
            }
    
    return None
