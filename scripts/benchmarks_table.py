#!/usr/bin/env python3
# Vidya Open: write BENCHMARKS.md from the result files in this repository. Nothing in the tables is typed by hand.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
# Usage: python3 scripts/benchmarks_table.py            (writes BENCHMARKS.md and runs/benchmarks/translation_audits.json)
import collections, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
J = lambda p: json.load(open(p, encoding='utf-8'))
LANG = {'guj': 'Gujarati', 'amh': 'Amharic', 'arb': 'Arabic', 'ben': 'Bengali', 'cmn': 'Chinese (Mandarin)', 'fra': 'French',
        'hau': 'Hausa', 'hin': 'Hindi', 'ind': 'Indonesian', 'pbt': 'Pashto', 'por': 'Portuguese (Brazil)', 'prs': 'Dari',
        'rus': 'Russian', 'spa': 'Spanish', 'swh': 'Swahili', 'urd': 'Urdu'}


def audits():
    """Every blind audit, from its grade files. A mini audit is stored in both audit folders and counted once."""
    rows = collections.OrderedDict()
    for part, d in (('lesson', 'runs/translate/audit/'), ('interface', 'runs/ui_translate/audit/')):
        for f in sorted(glob.glob(d + '*grades*.json')):
            n = os.path.basename(f)
            m = re.match(r'([a-z]{3})-seed(\d+)(-ui)?(-[a-d])?-grades\.json$', n); m2 = re.match(r'guj-(ui\d?)-grades\.json$', n)
            if m2: iso, seed, p = 'guj', 'early ' + m2.group(1), 'interface'
            elif m: iso, seed, p = m.group(1), int(m.group(2)), 'interface' if m.group(3) else part
            else: continue                                   # guj-easy-grades.json: easy-words check, listed separately
            g = J(f); gs = g['grades'] if isinstance(g, dict) else g
            c = rows.setdefault((iso, seed, p), collections.Counter())
            for x in gs: c[x.get('grade', '?')] += 1
    for (iso, seed, p) in list(rows):
        if p == 'interface' and (iso, seed, 'lesson') in rows and rows[(iso, seed, 'lesson')] == rows[(iso, seed, p)]:
            rows[(iso, seed, 'mini (lesson + interface)')] = rows.pop((iso, seed, 'lesson')); del rows[(iso, seed, p)]
    sense = {os.path.basename(f).split('-seed')[0] + '-' + re.search(r'seed(\d+)', f).group(1) for f in glob.glob('runs/translate/audit/*-sense-key.json')}
    out = []
    for (iso, seed, p), c in sorted(rows.items(), key=lambda x: (x[0][0], str(x[0][1]).zfill(9))):
        if f'{iso}-{seed}' in sense: p = 'word senses by course'
        out.append({'language': iso, 'seed': seed, 'part': p, 'n': sum(c.values()), 'ok': c['ok'], 'minor': c['minor'], 'serious': c['serious'], 'pass': c['serious'] == 0})
    return out


def added_audits():
    """Blind audits of the added English lessons, from their grade files (runs/added/audits/<name>/grade_*.json)."""
    out = []
    for d in sorted(glob.glob('runs/added/audits/*/')):
        c = collections.Counter(); boxes = []
        for f in sorted(glob.glob(d + 'grade_*.json')):
            for l in J(f)['lessons']:
                c[l['verdict']] += 1
                if l['verdict'] == 'serious': boxes.append(l['box'])
        name = os.path.basename(d.rstrip('/'))
        out.append({'name': 'sweep of the 319 lessons not sampled before' if name == 'sweep' else 'seed ' + name[4:],
                    'n': sum(c.values()), 'pass': c['pass'], 'minor': c['minor'], 'serious': c['serious'], 'boxes': boxes})
    return out


def picture_audits():
    """Blind audits of the pictures of the added lessons, as rendered images (runs/added/picture_audits/<seed>/grade_*.json)."""
    out = []
    for d in sorted(glob.glob('runs/added/picture_audits/*/')):
        c = collections.Counter(); boxes = []
        for f in sorted(glob.glob(d + 'grade_*.json')):
            for x in J(f)['cells']:
                c[x['verdict']] += 1
                if x['verdict'] == 'SERIOUS': boxes.append(x['id'])
        out.append({'name': 'seed ' + os.path.basename(d.rstrip('/'))[4:], 'n': sum(c.values()), 'pass': c['OK'],
                    'minor': c['MINOR'], 'serious': c['SERIOUS'], 'boxes': sorted(boxes)})
    return out


def course_audits(w):
    """Blind audits of the language courses (D90): one row per language, from runs/langcourse/audit/."""
    A = [J(p) for p in sorted(glob.glob('runs/langcourse/audit/*.json'))]
    if not A:
        return
    names = {r['iso']: r['name'] for r in (dict(zip(('iso', 'name'), [c.strip() for c in l.split('|')])) for l in open('data/langcourse/briefs.txt', encoding='utf-8') if '|' in l and not l.startswith('#'))}
    bad = [a for a in A if not a['passed']]
    w('\n## Blind audits of the language courses (D90)\n')
    w('The words, sentences, lessons and explanations of the full language courses ("Learn a language") were written by AI. An auditor (a separate AI reader of the same model family as the writer) reads them '
      'without knowing how they were made. Some texts get a planted mistake, which shows how much an auditor finds. An audit passes with 0 serious mistakes in the other texts and at least 80 % of the planted '
      'ones found. After every correction the changed texts are read again among other texts, and so are the texts that had a planted mistake, because their real form was not seen. No native speaker has checked the texts yet.\n')
    w('| Language | Audits | Failed | Texts shown | Serious mistakes found | Minor remarks | Planted mistakes found |'); w('|---|---:|---:|---:|---:|---:|---:|')
    for i in sorted({a['language'] for a in A}, key=lambda i: names.get(i, 'English' if i == 'eng' else i)):
        X = [a for a in A if a['language'] == i]
        w(f"| {names.get(i, 'English' if i == 'eng' else i)} | {len(X)} | {sum(not a['passed'] for a in X)} | {sum(a['texts'] for a in X):,} | {sum(len(a['serious']) for a in X)} | {sum(len(a['minor']) for a in X)} | "
          f"{sum(a['planted_found'] for a in X)} of {sum(a['planted'] for a in X)} |")
    w(f"\nIn all: {len(A)} audits, {len(A) - len(bad)} passed, **{len(bad)} failed**; {sum(a['texts'] for a in A):,} texts shown to auditors, {sum(a['planted'] for a in A):,} of them with a planted mistake; {sum(a['planted_found'] for a in A):,} of {sum(a['planted'] for a in A):,} planted mistakes found. "
      'Every audit, with each remark, is in `runs/langcourse/audit/`; what the auditors read and answered is in `runs/langcourse/audit/raw/`.')


