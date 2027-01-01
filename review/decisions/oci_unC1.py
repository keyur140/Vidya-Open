import json
D = {int(k): v for k, v in json.load(open("/home/user/work/review/oci_gapauto_1.json", encoding="utf-8")).items()}
D.update({
22: "Los iranges son una bona font de vitamina _____.",
40: "L'ensenhament que passa dels objèctes als imatges puèi als simbòls s'apèla l'apròchi concret-imatjat-_____.",
48: "Las Nacions Unidas foguèron fondadas en _____.",
})
