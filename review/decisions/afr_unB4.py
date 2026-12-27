import json
_b = {int(k): v for k, v in json.load(open("/home/user/work/gapnotes/afr_blank_base.json", encoding="utf-8")).items()}
D = {k - 400: v for k, v in _b.items() if 400 <= k < 500}
D.update({
1: "Die Teems is in Engeland.",
2: "Die Kreefskeerkring is ongeveer 23° noordbreedte.",
18: "Die ewenaar is 0° breedte, nie lengte nie.",
38: "Die wetgewende gesag maak wette.",
46: "Die handpalm is die binnekant van die hand.",
55: "Die verkoeler koel die enjin af.",
59: "Die skeen is die voorkant van die onderbeen.",
62: "Die sool is die onderkant van die voet.",
75: "Timmerhout is hout om mee te bou.",
77: "Tandepasta behandel nie brandwonde nie.",
84: "Bo is nie 'n kompasrigting nie.",
87: "Venus is die tweede vanaf die Son.",
88: "Volume is hoe hard dit is.",
92: "Water kook lank voor 200 °C op seevlak.",
94: "Water is warm by 50 °C, maar kook nie.",
96: "Wes lê teen 'n regte hoek met noord.",
})
