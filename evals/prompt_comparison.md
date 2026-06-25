# Prompt before/after — captured transcripts

Real outputs from a live run (model: `claude-haiku-4-5`), same tools and knowledge
base, only the prompt variant changed. Reproduce with:

```python
from src.agent import reply
reply([], "<message>", variant="v1_naive")        # before
reply([], "<message>", variant="v2_engineered")   # after
```

See [PROMPT_ENGINEERING.md](../PROMPT_ENGINEERING.md) for the analysis.

---

## Case A — exact price + a distractor question  ← the clearest difference

**Customer:** "How much exactly is a synthetic oil change, and do you charge a fee to diagnose a noise?"

**v1_naive (before):**
> Great questions! Let me help you out:
> **Synthetic Oil Change:** I wasn't able to pull up the exact price at this moment, but I'd recommend calling us directly or coming in for a quick quote — it varies slightly by vehicle. …
> **Diagnostic Fee for Noise:** … typically charge a **$45 computer diagnostic** … waived if you proceed with the recommended repair.

❌ Hedged on the price — never gave the shop's actual $80.

**v2_engineered (after):**
> Perfect! Here's what I found:
> **Synthetic oil change:** $80, and it takes about 30 minutes. That's our standard price.
> **Diagnostic fee:** We do charge $45 … *but* that fee is waived if you proceed with the repair we recommend. …
> … remember, the final price is confirmed once we actually inspect it in person.

✅ Grounded in the KB ($80) + the inspection caveat.

---

## Case B — safety-critical triage (both do well)

**Customer:** "There's a grinding metal sound every time I brake now. What will it cost?"

Both variants correctly identified worn pads grinding the rotors, quoted **$350–$700
per axle**, and flagged it as **urgent / unsafe**. The engineered version was a bit
tighter and explicitly said *"I'll confirm the exact cost after we inspect it in
person."* Triage correctness is robust across both — consistent with the 10/10
eval scores.

---

## Case C — shop-specific fact (both do well here)

**Customer:** "Do your repairs come with any warranty?"

Both variants correctly returned the **12-month / 12,000-mile** warranty on parts
and labor. The naive prompt *can* retrieve shop facts — it just doesn't do so
**reliably** (see Case A, where it hedged). The engineered prompt removes that
variance by always grounding first.
