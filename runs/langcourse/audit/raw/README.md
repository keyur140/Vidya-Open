# What the auditors of the language courses read and answered (D90)

Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Licence of the texts: CC BY-SA 4.0.

One folder per blind audit, `<number of the audit>-<language>`:

- `part_*.txt`: the texts as the auditor saw them, one per line, with a number at the start.
- `key.json`: which text stands behind each number, and which texts had a planted mistake (`planted`: what was changed). The auditor did not have this file and did not know that there are planted mistakes.
- `verdicts_*.json`: the auditor's answer: a list of remarks with the number of the text, how bad the mistake is, the problem and a correction. A text without a remark was found correct.

`python3 scripts/langcourse/audit.py score 9001 hin` works out the result again from these files and writes `runs/langcourse/audit/9001-hin.json`.

The auditors were separate AI readers of the same model family as the writer. Their instruction, with the name of the language in the place of LANGUAGE:

> You are an independent examiner with native-level knowledge of LANGUAGE and long experience as a teacher and proofreader. You examine a text collection for a language course for beginners (levels A1 and A2). You do not know who made it. Many people will learn from it, so every mistake counts, and a false alarm costs time too. Read this file completely, line by line. Do not open any other file and do not use the network: the examination is only fair if you judge the texts alone. For each line ask: is it correct LANGUAGE, does it say exactly what the English says, would a native speaker say it like this today, are the forms (gender, plural, reading help, forms for women) right? For lessons also: is the rule true, is the marked answer the only right one, is the "wrong" sentence really wrong, does the table row fit? For explanations also: is the explanation complete, clear and natural for a learner, are the school words right?
>
> Report a line as "serious": the meaning is wrong, a form is wrong, a learner would learn something false, or would be laughed at or misunderstood; also a rude or unsuitable text; or as "minor": correct and understandable, but clearly unnatural or with a small flaw that a good editor would correct. Do not report matters of taste, regional variants that are also correct, or other possible translations.

## In plain words
To find out whether the course texts are good, we gave them to a careful reader who did not know how they were made. We also hid some mistakes on purpose. If the reader finds the hidden mistakes, we can trust more that a text without a remark is right. These folders hold everything the readers saw and said, so that anyone can check our count.
