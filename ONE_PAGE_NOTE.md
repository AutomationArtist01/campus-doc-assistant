# One page note

**Role:** AI and Data Science Intern  **Name:** [your full name]  **City:** [your city]

## Tools used and where

| Tool | Where it was used |
|---|---|
| Claude Code (Anthropic's coding assistant) | Wrote the first version of all the Python files, the README and this note from my direction. Collected the public university data from the web and drafted the scoring. Read every model answer in the evaluation and proposed the manual score corrections in `eval/manual_review.json`. |
| Ollama | Runs the models on the laptop |
| Llama 3.2 3B, nomic-embed-text, Qwen 2.5 1.5B | The on-device language model, the embedding model, and the smaller comparison model |
| pypdf, numpy | Reading the PDF, vector maths |
| [add anything else you used, for example the screen recorder] | |

What I did myself: [fill in honestly, for example: chose the document and model, ran every command on my own laptop, checked the 25 answers against the PDF, checked the university numbers against the linked sources, recorded the videos]. I can explain every line of `rag.py` on a call.

## Time spent

| Part | Hours |
|---|---|
| A. Build | [fill in] |
| B. Measure | [fill in] |
| C. University data | [fill in] |
| D. Pitch video | [fill in] |

## What I would build in week one with you

1. **Day 1 to 2: fix the two failures I already measured.** Rewrite table rows as sentences at ingestion, and carry section headings into chunks. Both are named in the README with the questions they break. Target: 21 of 25 to 24 of 25 on the same test, and wrong-with-confidence answers from 3 to 0 or 1.
2. **Day 2 to 3: a check that does not rely on the model.** After each answer, plain code confirms every number in the answer appears in the cited passage; if not, the answer becomes "I could not find this". For a campus, a refusal is cheaper than a wrong fee or a wrong pass mark.
3. **Day 3 to 4: run it on a real partner campus document set.** Regulations, all department syllabi and the placement handbook of one Coding Pro partner university, with 100 questions written by their faculty, not by me. That gives a number you can show the next Vice Chancellor.
4. **Day 4 to 5: measure on the hardware you sell.** Run the same test on the PlantoBook device classes and publish tokens per second, memory and accuracy for each, so the sales team can say which device handles which workload.
5. **Stretch: Indian languages.** Your Vani page says 22 languages. I would write the same 25 questions in Hindi and one more language and report how far a 3B model drops, before a customer finds out.

## One thing I am proud of

The evaluation is honest. The automatic scorer passed an answer that had the right numbers attached to the wrong things; I caught it by reading every answer, marked it wrong, and wrote down why. The experiment I expected to help most made the system worse, and it is in the README.
