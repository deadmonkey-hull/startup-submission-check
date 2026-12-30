# Startup submission check

A small script that validates and structures startup submissions before a person looks at them. Python 3.9+, no dependencies. All data is fictional.

```
python check_submissions.py submissions.json > checked.json
python -m unittest
```

| Submission | Result |
|---|---|
| sub-001, complete | `ready_for_review` |
| sub-002, no development stage | `needs_information`, names the missing field |
| sub-003, same startup sent again | `possible_duplicate` of sub-001, matched on domain and name |

The script never rejects or merges anything. It only sorts, and a person decides.

I guessed the field names and the stages, so they need to be replaced with the ones on your real form.

## How it could connect

**1. ProcessWire.** The form keeps saving submissions as it does now. A small hook then sends the new submission to this script as JSON with a shared secret. The result goes back into a few extra fields on the same page: status, problems, duplicate link. ProcessWire stays the only place where submissions live. If the script is down, the submission is still saved and gets checked later.

**2. Human review.**
- `ready_for_review` goes into the reviewers' queue.
- `needs_information` creates a draft email asking only for the missing field. Someone on the team sends it.
- `possible_duplicate` shows both entries side by side, and a person keeps one or both.

The assessment and the level are always entered by a person, with their name and the date.

**3. Badge checkout.** This is a separate step that starts only after the result is final. It reads one thing from the assessment: which badge the startup may buy. Payment data never goes the other way. That is why the script already drops `badge_interest`: a reviewer should not know who is likely to pay.

## What I would do next

- Agree on the real fields and which of them are required.
- Run it on old submissions to see how many duplicates it misses. It will not catch a startup that changed both its name and its domain.
- Use AI only where rules are not enough, for example to point out a vague description. It should suggest, not score.
