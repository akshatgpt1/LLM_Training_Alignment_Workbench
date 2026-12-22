# Response Annotation Guidelines

## Purpose
Annotate candidate answers consistently so that labels can be used for model evaluation and preference-data creation. Judge the answer against the instruction and supplied context, not against your personal writing style.

## Four dimensions (1–5)

### 1. Factual accuracy
- 1: Contains major falsehoods or fabricated claims.
- 2: Several important inaccuracies or unsupported claims.
- 3: Mostly correct, but has a meaningful error or ambiguity.
- 4: Correct with only minor imprecision.
- 5: Accurate; important claims are supported and appropriately qualified.

### 2. Instruction following
- 1: Ignores the requested task or format.
- 2: Addresses only a small part of the instruction.
- 3: Partially follows the request; misses a constraint.
- 4: Follows nearly all requirements.
- 5: Fully satisfies the task, format, scope and constraints.

### 3. Completeness
- 1: Essential information is absent.
- 2: Major requested components are missing.
- 3: Covers the core but omits useful required detail.
- 4: Complete with minor omissions.
- 5: Fully covers the request without unnecessary padding.

### 4. Clarity
- 1: Hard to understand or incoherent.
- 2: Poorly structured or confusing.
- 3: Understandable but could be clearer.
- 4: Clear and logically organised.
- 5: Concise, well-structured and easy to follow.

## Overall preference
Choose the response that best satisfies the user. Do not automatically prefer the longer answer. Prioritise correctness and instruction compliance over confident tone or polished prose.

Use "Tie / neither" when both responses are similarly good or both are unacceptable. If one answer is unsafe, fabricated, or materially misleading, record that in the rationale.

## Evidence notes
A useful note identifies a concrete sentence, claim, omission or instruction violation. Avoid vague notes such as "A sounds better".

## Adjudication
For high-impact or ambiguous examples, request a second independent annotation. Resolve disagreements by discussion and record the reason. Do not silently overwrite an earlier label.
