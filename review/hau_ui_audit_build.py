# Full blind UI audit for hau: held + every shown string (not name), interface only.
# shuffled with seed*101, split into 4 files.  Usage: hin_ui_audit_build.py seed (interface only; lesson items go to the lesson audit)
import json,random,sys,os
seed=int(sys.argv[1]); iso='hau'
V='/home/user/work/vidya-open/'
U=json.load(open(V+'app/data/ui/hau.json'))
G=json.load(open(V+'runs/ui_translate/review_gated_hau.json'))
items=[('held',x['en'],x['tr']) for x in G]
items+=[(U['source_of'][e],e,t) for e,t in sorted(U['strings'].items()) if U['source_of'][e]!='name']
CTX={'Screen':'[lesson diagram label, water-treatment steps: Screen → Filter → Disinfect] ',
 'Spread':'[statistics topic name: how spread out data are] ',
 'Placement':'[name of a placement quiz that finds the learner\'s starting level] ',
 '😀 Close':'[self-rating button after explaining a point back in your own words: Close / Partly / Not yet] ',
 '😕 Again':'[flashcard button: show this card again soon] ',
 'Tab':'[keyboard key name] ',
 'Escape':'[keyboard key name] ',
 'Year {0}':'[school year in England, e.g. Year 7] ',
 '· Year':'[school year in England, label before the number] ',
 'year {0}: {1}':'[school year in England and its lesson count] ',
 'on {0}.':'[end of certificate line: ...with a score of 85% on <date>.] ',
 'passed the':'[certificate fragments shown in order: This certifies that / <name> / passed the / <level> / level test in / <subject> / with a score of / <score> / on <date>. The Hausa line is built without gender: "Wannan takardar shaida ce ga <name> saboda cin jarrabawar mataki na <level> a fannin <subject> da maki <score> a ranar <date>.", so this fragment carries "saboda cin jarrabawar mataki na"] ',
 'level test in':'[certificate fragment, see: passed the <level> level test in <subject>; in Hausa the words "jarrabawar mataki" are carried by the previous fragment, so this one is just "a fannin"] ',
 'with a score of':'[certificate fragment, followed by the score in %] ',
 'the a an and or of to in on for is are was were be it its this that with as by at from can will which what how why when not do does has have they their there than you your we our':'[search stop-word list: very common words to ignore in search; translate as a list of common words of the language, not word for word] ',
 'Light':'[colour theme option: Light / Dark / Follow this device] ',
 'divided by':'[spoken form of the ÷ sign for text-to-speech] ',
 'Time':'[primary maths topic name] ',
 'Higher':'[exam tier label, GCSE Higher tier] ',
 'Foundation':'[exam tier label, GCSE Foundation tier] ',
 'New':'[lesson progress status label: New / Started / Mastered / Due for review] ',
 'Started':'[lesson progress status label: New / Started / Mastered / Due for review] ',
 'Mastered':'[lesson progress status label: New / Started / Mastered / Due for review] ',
 'Medium':'[reading difficulty band: Easy to read / Medium / Harder] ',
 'Review':'[screen title of the list where a teacher checks and approves lesson facts] ',
 'Learning language':'[label above the language the lessons are shown in, with a Change button] ',
 'How lessons open':'[setting: which version of a lesson opens: Automatic (by my age) / Standard / Easy words / Go deeper] ',
 'Every language counted.':'[bold lead-in of a feature list item about language support] ',
 'Learning science.':'[bold lead-in of a feature list item: the app follows learning science] ',
 'Binary flipper':'[name of an interactive tool where you switch bits on and off to make a number] ',
 'bit worth {0}':'[label under one bit in the binary tool, e.g. bit worth 8] ',
 'It will come back in a few days.':'[after a wrong answer to a warm-up question] ',
 'Welcome: printing lessons (charging only for paper and delivery), paid help for schools, devices with Vidya Open installed, translating and extending it.':'[charter: uses that are welcome (allowed)] ',
 'count this one':'[tap label on a picture in a counting game] ',
 'Saving':'[screen title while courses are being saved for offline use] ',
 'Saving {0}…':'[saving a course for offline use] ',
 'Must have':'[filter label: lessons must have pictures / questions] ',
 'Quick hide':'[button that hides the app instantly] ',
 ': checked by a native speaker, or passed a recorded audit for your language.':'[follows a bold label "Checked"] ',
 ': made from checked words and sentence patterns written for your language; numbers and formulas are copied exactly.':'[follows a bold label "Built by code"] ',
 ': not ready yet. You can read the lesson in English meanwhile.':'[follows a bold label for a lesson whose translation is not ready] ',
 ': made by an open translation model and passed every automatic check, but not yet audited. It can still contain mistakes.':'[follows a bold label "AI-translated"] ',
 '{0} °C: water is a {1}. It melts at 0 °C and boils at 100 °C at sea level.':'[{1} is one of: solid (ice) / liquid (water) / gas (steam)] ',
 '· KS{0}{1}{2}':'[England Key Stage abbreviation, e.g. KS3] ',
 'Key Stage {0}':'[England school stage, e.g. Key Stage 3] ',
 '· {0} done':'[lesson map: number of key points done] '}
