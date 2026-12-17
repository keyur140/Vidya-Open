import sys, json; sys.path.insert(0, '/home/user/work/review/decisions'); from arb_gloss import G
X = {"physiotherapy": "العلاج الطبيعي", "pigment": "الصبغة", "play-based": "القائم على اللعب", "poetry": "الشعر",
"points and a best-fit line": "نقاط وخط أفضل مطابقة", "pour": "اسكب", "preschool": "مرحلة ما قبل المدرسة",
"product, price and promotion (with place, the four Ps)": "المنتج والسعر والترويج (ومع المكان تكتمل عناصر المزيج التسويقي الأربعة)",
"quarter: 1": "الربعية: 1", "radiator": "المشعاع (الرادياتير)", "radiotherapy": "العلاج الإشعاعي", "rain": "المطر",
"rainfall": "كمية الأمطار", "resolution": "الدقة", "retrieval": "الاسترجاع", "rinse": "اشطف", "router": "الموجِّه (الراوتر)",
"rumour": "شائعة", "résumé": "السيرة الذاتية", "safe first": "الأمان أولًا", "saw": "المنشار", "seam": "الدرز",
"shutter": "الغالق", "sit, crawl, walk": "الجلوس، الحبو، المشي", "sole": "باطن القدم", "spreadsheet": "جدول البيانات",
"steam-powered factory": "مصنع يعمل بالبخار", "substitution": "التعويض", "summative": "ختامي", "sweets": "الحلوى",
"tendon": "الوتر", "the beat": "النبض", "the volume": "شدة الصوت", "thermometer": "مقياس الحرارة", "timber": "الأخشاب",
"title": "العنوان", "toys · games": "الألعاب · ألعاب الطاولة", "trophy": "الكأس", "turn_right()": "turn_right()",
"twice": "مرتين", "tyre": "الإطار", "upside down": "مقلوبًا رأسًا على عقب", "warranty": "الضمان", "whole: 4": "الكاملة: 4",
"wrench": "مفتاح الربط", "zoology": "علم الحيوان"}
X.update(G)
todo = json.load(open('/home/user/work/review/arb_failedB_p6.json', encoding='utf-8'))[600:700]
D = {i: X[e] for i, (e, t) in enumerate(todo) if e in X}