def last_pass(iso):
    ms = sorted(glob.glob(f'runs/translate/manifests/{iso}-pass*.json'), key=lambda p: int(re.search(r'pass(\d+)', p).group(1)))
    for p in reversed(ms):
        d = J(p)
        if d.get('ended') and d.get('ledger_summary'): return int(re.search(r'pass(\d+)', p).group(1)), d
    return None, {}


def lessons(iso, n):
    try: t = open(f'runs/logs/translate_{iso}_pass{n}.log', encoding='utf-8').read()
    except OSError: return ''
    m = re.findall(r'lessons offered (\d+)/(\d+)', t)
    return f'{m[-1][0]} of {m[-1][1]}' if m else ''


def main():
    A = audits(); json.dump(A, open('runs/benchmarks/translation_audits.json', 'w'), indent=1)
    L = []
    w = L.append
    w('# Vidya Open: every benchmark and every audit\n')
    w('Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · KP26 Research Lab, London  ')
    w('Conducted independently; not an official Brunel University London project.\n')
    w('*Made by `python3 scripts/benchmarks_table.py` from the result files in this repository; nothing is typed by hand. '
      'Failed audits are listed in the same tables as passed ones.*\n')
    w('> **In easy words:** the app teaches the same 161 lessons in 16 languages. A computer translated them, then an AI '
      'reviewer checked and rewrote every sentence and every button text. Then other AI graders, who did not know which '
      'texts had been changed, checked samples ("blind audits"). An audit **passes** only when it finds **0 serious '
      'errors**. When an audit failed, every finding was fixed and a new audit with a new random sample was run. '
      'No native speaker has checked any language yet (🟡 AI-graded). Other tests check maths answers, privacy, '
      'accessibility and speed.\n')
    # languages
    w('## Languages: where each one stands\n')
    w('![Blind audits per language: passed and failed](docs/figures/f11_audits_by_language.png)\n')
    w('| Language | Last full pass | Lessons offered | Lesson sentences passing all checks | Interface strings translated | Blind audits run | Failed | Last audit of each kind |')
    w('|---|---|---|---|---|---|---|---|')
    by = collections.defaultdict(list)
    for a in A: by[a['language']].append(a)
    for iso in LANG:
        n, d = last_pass(iso); s = d.get('ledger_summary', {})
        try: u = J(f'app/data/ui/{iso}.json'); ui = f"{u['translated']:,} of {u['strings_total']:,}" + (f" ({u['strings_total'] - u['translated']} identical to English)" if u['strings_total'] != u['translated'] else '')
        except (OSError, KeyError): ui = 'see note'
        last = {}
        for a in by[iso]: last[a['part']] = a
        lastt = '; '.join(f"{p}: seed {a['seed']} {'PASS' if a['pass'] else '**FAIL**'}" for p, a in last.items())
        sent = f"{s.get('ready', 0):,} of {s.get('sentences', 0):,}" if s else 'Gujarati build (see D61)'
        w(f"| {LANG[iso]} (`{iso}`) | {n or ''} | {lessons(iso, n) if n else ''} | {sent} | {ui} | {len(by[iso])} | {sum(not a['pass'] for a in by[iso])} | {lastt} |")
    w('')
    # all audits
    w('## Every blind translation audit\n')
    w('![Blind audits by what they checked](docs/figures/f12_audits_by_kind.png)\n')
    w('"Serious" means a wrong meaning, a wrong subject word, a wrong number, broken text, or English left where the language '
      'has a word. "Minor" means right meaning but awkward wording. Graders are AI (Claude subagents), blind to which texts '
      'were changed. Files: `runs/translate/audit/` and `runs/ui_translate/audit/` (sample, key and grades of each seed).\n')
    w('| Language | Seed | What was checked | Items | OK | Minor | Serious | Result |')
    w('|---|---|---|---|---|---|---|---|')
    for a in A:
        w(f"| {LANG.get(a['language'], a['language'])} | {a['seed']} | {a['part']} | {a['n']:,} | {a['ok']:,} | {a['minor']:,} | {a['serious']} | {'PASS' if a['pass'] else '**FAIL**'} |")
    tot = len(A); fl = sum(not a['pass'] for a in A); fl_translation = fl    # fl is used again for other tables below
    w(f'\nIn all: {tot} audits, {tot - fl} passed, **{fl} failed**; {sum(a["n"] for a in A):,} items graded.\n')
    # blind audits of the English lessons added after the registration (reported apart from the registered studies)
    AD = added_audits()
    if AD:
        w('## Blind audits of the added English lessons (after registration)\n')
        w('613 starter lessons were added on 18 December 2026 so that every field and level has a lesson (decision D65). '
          'Each audit: an AI grader (Claude subagent) reads the rendered lessons with a fixed rubric and no knowledge of which were '
          'changed. "Serious" means a wrong fact, a broken exercise, an unsafe line or text unfit for the level. One serious finding '
          'fails the audit. A failed audit is kept; the findings are fixed and a new sample with a new seed is graded. '
          'Files: `runs/added/audits/` (rubric, sample and grades of each).\n')
        w('| Audit | Lessons graded | No finding | Minor | Serious | Result | Lessons with a serious finding |')
        w('|---|---|---|---|---|---|---|')
        for a in AD:
            w(f"| {a['name']} | {a['n']} | {a['pass']} | {a['minor']} | {a['serious']} | {'PASS' if not a['serious'] else '**FAIL**'} | {', '.join(a['boxes']) or 'none'} |")
        fl = sum(bool(a['serious']) for a in AD)
        w(f'\nIn all: {len(AD)} gradings, {len(AD) - fl} passed, **{fl} failed**; every one of the 613 lessons was graded at least once. '
          'Grading is by AI, not by subject experts.\n')
        json.dump(AD, open('runs/benchmarks/added_audits.json', 'w'), indent=1)
    PA = picture_audits()
    if PA:
        w('## Blind audits of the pictures of the added lessons (after registration)\n')
        w('Each added lesson has a picture of three cards (an icon and a short label). The lesson audits above showed graders the '
          'labels only, never the icons, so on 18 December 2026 all 613 pictures were rendered as images and graded blind by four '
          'AI graders per audit (Claude subagents, about 150 pictures each, a new random order per seed). "Serious" means an icon '
          'that shows a different thing than its label, a wrong label, a wrong order, unreadable text or anything unsuitable for the '
          'age. One serious finding fails the audit; failed audits are kept, everything serious is fixed and all 613 are graded '
          'again with a new seed. Minor findings (a weak or repeated icon) are listed in the grade files. '
          'Files: `runs/added/picture_audits/`.\n')
        w('| Audit | Pictures graded | No finding | Minor | Serious | Result | Lessons with a serious finding |')
        w('|---|---|---|---|---|---|---|')
        for a in PA:
            w(f"| {a['name']} | {a['n']} | {a['pass']} | {a['minor']} | {a['serious']} | {'PASS' if not a['serious'] else '**FAIL**'} | {', '.join(a['boxes']) or 'none'} |")
        fl = sum(bool(a['serious']) for a in PA)
        w(f'\nIn all: {len(PA)} picture audits, {len(PA) - fl} passed, **{fl} failed**. Grading is by AI, not by subject experts.\n')
        json.dump(PA, open('runs/benchmarks/picture_audits.json', 'w'), indent=1)
    # the registered confirmatory fact-check run (D64), from its result file
    if os.path.exists('runs/confirmatory/results_confirmatory.json'):
        R = J('runs/confirmatory/results_confirmatory.json'); c, d, s4 = R['counts'], R['decisions'], R['study4']
        R2 = J('runs/confirmatory/results_confirmatory_2a.json') if os.path.exists('runs/confirmatory/results_confirmatory_2a.json') else None
        if R2: c, d = R2['counts'], R2['decisions']
        RF = J('runs/confirmatory/results_confirmatory_final.json') if os.path.exists('runs/confirmatory/results_confirmatory_final.json') else None
        if RF and not RF.get('models_not_run'): c, d = RF['counts'], RF['decisions']
        else: RF = None
        w('## Registered confirmatory runs (18 December 2026, each run once)\n')
        w('Decisions by the frozen `vidya.study.confirmatory.analyse()`; deviations DEV-1 to DEV-4 written before the run (DECISIONS.md D64; tutor test D67). '
          'Files: `runs/confirmatory/results_confirmatory.json`, `runs/confirmatory/results_confirmatory_2a.json`.\n')
        w('| Test | Count | p | Decision |')
        w('|---|---|---|---|')
        P = d['P1_parts']
        w(f"| P1(a) planted false facts | {c['P1a']['k']} of {c['P1a']['n']:,} | {P['P1a_planted']:.2g} | part of P1 |")
        w(f"| P1(b) sealed ARC false answers | {c['P1b']['k']} of {c['P1b']['n']} | {P['P1b_sealed_ARC']:.3f} | part of P1 |")
        w(f"| **P1 (primary, safety)** | | {d['primary']['P1']['p']:.3f} | {'**holds**' if d['primary']['P1']['reject_h0'] else '**does not hold**'} |")
        if 'P2' in c:
            w(f"| **P2 (primary, tutor: genuine lines wrongly rejected)** | {c['P2']['k']} of {c['P2']['n']} | {d['primary']['P2']['p']:.2g} | {'**holds**' if d['primary']['P2']['reject_h0'] else '**does not hold**'} |")
            w(f"| H3 planted tutor errors caught (secondary) | {c['H3']['k']:,} of {c['H3']['n']:,} caught | {d['secondary']['H3']['p']:.2g} | {'holds' if d['secondary']['H3']['reject_h0'] else 'does not hold'}{'' if RF else ' (interim Holm)'} |")
        else:
            w(f"| P2 (primary, tutor) | | | {d['primary']['P2']['status']} |")
        w(f"| HaluEval false claims (secondary) | {c['halueval']['k']} of {c['halueval']['n']} | {d['secondary']['halueval']['p']:.2g} | {'holds' if d['secondary']['halueval']['reject_h0'] else 'does not hold'} |")
        w(f"| PubHealth false claims (descriptive) | {c['pubhealth']['k']} of {c['pubhealth']['n']} | | no test |")
        w(f"\nTrue facts confirmed (sensitivity, no test): {s4['true_facts']['verified']} of {s4['true_facts']['n']}. Planted facts never seen in development: "
          f"{s4['planted_unseen_in_development']['verified']} of {s4['planted_unseen_in_development']['n']} confirmed. "
          f"{'H5: see the next section.' if RF else 'H5: not run.' if 'P2' in c else 'H3 and H5: not run.'}\n")
        if RF:
            # the registered small-model study (D68): H5 for each model, tutor answers, Study 3; from each model's result file
            M = []
            for f in sorted(RF['inputs']):
                if '/study2c/' in f: M.append(J(f))
            M.sort(key=lambda r: r['started_utc'])
            name = lambda r: r['model_tag'].replace('hf.co/allenai/', '').replace('-Instruct-GGUF', '')
            w('## Registered small-model study (H5 and Study 3; 18 to 25 December 2026, each model run once)\n')
            w('Four small open models on Ollama, temperature 0, one fixed seed, every prompt asked once; frozen code unchanged. '
              'H5 says: for each model, accuracy on the maths items falls as the level rises (one-sided Wald test of the slope; one Holm family '
              'with H3 and HaluEval). Study 3 is estimation only. A prompt without an answer within 600 seconds, or ended by Ollama because the '
              'model repeated itself, counts as an empty answer (deviations DEV-7 and DEV-8, written before the affected results were counted). '
              'The 600-second limit depends on the machine, which other jobs shared at times; see DECISIONS.md D68 and its results addendum. '
              'Files: `runs/confirmatory/results_confirmatory_final.json`, `runs/confirmatory/study2c/`.\n')
            w('| Model | Maths items right | Slope per level | p (one-sided) | H5 (Holm) | Without picture items: slope, p (sensitivity) |')
            w('|---|---|---|---|---|---|')
            for r in M:
                a = r['study2c_accuracy']; k = sum(v['k'] for v in a['by_level'].values()); x = r.get('study2c_h5_without_picture_items', {})
                dec = d['secondary']['H5:' + r['model']]
                w(f"| {name(r)} | {k} of {a['n_items']} | {a['H5_logit_slope_per_level']:+.3f} | {a['H5_p_one_sided']:.2g} | "
                  f"{'supported' if dec['reject_h0'] else '**not supported**'} | {x.get('slope', float('nan')):+.3f}, {x.get('p_one_sided', float('nan')):.2g} |")
            w('')
            w('| Model | Tutor answers in valid JSON | Tutor lines blocked by the rules | Lessons fit to ship (Study 3, exact 95% interval) | Lesson lines passing the citation gate | Prompts without an answer (600 s; ended by Ollama) |')
            w('|---|---|---|---|---|---|')
            for r in M:
                t, s3 = r['study2c_tutor_block_rate'], r['study3_ai_written_lessons']; ls = s3['lessons_shippable']
                w(f"| {name(r)} | {t['valid_json']['k']} of {t['valid_json']['n']} | {t['lines_blocked']['k']} of {t['lines_blocked']['n']} | "
                  f"{ls['k']} of {ls['n']} ({ls['ci95'][0]:.1%} to {ls['ci95'][1]:.1%}) | {s3['lines_passing']['k']} of {s3['lines_passing']['n']} | "
                  f"{r.get('prompts_without_an_answer_in_600_s', 0)}; {r.get('prompts_ended_by_ollama_repeat_guard', 0)} |")
            ns = sum(1 for r in M if d['secondary']['H5:' + r['model']]['reject_h0'])
            w(f"\nH5 is supported for {ns} of {len(M)} models and not supported for {len(M) - ns}. One machine, one run for each model; "
              'nothing here says how other small models or other hardware behave.\n')
    # the registered check of the lesson finder on new searches (plan 6d-3; D72 addenda 1 and 2), from its result files
    if os.path.exists('runs/search/confirmatory_eval.json'):
        FA = J('runs/search/confirmatory_eval.json'); fa = FA['right_lesson_in_top_3']
        pct = lambda v: f"{round(100 * v[0])}% to {round(100 * v[1])}%"
        w('## Registered check of the lesson finder on new searches (25 December 2026, run once)\n')
        w('Plan section 6d-3: 80 searches written after the freeze, the finder not changed before scoring. The lessons were drawn by seed, '
          'a separate AI writer that had not seen the finder wrote the searches, fixed rules decided which were kept, and the set was '
          'committed before the finder was run on it (DECISIONS.md D72 addenda 1 and 2). Measure: the lesson that the search was written '
          f"for is among the first 3 results, on the {FA['lessons']} lessons of the registered build. Files: `data/search/confirmatory_queries.json`, "
          '`runs/search/confirmatory_eval.json`.\n')
        w('| Searches | Old search | Finder without its word list | Finder |')
        w('|---|---|---|---|')
        for k, nm in (('all', 'All'), ('typo', 'Spelling slips'), ('everyday', 'Everyday words'), ('question', 'Questions'), ('prefix', 'Partial words')):
            v = fa[k]
            fin = f"{v['finder']} of {v['n']}" + (f" (exact 95% interval {pct(v['finder_ci95'])})" if k == 'all' else '')
            w(f"| {'**' + nm + '**' if k == 'all' else nm} ({v['n']}) | {v['old']} | {v['no_word_list']} | {'**' + fin + '**' if k == 'all' else fin} |")
        tail = []
        if os.path.exists('runs/search/dev_eval_frozen_build.json'):
            dv = J('runs/search/dev_eval_frozen_build.json')['right_lesson_in_top_3']['all']
            tail.append(f"The development searches, which the finder's author wrote in November, give {dv['finder']} of {dv['n']} on the same build "
                        f"(old search {dv['old']}, without the word list {dv['no_word_list']}).")
        if os.path.exists('runs/search/confirmatory_eval_this_build.json'):
            FT = J('runs/search/confirmatory_eval_this_build.json'); ft = FT['right_lesson_in_top_3']['all']
            tail.append(f"Not the registered measure: the same new searches on the {FT['lessons']:,} English lessons of the starter and added packs of this build "
                        f"give {ft['finder']} of {ft['n']} (exact 95% interval {pct(ft['finder_ci95'])}).")
        tail.append(f"Every miss is listed in the result file ({len(FA['finder_misses'])} on the registered build). The searches were written by an AI, not collected from learners.")
        w('\n' + ' '.join(tail) + '\n')
    # Study 1 of the registered plan (the Atlas; D73 and its addenda), from its result file
    if os.path.exists('runs/confirmatory/study1/result.json'):
        AT = J('runs/confirmatory/study1/result.json'); X = AT['cross_check_data_files']; EV = AT['download']['fetch_report']
        base = AT['primary']; low = AT['sensitivity']; full = X.get('wikimedia_from_10000_articles')
        missing = len(EV['wiki_stat_errors'])
        pc = lambda x: f"{100 * x:.2f}%" if 100 * x >= 0.1 else f"{100 * x:.3g}%"
        sh = lambda v: f"{v['k']:,} of {v['n']:,} ({pc(v['p'])}; {pc(v['ci95'][0])} to {pc(v['ci95'][1])})"
        w('## Registered study: the Free Education Atlas (Study 1; downloaded once and analysed once, 25 December 2026)\n')
        w(f"Plan section 4. Every field, level and living language is one cell: {base['n_cells_total']:,} cells. **The registered result is too low for part of the "
          f"languages:** {missing} of the {EV['wikimedia']['projects']} open Wikimedia editions asked for their article count were refused with \"429 Too Many Requests\" "
          'and count as missing, as the plan says. The registered download program also reads an address that Wikimedia\'s robots.txt disallows; the author allowed this '
          'as an exception for this one program (DECISIONS.md D73 and its addenda). Brackets: exact 95% intervals. Files: `runs/confirmatory/study1/`.\n')
        w('| Measure | Registered result |' + (' Added check: Wikimedia part from its data files |' if full else ''))
        w('|---|---|' + ('---|' if full else ''))
        for k, nm in (('share_cells_structured_open', 'Cells with structured open material'), ('share_cells_any_open', 'Cells with any open material'),
                      ('languages_with_zero_structured_open', 'Living languages with no structured open material'),
                      ('languages_with_structured_ge_25pct', 'Living languages with structured material in at least 25% of their cells (H1)')):
            w(f"| {nm} | {sh(base['primary'][k])} |" + (f" {sh(full['primary'][k])} |" if full else ''))
        h2 = lambda r: f"{r['tests']['H2']['early_only']:,} against {r['tests']['H2']['tertiary_only']:,}"
        w(f"| Languages with structured material for early years only, against bachelor's level only (H2, exploratory) | {h2(base)} |" + (f" {h2(full)} |" if full else ''))
        w('\nThe same measure, "cells with any open material", with one rule changed (plan 4.8): '
          + '; '.join(f"{nm} {sh(low[k]['primary']['share_cells_any_open'])}" for k, nm in (('including_non_commercial', 'non-commercial material included'),
              ('wikimedia_from_1000_articles', 'Wikimedia editions from 1,000 articles'), ('wikimedia_from_100000_articles', 'from 100,000 articles'),
              ('excluding_gutenberg', 'without Project Gutenberg'))) + '.\n')
        if not full:
            w('The added check from Wikimedia\'s data files is not available (DECISIONS.md D73 addenda).\n')
        w('Existing material is not the same as good material, and H1 and H2 are descriptive, without a significance claim (plan 2b, 4.6, 4.7).\n')
    # the full Atlas (exploratory, D75 and its addenda), from its result file; not a registered result
    if os.path.exists('runs/atlas_full/reading_full.json'):
        FA2 = J('runs/atlas_full/reading_full.json'); NM = J('runs/atlas_full/reading_names.json')
        pcf = lambda x: f"{100 * x:.2f}%"
        shf = lambda v: f"{v['k']:,} of {v['n']:,} ({pcf(v['p'])}; {pcf(v['ci95'][0])} to {pcf(v['ci95'][1])})"
        w('## Exploratory: the full Atlas (D75; designed after the registered Atlas was seen, DEV-11)\n')
        w('Each Kiwix package counts only for the subjects its name says it covers, and the sources the author approved on 25 December 2026 '
          'were read once on GitHub: ' + ', '.join(k.replace('_', ' ') for k, v in FA2['sources_read'].items() if v) + '. Not read: '
          + (', '.join(k.replace('_', ' ') for k, v in FA2['sources_read'].items() if not v) or 'none') + ' (its list needs a key). African Storybook gives its languages as numbers without names, so its books count for no language; StoryWeaver ignores the language filter of its list, so only the languages of a sample of 2,000 books count (D75 addenda 4 and 7). '
          'The registered result above stays the answer to the registered questions. Brackets: exact 95% intervals. Files: `runs/atlas_full/`.\n')
        w('| Measure | Full Atlas | With non-commercial material | Wikibooks and Wikiversity subjects from 5 books |')
        w('|---|---|---|---|')
        rows3 = [FA2['full'], FA2['sensitivity_including_non_commercial'], FA2['sensitivity_wikibooks_wikiversity_at_least_5_books']]
        for k, nm in (('share_cells_structured_open', 'Cells with structured open material'), ('share_cells_any_open', 'Cells with any open material'),
                      ('languages_with_zero_structured_open', 'Living languages with no structured open material'),
                      ('languages_with_structured_ge_25pct', 'Living languages with structured material in at least 25% of their cells (as H1)')):
            w(f"| {nm} | " + ' | '.join(shf(r['primary'][k]) for r in rows3) + ' |')
        w('| Languages with structured material for early years only, against bachelor\'s level only (as H2) | '
          + ' | '.join(f"{r['tests']['H2']['early_only']:,} against {r['tests']['H2']['tertiary_only']:,}" for r in rows3) + ' |')
        lv = FA2['full']['per_level_languages_with_structured']
        w('\nLanguages with structured material, by level 0 to 8: ' + ', '.join(f"{lv[str(i)]['k']:,}" for i in range(9)) + '. '
          'Evidence records by source: ' + ', '.join(f"{k.replace('_', ' ')} {v:,}" for k, v in sorted(FA2['records_by_source'].items())) + '. '
          f"Step 1 (package names only) gave {shf(NM['libraries_none']['primary']['share_cells_structured_open'])} to "
          f"{shf(NM['libraries_all']['primary']['share_cells_structured_open'])} structured cells. "
          'Categories of Wikibooks and Wikiversity that the subject table could not match count for no subject; the counts of every unmatched '
          'name are in the result file. Exploratory: no significance claim.\n')
    # Study 4b of the registered plan (cross-check of the England lessons, plan 6d-2; D72), from its summary file
    if os.path.exists('runs/oak/study4b/summary.json'):
        SB = J('runs/oak/study4b/summary.json')
        pc4 = lambda x: f"{100 * x:.2f}%"
        row = lambda nm, v: (f"| {nm} | {v['key_points']:,} | {v['with_1_or_more_other_families']:,} ({pc4(v['share_1_or_more'])}; {pc4(v['ci95_1_or_more'][0])} to "
                             f"{pc4(v['ci95_1_or_more'][1])}) | {v['with_3_or_more_other_families']:,} ({pc4(v['share_3_or_more'])}; {pc4(v['ci95_3_or_more'][0])} to "
                             f"{pc4(v['ci95_3_or_more'][1])}) | {v['with_a_contradiction']:,} |")
        w('## Registered study: cross-check of the England lessons (Study 4b; finished 25 December 2026)\n')
        w('Plan section 6d-2, descriptive: no hypothesis is tested. Each key point of the Oak National Academy lessons was given to the frozen three-source '
          'checker with every source of Oak\'s own family (UK public sector) switched off; the table counts the other publisher families that state the same. '
          f"Key points with a result: {SB['key_points_with_a_result']:,} of {SB['key_points_in_the_lessons']:,}. Brackets: exact 95% intervals. "
          'Files: `runs/oak/crosscheck.jsonl`, `runs/oak/study4b/` (DECISIONS.md D72 and its addenda).\n')
        w('| Key points | Number | At least 1 other family | At least 3 other families | Contradicted |')
        w('|---|---|---|---|---|')
        w(row('All key points', SB['all_key_points']))
        w(row('Different texts', SB['different_texts']))
        for k in sorted(SB['by_key_stage']):
            w(row(k, SB['by_key_stage'][k]))
        for k, v in sorted(SB['by_period'].items()):
            w(row(k[0].upper() + k[1:], v))
        w(f"\nLessons in which every key point has at least one other family (\"official-confirmed\"): {SB['lessons_official_confirmed']:,} of "
          f"{SB['lessons_with_every_key_point_checked']:,}. Lessons with a contradiction: {SB['lessons_with_a_contradiction']:,}. "
          'A key point that no other family states is not shown to be wrong: most key points are teaching sentences that other publishers do not write in the same form.\n')
    # Study 5 of the registered plan (translation check on FLORES-200, plan 6f; D74), from its result file
    if os.path.exists('runs/confirmatory/study5/result.json'):
        R5 = J('runs/confirmatory/study5/result.json')
        T5, L5 = R5['tests'], R5['languages']
        h5a, h5b, mw5 = T5['H5a'], T5['H5b'], T5['within_language_mann_whitney_holm']
        lesson5 = [c for c in L5 if L5[c]['part'] == 'a']
        other5 = [c for c in L5 if L5[c]['part'] == 'b']
        f2 = lambda x: '' if x is None else f"{x:.2f}"
        w('## Registered study: translation check on FLORES-200 (Study 5; finished 26 December 2026)\n')
        w('Plan section 6f. The frozen pipeline of the registered commit translated the FLORES-200 devtest sentences (professional translations, CC BY-SA 4.0): '
          'all 1,012 into each of the 16 app languages and 200 drawn sentences into 184 other languages. A sentence is accepted when every part passes the '
          'automatic checks. Scores: chrF++ against the one human translation (sacreBLEU ' + R5['signatures']['sacrebleu'] + '). '
          'Files: `runs/confirmatory/study5/` (DECISIONS.md D74 and its addenda; the texts themselves are not in the repository).\n')
        w(f"- **H5a** (accepted sentences score higher; one-sided Wilcoxon signed-rank on the 16 per-language differences): W = {h5a['statistic']:.0f}, "
          f"p = {h5a['p']:.6f}, {'supported' if h5a['supported'] else 'not supported'} at alpha 0.05. Languages left out: {len(h5a['languages_left_out'])}.")
        w(f"- **H5b** (every accepted output keeps every number and sign): {h5b['exceptions']} exceptions in {h5b['accepted_outputs']:,} accepted outputs, "
          f"{'holds' if h5b['holds'] else 'fails'}.")
        w(f"- Within each language (one-sided Mann-Whitney U, Holm; secondary): higher for accepted sentences in {sum(v['higher_for_accepted'] for v in mw5.values())} of {len(mw5)}.\n")
        w('| Language | Accepted | chrF++ accepted | chrF++ rejected | Difference | Holm p | chrF++ S1 / S0 on accepted |')
        w('|---|---|---|---|---|---|---|')
        for c in sorted(lesson5, key=lambda c: L5[c]['name']):
            d = L5[c]; s = d['on_accepted_s1_vs_s0']
            w(f"| {d['name']} | {d['accepted']:,} of {d['sentences']:,} ({100 * d['coverage']:.1f}%) | {f2(d['mean_chrfpp_accepted'])} | {f2(d['mean_chrfpp_rejected'])} | "
              f"{d['mean_chrfpp_accepted'] - d['mean_chrfpp_rejected']:+.2f} | {(f"{mw5[c]['p_holm']:.4f}" if mw5[c]['p_holm'] >= 0.0001 else 'under 0.0001')} | {f2(s['s1_chrfpp'])} / {f2(s['s0_chrfpp'])} |")
        D5 = T5['descriptive_other_languages']
        na, ns = sum(L5[c]['accepted'] for c in other5), sum(L5[c]['sentences'] for c in other5)
        w(f"\nOther languages (descriptive): {D5['languages_scored']} scored; {na:,} of {ns:,} sentences accepted ({100 * na / ns:.1f}%); "
          f"accepted sentences have the higher mean chrF++ in {D5['with_a_higher_mean_for_accepted']} of the {D5['with_both_groups']} with both groups; "
          f"numbers and signs lost in accepted outputs: {D5['accepted_exceptions_numbers_and_signs']}. "
          'Santali accepted none, because the frozen script check expects Bengali letters (DEV-10). S0 is the first pass of the frozen code (beam 3, DEV-9). '
          'A sentence that is easy to translate may both pass the checks and score higher: the test shows that accepted sentences score higher, not why.\n')
    # 3-source fact check of the added lessons (frozen verifier, plan rule 6d-5; not the registered confirmatory run)
    if os.path.exists('runs/verify3_added/summary.json'):
        S = J('runs/verify3_added/summary.json')
        f, l = S['facts'], S['lessons']
        w('## 3-source fact check of the added English lessons (after registration)\n')
        w('The frozen verifier (`vidya/verify3.py`, unchanged) with the registered settings, on publisher copies rebuilt on '
          '18 December 2026 (`runs/sources3/`). A fact counts as confirmed only when three independent publisher families '
          'support it and none contradicts it. Reported apart from the registered run (plan rule 6d-5). '
          'Files: `runs/verify3_added/`.\n')
        w('| Measure | Result |')
        w('|---|---|')
        w(f"| Facts confirmed by 3 families | {f['verified']} of {f['n']:,} |")
        w(f"| Facts held (fewer than 3 families) | {f['by_status'].get('held', 0):,} |")
        w(f"| Facts flagged (a source seems to disagree) | {f['by_status'].get('conflict', 0)} |")
        w(f"| Lessons with every fact confirmed (shown to learners) | {l['verified_all_facts']} of {l['n']} |")
        if 'planted' in S:
            p = S['planted']
            w(f"| Planted wrong facts wrongly confirmed (seeded sample) | {p['admitted']} of {p['n']} (one-sided 95% upper bound {p['upper95_admission']:.2%}) |")
        w('')
    # lessons for every open-curriculum topic (D69): blind readings, sample audits, accepted answers, three-source check
    GP = 'scripts/added_content/runs/gaps/'
    if os.path.isdir(GP + 'sweep/grades'):
        def gap_grades(d):
            """ref -> verdict of one reading or audit, and the models its readers reported, from the grade files."""
            v, models = {}, collections.Counter()
            for f in sorted(glob.glob(GP + d + '/grades/*.json')):
                g = J(f); models[g.get('model', '?')] += 1
                for l in g['lessons']: v[l['ref']] = l['verdict']
            return v, models
        cnt = lambda v, refs=None: collections.Counter(v[r] for r in (refs if refs is not None else v))
        READ = [('sweep', 'First reading: every lesson'),
                ('sweep2', 'Second reading: the lessons corrected or moved after the first reading'),
                ('sweep3', 'Third reading, after audit 795 failed: lessons read only once so far, and lessons changed after their last reading'),
                ('sweep3h', 'Second reading of the 55 lessons read apart (note below)'),
                ('sweep3b', 'Re-reading: lessons changed after the third reading'),
                ('sweep3i', 'Re-reading: 25 biology lessons corrected in one separate run (D69, addendum 16)'),
                ('sweep3c', 'Re-reading: lessons changed after the re-reading before'),
                ('sweep3j', 'Re-reading: 13 biology lessons with corrections written by the author')]
        first, _ = gap_grades('sweep')
        w('## Lessons for every open-curriculum topic: blind readings and audits (after registration)\n')
        w(f'{len(first):,} English lessons were written by AI between 18 and 22 December 2026 so that every topic of the open curricula '
          'that were collected has a lesson (decision D69). They are not part of the registered studies and are not shown to learners '
          'until the three-source check further down confirms every fact of a lesson. '
          'Every lesson was read at least once by an AI reader (Claude subagent) with a fixed rubric, blind to what had been changed. '
          '"Serious" means a wrong fact, a broken exercise, an unsafe line or text unfit for the level; "minor" means a small fault '
          'that does not mislead. After each reading every finding, minor ones too, was corrected by fixed rules and by fixer runs, '
          'and what a fixer changed was read again by a new reader. '
          'Files: `scripts/added_content/runs/gaps/` (rubric, order and grades of each reading); rules and results: `DECISIONS.md`, D69.\n')
        w('| Reading | Seed | Lessons read | No finding | Minor | Serious | Reader model |')
        w('|---|---|---|---|---|---|---|')
        GR = []
        for d, what in READ:
            if not os.path.isdir(GP + d + '/grades'): continue
            v, models = gap_grades(d); c = cnt(v)
            seed = J(GP + d + '/order.json').get('seed', '')
            GR.append({'reading': d, 'what': what, 'seed': seed, 'n': len(v), 'pass': c['pass'], 'minor': c['minor'], 'serious': c['serious'], 'models': dict(models)})
            w(f"| {what} | {seed} | {len(v):,} | {c['pass']:,} | {c['minor']:,} | {c['serious']:,} | {', '.join(sorted(models))} |")
        w('\nNote: a reader run and a fixer run on 55 lessons were ended by the model\'s safeguards. By the author\'s decision these 55 were '
          'from then on read and corrected by another model (claude-sonnet-5-6), one of them by the author by hand. Work on which a run '
          'is stopped is given to nobody else unless the author decides so for that case (D69, addenda 15 and 16). A reading is one '
          'reader\'s judgment for each lesson; readers, writers and fixers are of one model family, and no subject expert has read the lessons.\n')
        AU = []
        PART = {'A': 'A: random draw from all offered lessons', 'B': 'B: lessons changed after their last reading',
                'C': 'C: lessons that touch on safety', 'D': 'D: the 55 lessons read apart (read by claude-sonnet-5-6)'}
        for seed in sorted(int(os.path.basename(x)[5:]) for x in glob.glob(GP + 'audit[0-9]*') if os.path.basename(x)[5:].isdigit()):
            a = f'audit{seed}'; st = J(GP + a + '/strata.json'); v, _ = gap_grades(a)
            if os.path.isdir(GP + a + 'd/grades'): v.update(gap_grades(a + 'd')[0])
            parts = [(k, st[k]) for k in 'ABCD' if isinstance(st.get(k), list)]
            tt = collections.Counter()
            for k, refs in parts:
                c = cnt(v, refs); tt.update(c)
                AU.append({'seed': seed, 'part': k, 'n': len(refs), 'pass': c['pass'], 'minor': c['minor'], 'serious': c['serious']})
            AU.append({'seed': seed, 'part': 'all', 'n': sum(tt.values()), 'pass': tt['pass'], 'minor': tt['minor'], 'serious': tt['serious'],
                       'result': 'PASS' if not tt['serious'] else 'FAIL', 'drawn_utc': st.get('drawn_utc', ''), 'pools': st.get('pools', {})})
        if AU:
            w('### Sample audits of these lessons\n')
            w('An audit is a fresh blind reading of a seeded sample by new reader runs with the same rubric. The sample is drawn and '
              'committed before a reader starts. **One serious finding in any part fails the audit.** A failed audit is kept; every '
              'finding is corrected, the kind of fault is looked for in all lessons, and a new sample is drawn with the next seed.\n')
            w('| Audit (seed) | Part | Lessons read | No finding | Minor | Serious | Result |')
            w('|---|---|---|---|---|---|---|')
            for r in AU:
                res = '' if r['part'] != 'all' else ('PASS' if r['result'] == 'PASS' else '**FAIL**')
                w(f"| {r['seed']} | {PART.get(r['part'], 'all parts')} | {r['n']:,} | {r['pass']:,} | {r['minor']:,} | {r['serious']} | {res} |")
            allr = [r for r in AU if r['part'] == 'all']; fl2 = sum(r['result'] == 'FAIL' for r in allr)
            last = allr[-1]; la = [r for r in AU if r['seed'] == last['seed'] and r['part'] == 'A'][0]
            w(f"\nIn all: {len(allr)} sample audits, {len(allr) - fl2} passed, **{fl2} failed**. "
              + (f"In the last audit (seed {last['seed']}) no lesson of {la['n']} in part A was serious, so the share of lessons with a serious fault "
                 f"among all offered lessons is below {3 / la['n']:.2%} with 95% confidence (one-sided, rule of three); that is a bound, not zero. "
                 f"In part A {la['minor']} of {la['n']} lessons ({la['minor'] / la['n']:.1%}) had a minor finding. The findings of the sample were "
                 'corrected afterwards; lessons outside the sample can still carry such small faults.\n' if last['result'] == 'PASS' and not la['serious'] else '\n'))
        if os.path.exists(GP + 'alts/result.json'):
            ar = J(GP + 'alts/result.json')['counts']; items = J(GP + 'alts/items.json'); order = J(GP + 'alts/order.json')
            n_alt = sum(len(x.split('|')) - 1 for it in items for x in re.findall(r'\[\[(.*?)\]\]', it['text']))
            w('### Check of every accepted answer\n')
            w('Three of the four serious findings of audit 795 were of one kind: an extra accepted answer that does not make a correct '
              'sentence in its blank. So every accepted answer was written into its sentence and read by two AI readers in different '
              f"orders (seed {order.get('seed', '')}); an answer that either reader marked was removed. The key term itself always stays.\n")
            w('| Measure | Result |')
            w('|---|---|')
            w(f"| Accepted answers read (besides the key terms) | {n_alt:,} on {len(items):,} facts in {len({it['ref'] for it in items}):,} lessons |")
            w(f"| Sheets read (each item on two sheets) | {len(order.get('sheets', {}))} |")
            w(f"| Lines marked by both readers | {ar['lines_marked_by_both']:,} |")
            w(f"| Lines marked by one reader | {ar['lines_marked_by_one']:,} |")
            w(f"| Accepted answers removed | {ar['accepted_answers_removed']:,} in {ar['lessons_changed']:,} lessons |")
            w(f"| Lessons where a reader marked the line with the key term (sentence then corrected by a fixer) | {ar['lessons_with_a_marked_key_term_line']} |")
            w('')
        json.dump({'readings': GR, 'audits': AU}, open('runs/benchmarks/gap_lesson_readings.json', 'w'), indent=1)
    if os.path.exists('runs/verify3_gaps/summary.json'):
        S = J('runs/verify3_gaps/summary.json'); f, l = S['facts'], S['lessons']
        w('### Three-source check of these lessons\n')
        w('Every fact of these lessons was put to the frozen three-source verifier (the same program, settings and rule as for the '
          'registered run): a fact is confirmed only when at least three independent publisher families support it and none contradicts '
          'it. A lesson is shown to learners only when every one of its facts is confirmed. The design was written down before any '
          'result (D69, addendum 19). Files: `runs/verify3_gaps/`.\n')
        w('| Measure | Result |')
        w('|---|---|')
        w(f"| Facts confirmed by 3 families | {f['verified']:,} of {f['n']:,} |")
        w(f"| Facts held (fewer than 3 families) | {f['by_status'].get('held', 0):,} |")
        w(f"| Facts flagged (a source seems to disagree) | {f['by_status'].get('conflict', 0):,} |")
        w(f"| Lessons with every fact confirmed (shown to learners) | {l['verified_all_facts']:,} of {l['n']:,} |")
        if 'planted' in S:
            p = S['planted']
            w(f"| Planted wrong facts wrongly confirmed (seeded sample) | {p['admitted']} of {p['n']} (one-sided 95% upper bound {p['upper95_admission']:.2%}) |")
        fs = f.get('publisher_families_supporting') or {}
        if fs:
            w(f"| Facts supported by no publisher family, by 1, by 2, by 3 or more | {fs.get('0', 0):,}, {fs.get('1', 0):,}, {fs.get('2', 0):,}, {fs.get('3 or more', 0):,} |")
        pubs = S.get('publishers') or []
        dead = [x['publisher'] for x in pubs if x['asked'] and x['error'] == x['asked']]
        if pubs:
            w(f"| Publishers that could answer | {len(pubs) - len(dead)} of {len(pubs)}" + (f" (no usable copy: {', '.join(dead)})" if dead else '') + ' |')
        rn = S.get('run') or {}
        if rn.get('highest_facts_in_one_clock_minute'):
            w(f"| Most facts checked in one clock minute, and in any 60 seconds (one live publisher allows 85 searches a minute) | {rn['highest_facts_in_one_clock_minute']['facts']}, {rn.get('highest_facts_in_any_60_seconds', '')} |")
        dq, dc = S.get('dropped_requests') or {}, S.get('dropped_requests_checked_again') or {}
        for which, label in (('real', 'facts of the lessons'), ('planted', 'planted wrong facts')):
            if which in dq:
                n_bad = sum(v for v in dq[which].values() if isinstance(v, int))
                again = dc.get(which) or {}
                w(f"| Live searches that got no answer, {label} | {n_bad}" + (f"; facts checked a second time {again.get('n', 0)}, status changed {again.get('status_changed', 0)}" if again else '') + ' |')
        ch = S.get('lessons_changed_after_the_run') or {}
        if ch:
            w(f"| Lessons changed after the check (picture labels corrected) and their facts checked again | {ch['lessons']} lessons, {ch['facts_checked_again']} facts; fact texts changed {ch['fact_texts_changed']}, status changed {ch['status_changed']} |")
        w('')
        w('A confirmed fact has support from three publisher families. "Held" does not mean wrong: the saved sources did not state '
          'the fact in words the verifier could match. A lesson with a held fact stays hidden from learners until a named expert '
          'approves it in the app.\n')
        if l.get('by_level'):
            names = ['Early childhood', 'Primary', 'Lower secondary', 'Upper secondary', 'Post-secondary', 'Short tertiary', "Bachelor's", "Master's", 'Doctorate']
            w('| Level (ISCED) | Lessons | Every fact confirmed |')
            w('|---|---|---|')
            for k, v in sorted(l['by_level'].items(), key=lambda x: int(x[0])):
                w(f"| {k}: {names[int(k)] if int(k) < len(names) else ''} | {v['n']:,} | {v['verified']:,} |")
            w('')
    # other benchmarks
    w('## Other benchmarks\n')
    w('| Benchmark | Result | Date | File |')
    w('|---|---|---|---|')
    def row(name, res, date, f): w(f'| {name} | {res} | {date} | `{f}` |')
    try:
        m = J('runs/benchmarks/maths_second_solver.json')
        row('Maths answers checked by a second, independent solver', f"{m['agree']:,} of {m['questions']:,} agree, {m['disagree']} disagree", m.get('date_utc', '')[:10], 'runs/benchmarks/maths_second_solver.json')
    except (OSError, KeyError): pass
    try:
        p = J('runs/benchmarks/privacy_integrity.json'); c = p['checks']
        row('Privacy and integrity (B1 to B4)', f"requests to other hosts: {p['B1_external_requests']}; tampered pack refused: {c['B2_tampered_refused']}; learner name in plain storage: {p['B4_name_found_in_plain_storage']}", p.get('date_utc', '')[:10], 'runs/benchmarks/privacy_integrity.json')
    except (OSError, KeyError): pass
    try:
        a = J('runs/a11y_audit/results.json')
        row(f"Accessibility ({a['tool']}, {a['rules']})", f"{a['screens']} screens, {a['violations_total_nodes']} violations", a.get('utc_time', '')[:10], 'runs/a11y_audit/results.json')
    except (OSError, KeyError): pass
    try:
        r = J('runs/responsive/results.json')['summary']
        row('Screen sizes (phone to desktop, 3 languages incl. right-to-left)', f"{r['screens_checked']} screens; no sideways scroll {r['no_sideways_scroll']}; buttons under 40 px {r['buttons_under_40px_total']}; passed {r['passed']}", '', 'runs/responsive/results.json')
    except (OSError, KeyError): pass
    try:
        p = J('runs/perf/current.json'); s = p['slow_network_first_visit']
        row(f"Speed ({p['device']}, slow network, first visit)", f"first screen {s['first_screen_ms']:,} ms, lesson {s['lesson_ms']} ms, {s['first_visit_bytes']:,} bytes", '', 'runs/perf/current.json')
    except (OSError, KeyError): pass
    # D71: the same measurement for the release and for the app that was live from 18 to 25 Dec 2026, and what each saves at install
    perf_builds = (('current', 'this build'), ('release_0.1.0_again', 'release 0.1.0, measured again on the same day'),
                   ('main_46d8f4e', 'the app on `main` from 18 Dec 2026'), ('release_0.1.0', 'release 0.1.0 as stored on 17 Dec 2026'))
    try:
        parts = []
        for label, name in perf_builds:
            if os.path.exists(f'runs/perf/{label}.json') and (label != 'current' or os.path.exists('runs/perf/release_0.1.0.json')):
                f = J(f'runs/perf/{label}.json'); a, b = f['slow_network_first_visit'], f['no_network_limit']
                parts.append(f"{name}: first screen {a['first_screen_ms']:,} ms, {a['first_visit_bytes']:,} bytes in {a['requests']} requests on the slow network; "
                             f"{b['first_visit_bytes']:,} bytes in {b['requests']} requests with no network limit")
        if parts:
            row('First visit until a lesson is open, three builds (same simulated phone)', '<br>'.join(parts), '', 'runs/perf/')
    except (OSError, KeyError): pass
    try:
        il = J('runs/perf/install_list.json')['builds']
        names = (('current', 'this build'), ('main_46d8f4e', 'the app on `main` from 18 Dec 2026'), ('release_0.1.0', 'release 0.1.0'))
        parts = [f"{n}: {il[k]['files']} files, {il[k]['bytes']:,} bytes, {il[k]['bytes_gzip']:,} compressed" for k, n in names if k in il]
        if parts:
            row('Files saved at install, kept for use without internet (D71)', '<br>'.join(parts), '', 'runs/perf/install_list.json')
    except (OSError, KeyError): pass
    try:
        sd = J('runs/search/dev_eval.json'); s = sd['right_lesson_in_top_3']['all']
        row(f"Search, development set: right lesson in the top 3 (80 searches written by the finder's author; this build, {sd['lessons']:,} lessons)",
            f"{s['finder']} of {s['n']} (old search {s['old']}). New searches: see the registered check above", '', 'runs/search/dev_eval.json')
    except (OSError, KeyError): pass
    w('\n![Minutes of the final translation pass per language](docs/figures/f13_build_minutes.png)\n')
    w('\nCharts are drawn from the same result files by `python3 scripts/benchmark_charts.py`.\n')
    w('\nSide-by-side facts with Kolibri and Kiwix (no ranking): `runs/benchmarks/offline_comparison.md`. What the infrastructure is and what was measured: `INFRASTRUCTURE.md`.\n')
    course_audits(w)
    w('## Known limits\n')
    w('- All translation grading is by AI. No native speaker has checked any language; lists of words for native speakers are in `review/native/`.')
    w('- Benchmarks with an older date were measured before all 16 languages were finished and are re-run before each release.')
    if os.path.exists('runs/benchmarks/gap_lesson_readings.json'):
        ga = [r for r in J('runs/benchmarks/gap_lesson_readings.json')['audits'] if r['part'] == 'A']
        if ga:
            w('- The lessons for open-curriculum topics were drafted, read and corrected by AI models of one family; no subject expert has '
              f"read them. In the last sample audit {ga[-1]['minor']} of {ga[-1]['n']} randomly drawn lessons still had a small fault.")
    if os.path.exists('runs/verify3_gaps/summary.json'):
        S2 = J('runs/verify3_gaps/summary.json')
        w(f"- The three-source check confirmed {S2['facts']['verified']:,} of {S2['facts']['n']:,} facts of those lessons. A fact that is held "
          'is not shown to be wrong: the saved sources did not state it in words the verifier could match. '
          f"{S2['lessons']['verified_all_facts']:,} of {S2['lessons']['n']:,} of those lessons are shown to learners; the others wait for a named expert.")
    w('- Open problems and their state: `ISSUES.md`.')
    open('BENCHMARKS.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('BENCHMARKS.md:', tot, 'translation audits,', fl_translation, 'failed')


if __name__ == '__main__':
    main()