CTX['This certifies that']='[certificate opening, followed by the name; the Hausa line is built without gender: "Wannan takardar shaida ce ga <name> saboda cin jarrabawar mataki na …"] '
CTX.update({'Held for review':'[badge on a contested fact that a person must still review] ',
 'How close were you?':'[question shown before the self-rating buttons after you explain a point back in your own words] ',
 'Lesson, go deeper':'[name of a lesson version: Lesson, standard / Lesson in easy words / Lesson, go deeper] ',
 'Mastered {0} of {1}':'[course page: number of skills mastered] ',
 '{0}/{1} mastered':'[teacher view: skills mastered in one subject] ',
 'Pass mark':'[minimum score needed to pass a level test] ',
 'How it stays accurate':'[heading of a section explaining how the app keeps its content correct] '})
CTX.update({'button, input':'[code: a CSS selector for buttons and input fields; it must stay exactly as written] ',
 'Showing lessons for':'[before a corrected search word: Showing lessons for <word> (you typed: <typo>)] ',
 'Showing':'[before a count: Showing 12 / 40] ',
 ', licensed under the':'[credit line fragments in order: Lesson text and quiz from / Oak National Academy / , licensed under the / Open Government Licence v3.0 / . Adapted for Vidya Open.] ',
 'Lesson text and quiz from':'[credit line fragments in order: Lesson text and quiz from / Oak National Academy / , licensed under the / Open Government Licence v3.0 / . Adapted for Vidya Open.] ',
 '. Adapted for Vidya Open.':'[end of the credit line: ... Open Government Licence v3.0. Adapted for Vidya Open.] ',
 'Shown above in {0}. Switch on the on-device AI in Settings for a personal explanation.':'[{0} is one of: easy words / more depth] ',
 'easy words':'[fills {0} in: Shown above in {0}.] ',
 'more depth':'[fills {0} in: Shown above in {0}.] ',
 'are waiting for the fact check':'[fragment after a number: ✅ 120 lessons are ready to learn on this device · ⏳ 30 are waiting for the fact check] ',
 'lessons are ready to learn on this device':'[fragment after a number: ✅ 120 lessons are ready to learn on this device · ⏳ 30 are waiting for the fact check] ',
 'full courses and':'[fragment: Learn a language: 5 full courses and 40 word and basics courses] ',
 'word and basics courses':'[fragment: Learn a language: 5 full courses and 40 word and basics courses] ',
 'lessons in all, each with questions':'[fragment after a number] ',
 'subjects written for Vidya Open, from first numbers to university level':'[fragment after a number] ',
 'that forgives spelling mistakes and understands everyday words.':'[follows the bold words "Smart offline search"] ',
 'Who is approving':'[card title above the name and role fields of the teacher who approves a lesson] ',
 'What is inside':'[card title of a list of what the app contains] ',
 'one human source':'[word-course check label] ',
 'two sources agree':'[word-course check label] ',
 'Not quite. The answer is':'[followed by the correct answer] ',
 'The answer is':'[followed by the correct answer] ',
 '😕 Not yet':'[self-rating button after explaining a point back: Close / Partly / Not yet] ',
 '😐 Partly':'[self-rating button after explaining a point back: Close / Partly / Not yet] ',
 '▶ started':'[lesson list status tag] ',
 '⭐ mastered':'[lesson list status tag] ',
 '🔁 due for review':'[lesson list status tag] ',
 '{0} started · {1} tests passed':'[teacher view: subjects started and level tests passed by one learner] ',
 'Review lessons':'[settings item: open the list where a teacher checks and approves lesson facts] ',
 '🎯 Placement quiz':'[button: a short quiz that finds the learner\'s starting lesson] ',
 'Close':'[button that closes a dialog] ',
 'Year {0}':'[school year in England, e.g. Year 7] '})
CTX.update({'📚 Revise these':'[card title above buttons for the lessons to revise after a test] ',
 '· re-check due':'[lesson tag: the facts of the lesson are due to be checked again] ',
 'subjects started':'[teacher view: label under a number] ',
 'skills mastered':'[teacher view: label under a number] ',
 'tests passed':'[teacher view: label under a number, level tests passed] ',
 '{0} due today · from “{1}”':'[flashcards: number of cards due today, and the lesson the current card comes from] ',
 '{0}. Opening one downloads its course once.':'[{0} is "1 more lesson" or "12 more lessons"] ',
 'Lower secondary':'[school level, ages 11–15] ',
 'Upper secondary':'[school level, ages 14–18] ',
 'Primary':'[school level, ages 5–12] ',
 'Interest':'[money topic name] ',
 'Moles and equations':'[chemistry topic name] '})
items=[(g,'[interface] '+CTX.get(e,'')+e,t) for g,e,t in items]
rnd=random.Random(seed*101); rnd.shuffle(items)
key={};blind=[]
for i,(g,e,t) in enumerate(items):
    iid=f'ur{i:04d}'; key[iid]={'en':e,'group':g,'tr':t}; blind.append({'id':iid,'en':e,'ur':t})
P=f'/home/user/work/review/audit_work/audit-hau{seed}ui/'
os.makedirs(P,exist_ok=True)
for j,h in enumerate('abcd'): json.dump(blind[j::4],open(P+f'hau-seed{seed}-ui-{h}-blind.json','w'),ensure_ascii=False,indent=1)
json.dump({'seed':seed,'shuffle_seed':seed*101,'key':key},open(f'/home/user/work/review/hau-seed{seed}-ui-key.json','w'),ensure_ascii=False,indent=0)
from collections import Counter; print(len(items),Counter(g for g,_,_ in items))
