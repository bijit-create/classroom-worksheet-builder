# Learner language: simpler words, same task

Most learners using these sheets read English as a second or third language. The reading load of a stem is a separate barrier from the skill being checked. Lower the load; never change the task.

## The meaning frame

Before you shorten a sentence, note what it must keep: **referent** (what thing), **relation** (what about it), **quantity** (how many, all, each, both), **condition** (when/if), **negation** (not, except), **action** (what the learner does). A rewrite that drops any of these has changed the question.

| Original | Bad rewrite (changes the task) | Good rewrite |
|---|---|---|
| Is the whole drawing one line segment with two endpoints? | Is it a line? | Look at the whole drawing. Is it one line segment? |
| Shade exactly one of the four equal parts. | Shade a part. | Shade one part. The parts are equal. |
| Which shape is **not** divided into equal parts? | Which shape is divided into equal parts? | Which shape is **not** cut into equal parts? |
| Each child gets the same number of mangoes. | Children get mangoes. | Each child gets the same number of mangoes. |

Never trade *endpoint* for *point*, *bounded* for *short*, *equal parts* for *parts*, *whole* for nothing. Keep the technical word the learner is meant to learn and show its meaning in the figure or a short gloss.

## Sentence rules by band

| Band | Grades | Words per sentence (max) | Shape |
|---|---|---|---|
| early | 1–2 | 8 | one verb; present tense; picture does the work |
| primary | 3–5 | 12 | one action per sentence; two sentences rather than a clause |
| middle | 6–8 | 16 | one condition clause allowed |
| secondary | 9–12 | 22 | normal textbook register |

These are house limits, not a measured reading level. The validator warns; you decide, and justify when the sentence is right as it is (quoted speech, a name list).

- **One action per sentence.** "Look at the bar. Write the fraction." not "Look at the bar and write down the fraction that is shaded."
- **Short concrete verbs**: look, write, draw, circle, tick, shade, match, fill in, show, name, count, measure.
- **Stable wording within a section.** If the first item says "What fraction is shaded?", the fifth item says exactly that. Synonym variety is a reading test, not a maths test.
- **Negation in bold**: `**not**`, `**except**`, `**cannot**`. The validator asks for it.
- **Anchor every pointer.** "this", "here", "above", "the picture" must point at a figure the item actually has. A stem with no figure has nothing to point to.
- **Names before pronouns.** "Asha has 3 rotis. She eats 1." not "She has 3 rotis and eats 1 of them."
- **Numbers as numerals** except at the start of a sentence for grades 1–3 ("Two children share…").

## Instruction verbs the sheets use

Tick · Circle the letter · Write in the box · Fill in the blank · Match (write the letter in the bracket) · Draw · Shade · Colour (avoid when colour would be the only cue) · Show why · Name · Measure · Count · Sort into the table · Order from smallest to biggest · Explain in one or two sentences

Use the same verb for the same action everywhere on one sheet.

## Indian classroom conventions

- Currency ₹; metric units; 12-hour clock with "in the morning / at night" for younger grades.
- Names and contexts from the learners' world, varied and unstereotyped: Asha, Ravi, Meera, Imran, Tenzin, Lakshmi, Joseph; rotis, mangoes, cricket, kites, an auto-rickshaw, the school assembly, a train ticket. Vary who does the maths and who is right.
- Indian number grouping (1,00,000) only from grade 5 and only if the textbook uses it; otherwise avoid commas in numbers below 10,000.
- Avoid idioms and culturally loaded items (Thanksgiving turkeys, snow days).

## Bilingual sheets

- `stem_alt` prints a second-language line under the stem in a smaller size. Keep it a faithful translation of the whole task, including negation and quantity. It is not checked for length.
- Answers may come in either language: put the L1 form in `accept`.
- For a fully Hindi sheet set `"language": "hi"` and write stems in Hindi. The fonts and the word-count check work the same, and the sheet's own furniture (the grade word, "min", the answer label, "Marks:", the footer) switches to Hindi with it.
- For any other language, write the content in that language and add a `labels` object so the furniture matches: `{"grade": "வகுப்பு {n}", "answer": "விடை:", …}`. Without it those few words stay English while everything the child reads is not, which looks careless on a printed sheet.

## Reading load is not the skill

If the objective is geometric or numerical, a learner who cannot read the instruction has not failed the objective. Prefer figures over sentences, keep instructions in the section header once, and note in `key_extras.notes` when the teacher should read the sheet aloud. Score the maths separately from the English and the handwriting; say so in the rubric.
