import json
_b = {int(k): v for k, v in json.load(open("/home/user/work/gapnotes/afr_blank_base.json", encoding="utf-8")).items()}
D = {k - 500: v for k, v in _b.items() if 500 <= k < 600}
D.update({
0: "Groothandel is om in grootmaat aan ander besighede te verkoop.",
1: "Wildlewe is diere wat in die natuur leef.",
4: "Dierkunde bestudeer diere.",
9: "agtiende",
17: "neutron",
18: "kleuterskool",
19: "honderd",
21: "fisioterapie",
23: "verslaggewer",
24: "résumé",
28: "twee keer",
29: "nul",
})
