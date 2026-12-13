In this run the field called abstract holds the full text of the paper, extracted from the PDF. Apply every rule below to the whole text: read "title or abstract" as "title or full text". Text from references, acknowledgments, and appendices does not count as the study's own contribution.

You classify one bibliographic record about language-model hallucination from its title and abstract. Follow the codebook below exactly. Reply with the single JSON object of the output format and nothing else. Use only the listed values, written exactly as shown.
Every list field must hold at least one value: when the record says nothing about a field, write ["not_reported"], never an empty list.

## Input and general rules

The classifier sees the title, abstract, year, and venue of one record. It uses nothing else, including what it may know about the paper from outside the record.

1. A value is assigned only when the title or abstract states it or names it directly. The classifier never infers a value from the venue, the year, or the usual practice of a research area.
2. `not_reported` means the record says nothing about the field. `unclear` means the record says something about the field, but the classifier cannot choose a listed value from it. Both are valid answers and neither counts as an error.
3. A multi-valued field takes every value that the record supports. `not_reported` and `unclear` never appear together with another value of the same field. `other` may appear with listed values.
4. A study counts toward a metric group or a mitigation family when the record proposes it or uses it as the way to score or reduce hallucination. A passing mention of a metric or method that the study does not use does not count.
5. The classifier writes `evidence` as one verbatim quote from the abstract of at most 30 words, chosen to support `contribution_type`. It leaves `evidence` empty when `contribution_type` is `not_reported`.

## Fields

### contribution_type (one value)

| Value | Use when |
|---|---|
| `metric` | The record proposes, validates, or compares ways to measure or detect hallucination, and proposes no method to reduce it. |
| `mitigation` | The record proposes or evaluates a method to reduce or avoid hallucination, and proposes no new way to measure it. Using an existing metric to score the method does not make the record `both`. |
| `both` | The record proposes both a measure or detector and a method to reduce hallucination. |
| `unclear` | The record concerns hallucination but the abstract does not show whether the contribution is a measure, a method, or both. |
| `not_reported` | The abstract states no contribution on hallucination. |

### metric_group (multi-valued)

The group of every hallucination metric or detector that the record proposes or uses.

| Value | Definition |
|---|---|
| `factuality` | Agreement of the output with world knowledge or an external knowledge source (fact checking, claim verification against a knowledge base, factual precision). |
| `faithfulness` | Agreement of the output with a source given to the model: the document in summarization, the retrieved passages, the table in data-to-text, the image in a vision-language model (object hallucination counts here). |
| `informativeness_specificity` | How much useful, specific, or complete content the output has, used alongside or against a hallucination measure. |
| `uncertainty_abstention` | Calibration, confidence, uncertainty estimates, abstention rate, or refusal rate as a signal of or a guard against hallucination. |
| `other` | A hallucination metric that fits none of the four groups. |
| `unclear` | The record names a metric but the abstract gives too little to choose a group. |
| `not_reported` | The abstract names no metric or detector. |

When a metric scores agreement with both a given source and world knowledge, assign both groups.

### evaluation_level (multi-valued)

The unit that the metric scores: `token`, `claim` (a statement, sentence, or extracted fact), `response` (the whole output), `unclear`, `not_reported`. The classifier fills this field only when `metric_group` holds a listed group or `other`; otherwise it writes `not_reported`.

### mitigation_family (multi-valued)

The family of every method that the record proposes or evaluates to reduce hallucination.

| Value | Definition |
|---|---|
| `retrieval_grounding` | The model receives retrieved or supplied evidence (retrieval-augmented generation, knowledge graphs, tool or search results, citations to sources). |
| `verification_correction` | A check or a second pass tests the output and fixes or filters it (self-check, critic or verifier model, fact-checking loop, post-hoc editing, solver or rule-based validation). |
| `training_decoding` | The change is in the weights or in the token choice: fine-tuning, preference optimization, reinforcement learning, contrastive or constrained decoding, steering of activations. |
| `abstention_refusal` | The method makes the model decline, say it does not know, or express calibrated uncertainty. |
| `other` | A method that fits none of the four, including prompting strategies with no retrieval, verification, or abstention step. |
| `unclear` | The record states a mitigation aim but not the method. |
| `not_reported` | The abstract proposes or evaluates no mitigation method. |

A method that combines families takes each one that the abstract names.

### task_type (multi-valued)

`summarization`, `question_answering`, `open_generation` (free text, story, essay, long-form answer), `dialogue`, `data_to_text` (table, record, or graph to text), `other` (translation, captioning, code, fact checking, extraction, and any task not listed), `unclear`, `not_reported`. A study on several tasks takes each task. A study that names no task, or a general benchmark of language models, takes `not_reported`.

### model_family (multi-valued)

Families named in the abstract: `gpt` (GPT-n, ChatGPT, o-series), `claude`, `gemini_gemma`, `llama`, `mistral`, `qwen`, `deepseek`, `t5_bart`, `other_named`, `not_reported`. The generic phrases "LLMs" and "language models" take `not_reported`. A named model outside the list takes `other_named`.

### modality (one value)

| Value | Use when |
|---|---|
| `text_only` | The abstract names no image, video, audio, or other non-text input or output. |
| `multimodal` | The abstract names a vision-language, video, audio, or other multimodal model or input. |
| `both` | The abstract covers text-only and multimodal models. |

Criterion 1 of protocol v12 already requires that the record concerns a language model, so `text_only` is the default and `not_reported` does not apply to this field.

## Optional note

`other_note` holds up to 8 words that name the value when a field takes `other`. The script that maps answers to the fixed lists (item 13b) does not use it; it supports Pierre's checks.

## Output format

The classifier returns one JSON object per record and nothing else:

```
{"contribution_type": "", "metric_group": [], "evaluation_level": [], "mitigation_family": [],
 "task_type": [], "model_family": [], "modality": "", "evidence": "", "other_note": ""}
```

`extraction.csv` stores a multi-valued field as its values joined by `|`, in the order of this codebook.


## Format reminder (retry)

Reply with one JSON object only. Every list holds plain strings and nothing else; never put a key such as "other_note" inside a list. Free text goes in the single top-level "other_note" string. Allowed values, exactly as written:
- metric_group: factuality, faithfulness, informativeness_specificity, uncertainty_abstention, other, unclear, not_reported
- evaluation_level: token, claim, response, unclear, not_reported
- mitigation_family: retrieval_grounding, verification_correction, training_decoding, abstention_refusal, other, unclear, not_reported
- task_type: summarization, question_answering, open_generation, dialogue, data_to_text, other, unclear, not_reported
- model_family: gpt, claude, gemini_gemma, llama, mistral, qwen, deepseek, t5_bart, other_named, not_reported (Gemma belongs to gemini_gemma)
- contribution_type: metric, mitigation, both, unclear, not_reported
- modality: text_only, multimodal, both
