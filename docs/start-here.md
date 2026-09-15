# Make your first worksheet

You bring the teaching goal. The plugin helps turn it into questions and printable files.

## 1. Give a short brief

Start with the class, topic, length, language, and what students have already learned:

> Make a Class 5 worksheet about the three states of water. Students have discussed melting, freezing, and evaporation. Allow 20 minutes. Use simple English. Include a teacher key.

If you have a textbook chapter, you can provide that file too. The plugin should only claim to have checked pages it actually read.

If you have observed a repeated mistake, describe it in your own words:

> Several students say ice is not water because it is solid.

You can also say “I do not have any records of common mistakes.” The plugin should not invent classroom observations.

## 2. Check the plan

Before writing the whole sheet, Claude shows what each section will ask students to do.
Read it as a teacher, without worrying about the file format:

- Are these things the students have been taught?
- Is the amount of work suitable for the time?
- Do the instructions say clearly what students should do?
- Is help available where you want it?
- If the sheet checks independent performance, can students answer without being given the method?

You can reply “Use fewer questions,” “Add more writing space,” or “Keep the number lines; this is supported practice.”

## 3. Read the questions and review findings

Claude checks the draft and explains any problems it found. A **blocker** means something must be fixed before use, such as a wrong answer. A **warning** needs a decision, such as whether the reading load is suitable for your students.

Separate AI reviewers examine learning goals, examples, temporary help, possible mistakes, language, answer giveaways, and accuracy. These are extra checks, not a guarantee.

Approve the content when you are happy with it. Ask for changes in ordinary language.

## 4. Open the two copies

Give students `learner.pdf`, or print `learner.html` from your browser. Keep `key.pdf` or `key.html` for yourself.

Check writing space, small labels, page breaks, and Hindi characters if used. Check the copy from your actual printer before giving it to the class.

If PDF export fails, the HTML files may still be available. Open the HTML and use the browser's Print command. Review the result before use.

## 5. Keep the saved plan

The `spec.json` file stores the questions, answers, and layout choices. You do not need to edit it by hand. Keep it with your worksheet, and later ask:

> Use this saved worksheet to make Set B with different numbers. Keep the same learning goal and check the new answers.

For questions whose numbers are fixed, Claude must first prepare a reusable number pattern. Simply shuffling the answer options does not create new questions.

## Other useful requests

**Review a sheet:** “Check this PDF before I print it. Tell me what needs fixing.” The review does not change the original file.

**Use Hindi:** “Make the student sheet and teacher key in Hindi.” A suitable Hindi font must be installed for printing.

**Give more help:** “Keep the same goal, but include a number line for the first section.” The key should say that this checks performance with that help.

**Make a quick draft:** Add `--no-critics` to the make command. This skips the separate AI reviews, so treat the result as a draft.

**Explain a finding:** “Explain this warning with an example from my worksheet.” You do not need to learn the internal error codes.
