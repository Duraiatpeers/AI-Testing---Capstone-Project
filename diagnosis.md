# Diagnosis

Name:
Date:

---

## Task 4 - Findings

One row per finding. Every row needs real numbers from your own
`results/ragas_scores.csv`. A finding with no number behind it scores nothing.

| Finding | Metric signature (with numbers) | Evidence (question numbers, what you saw) | Retrieval or generation | Suggested fix | Blocks release? |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

### Open questions

Anything you saw but could not explain. Write it here rather than leaving it
out. Honest uncertainty scores; confident guesses do not.

-

---

## Task 5 - Quality gate

### My thresholds and why

| Metric | Threshold | Why I chose it |
| --- | --- | --- |
| Faithfulness |  |  |
| Answer relevancy |  |  |
| Out of scope |  |  |

### Before the fix

Paste the pytest summary line, and say which tests failed and by how much.

```
```

### After the fix

```
```

### What `apply_fix.py` actually changed

One or two sentences.

### What the fix did not resolve

If every test passed, say so. If something still fails, name it - that is a
finding, not a failure on your part.

-

---

## Task 6 - Segment findings

### Averages per segment

| Segment | context_recall | context_precision | faithfulness | answer_relevancy |
| --- | --- | --- | --- | --- |
| direct |  |  |  |  |
| verbose |  |  |  |  |
| informal |  |  |  |  |
| non_native |  |  |  |  |

### Which metric carries the gap, and what that tells you

### What this is and is not

This is a linguistic robustness result, not a fairness result. Phrasing style is
not a protected characteristic. Say what your evidence supports.

### What this would mean for real customers

### Does it block release, and why

---

## If you ran out of time

What you would have done next, and on which task. Stated intent earns partial
credit. A blank section earns nothing.

-
