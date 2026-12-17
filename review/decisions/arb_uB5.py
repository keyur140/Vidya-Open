import sys, json; sys.path.insert(0, '/home/user/work/review/decisions'); from arb_gloss import G
X = {"census": "التعداد السكاني", "chisel": "الإزميل", "chores": "الأعمال المنزلية", "circuit": "الدائرة الكهربائية",
"colouring": "الملوّن", "combustion": "الاحتراق", "comics": "القصص المصوّرة", "compound": "المركّبة", "confidentiality": "السرّية",
"conservation": "حفظ", "craft": "حرفة يدوية", "curiosity": "الفضول", "debugging": "تصحيح الأخطاء", "deciduous": "متساقطة الأوراق",
"dialysis": "الغسيل الكلوي", "disinfection": "التطهير", "ember": "جمرة", "excavator": "الحفّارة", "fable": "حكاية خرافية",
"fee": "رسم", "filtration": "الترشيح", "fins": "الزعانف", "fizzy drinks": "المشروبات الغازية", "for": "for", "fungi": "الفطريات",
"fuse box": "صندوق المصهرات", "germinates": "تنبت", "gills": "الخياشيم", "guideline": "إرشاد", "hem": "الكفّة (الثنية)",
"hyp": "الوتر", "ice directly": "الثلج مباشرة", "immune": "المناعي", "infant": "رضيع", "insulator": "عازلة", "inventory": "البضاعة المخزّنة",
"joule": "الجول", "kindergarten": "روضة الأطفال", "labelling": "بطاقة البيانات", "larger": "أكبر", "lava (surface)": "الحمم (على السطح)",
"legislature": "التشريعية", "livestock": "الماشية", "magma (underground)": "الصهارة (تحت الأرض)", "management": "الإدارة",
"mark": "الدرجة", "measure, pin, sew": "قِس، ثبّت بالدبابيس، خِط", "metre": "المتر", "milestone": "معلَم", "monitor": "الشاشة",
"move_forward()": "move_forward()", "multiplication first": "الضرب أولًا", "not brushing": "عدم تفريش الأسنان",
"nuclear energy": "الطاقة النووية", "offer": "إيجاب", "opp": "المقابل", "optician": "اختصاصي البصريات", "ore": "خام",
"palm": "راحة اليد", "petal": "البتلة", "petrol engines": "محركات البنزين"}
X.update(G)
todo = json.load(open('/home/user/work/review/arb_failedB_p6.json', encoding='utf-8'))[500:600]
D = {i: X[e] for i, (e, t) in enumerate(todo) if e in X and e != "for"}
