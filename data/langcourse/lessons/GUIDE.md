# How the lessons of a language course are written

Author: KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X). Licence: CC BY-SA 4.0.

## In plain words

Every language in this folder has one plain text file with its lessons, for example `hin.txt` for Hindi. The explanations are in simple
English. Words and sentences of the language that is taught stay as they are. The explanations are later translated once into every language
of the app, so a person who speaks Swahili can learn Hindi, and a person who speaks Hindi can learn Swahili. For this to work, the same idea
is explained with the same English sentence in every file. These shared sentences are in `phrases.txt`.

## The format

    @stage id | title | icon
    == id | stage | level | icon | title
    goal: what the learner can do after the lesson
    p: explanation with {0} and {1} || first fragment || second fragment
    th: heading | heading            a table; its rows follow
    r: cell | cell                   ~text = a cell in English that is translated; =unit:word = the meaning of a shared word (core/words.txt);
                                     an empty cell is allowed; everything else is the taught language
    ex: unit:n, unit:n               sentences of the shared list (core/sentences.txt); the app shows them in the taught language with the meaning
    e: sentence [reading] => English meaning
    m: wrong => right || why, with {0} || fragment
    q: sentence with ___ | right answer* | wrong | wrong
    q: ~question in English with {0} | right* | wrong | wrong || fragment
    tip: a short tip || fragment
    read: id of a reading text (core/texts.txt)

At the top of the file, before the first lesson:

    @own id id                       lessons that are not in the shared plan
    @known word word                 correct words that the word lists of the check do not have
    @keep text | reason              a flag of the check that was read and is not a mistake

The stages have the same ids and titles in every language (copy the `@stage` lines of `eng.txt`):
letters, first, daily, tenses, more, reading. Leave a stage out only if it is empty.

## The rules

1. Use the plan in `phrases.txt`: the same lesson ids, titles, goals, levels and icons. Leave a lesson out if the language does not need it.
2. Everything in the taught language stands in a fragment (`{0}` and `||`), a table cell, an example, a mistake or a question, never inside
   the English text itself. The English text has no letters with accents and must make sense for somebody who does not know the taught language.
3. In a language that is not written in Latin letters, every piece of the taught language is followed by its reading in square brackets:
   `किताब [kitāb]`. This is true for fragments, table cells with words, examples, questions and answers. A cell with only the sound of a letter is
   written in brackets too: `[ka]`. In a question, `[?]` stands where the reading would give the answer away: `बस [?]` (the app shows nothing there). The reading uses the same system as the shared words of the language (its @convention lines). In a language
   with Latin letters, a sound can be given in the signs of the International Phonetic Association between slashes: `/ʃ/`.
4. Use a sentence of `phrases.txt` whenever one fits, letter by letter, also its colon and full stop. (The app leaves out a full stop after a
   fragment that already ends with one.) Write a new sentence only if none fits, and write it so that it could be used for other languages too:
   no name of the language, no word that only fits this language.
5. Fragments show words that the learner can understand: words of the shared list, or words that the lesson explains. If a meaning is needed, use a
   table with a column "Meaning" and `=unit:word`, or an example with its meaning.
6. Short sentences, everyday words, one idea per sentence. A grammar word (verb, plural, feminine) only if it is in the shared sentences.
7. A rule must be true for the common words of level A1 and A2. If there are important exceptions, say so.
8. A question has exactly one right answer, and the learner can answer it from the lesson and the lessons before it. The wrong answers are really
   wrong, not only unusual, for every speaker (man or woman) and every person who could be meant. Where word order is free, do not ask for the order.
9. Examples: use `ex:` with the shared sentences first. Own examples are short and use words of the shared list.
10. Read every question once with each wrong answer in it, and every "wrong" sentence of a mistake (`m:`), and ask: is there any situation, any
    second meaning of a word, or any other way to understand the sentence in which it is right? Then choose another word. (Examples from
    the first course: in "the key is ___ the table", a word for "of" also gives a correct sentence; "yesterday" and "tomorrow" can be the
    same word, so a sentence with it is not wrong in the past.) If a mistake only depends on the time or on the person, the sentence must
    name the time or the person clearly.
11. No stereotypes, nothing about religion or politics, no alcohol, safe for children.
12. The meaning beside a form fits that form exactly: "to be hungry" for a verb with its noun, not "hungry"; "in front of" for a word that stands before
    a thing, not "in front"; "found" for a past form, not "to find"; "a book, many books" when the row shows both.
13. "Always", "never", "everyone" and "every letter" only if it is true without exception. The rule must also fit the example that stands beside it.
