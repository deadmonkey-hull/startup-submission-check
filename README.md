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

The field names and the stages are made up. They need to be replaced with the ones on your real form.

## How it could connect

I have not worked with ProcessWire. This part is my assumption, based on its [hooks documentation](https://processwire.com/docs/modules/hooks/), and needs a check with whoever maintains the site. None of it is built here.

**1. ProcessWire.** The form keeps saving submissions as it does now. After a new submission is saved, a small hook sends it as JSON, with a shared secret, to a small web endpoint that runs this check against the earlier submissions. The result goes back into a few extra fields on the same page: status, problems, duplicate link. ProcessWire stays the only place where submissions live. If the script is down, the submission is still saved and gets checked later.

**2. Human review.**
- `ready_for_review` goes into the reviewers' queue.
- `needs_information` creates a draft email asking only for the missing field. Someone on the team sends it.
- `possible_duplicate` shows both entries side by side, and a person keeps one or both.

The assessment and the level are always entered by a person, with their name and the date.

**3. Badge checkout.** This is a separate step that starts only after the result is final. It reads one thing from the assessment: which badge the startup may buy. Payment data never goes the other way: a reviewer should not know who is likely to pay. Badge interest is not part of the input here, and the script passes on only the fields it knows, so it would be dropped even if sent by mistake.

## What I would do next

- Agree on the real fields and which of them are required.
- Run it on old submissions to see how many duplicates it misses. Names must match after removing case, spaces, punctuation and the legal form, so a typo in the name is caught only if the domain is the same.
- Use AI only where rules are not enough, for example to point out a vague description. It should suggest, not score.
