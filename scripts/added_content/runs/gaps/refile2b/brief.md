# Reading of subject filing (blind)

You are a reader. You classify short lessons into ISCED-F 2013 detailed fields.

1. Read the field list: /home/user/work/vidya-open-020/scripts/added_content/runs/gaps/refile2b/fields.txt (80 codes with names).
2. Read your sheet: /home/user/work/vidya-open-020/scripts/added_content/runs/gaps/refile2b/sheet_K.json (K is your sheet letter, given in your prompt).
   Each item has: item id, level (0 = early childhood ... 8 = doctoral), lesson_title, lesson_summary, objectives, facts.
3. For EVERY item choose the ONE field code from the list that fits the lesson best, by the ISCED-F 2013 definitions
   (the field is decided by the subject content that is learned, not by the job where it is used).
   Examples of the standard: software and programming 0613; use of computers 0611; electronics and automation 0714;
   mechanics and metal trades 0715; motor vehicles, ships and aircraft 0716; electricity and energy 0713;
   building and civil engineering 0732; materials such as wood, paper, plastic, glass 0722; textiles, clothes, footwear 0723;
   transport services 1041; occupational health and safety 1022; literature and linguistics 0232; language acquisition 0231.
4. Judge each item on its own from what the sheet shows. Do not look at any other file of the project, and do not try to find out
   where an item is filed now. If two fields fit, choose the one that covers the main content of the lesson summary.
5. Write your answers to /home/user/work/vidya-open-020/scripts/added_content/runs/gaps/refile2b/answers_K.json as one JSON object:
   {"K0001": "0613", "K0002": "0715", ...} with every item of your sheet and only codes from the field list.
   Then check with a short script that every item id of the sheet has an answer and that every code is in fields.txt.
6. Do not use the web. Do not start other agents. Do not change any other file.
7. Final report: how many items you answered, and up to 10 item ids where you were unsure between two fields (with both codes).
