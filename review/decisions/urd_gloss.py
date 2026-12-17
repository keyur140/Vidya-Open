# Urdu glossary words for the frames (TIM / WDM / WWM); one word per English headword, kept consistent with the store.
G = {'alarm': 'الارم', 'armistice': 'عارضی صلح', 'bark': 'چھال', 'brittle': 'بھربھرا', 'canopy': 'درختوں کی چھتری', 'carbon dioxide': 'کاربن ڈائی آکسائیڈ',
 'character': 'کردار', 'chill': 'ٹھنڈا کرنا', 'choice': 'انتخاب', 'chunk': 'ٹکڑی', 'civilian': 'عام شہری', 'compass': 'قطب نما', 'compound interest': 'مرکب سود',
 'concrete': 'ٹھوس', 'conifer': 'مخروطی درخت', 'contract': 'معاہدہ', 'crease': 'شکن', 'custom': 'رسم', 'decomposer': 'تحلیل کنندہ', 'denature': 'ساخت بگڑنا',
 'dignity': 'وقار', 'empathy': 'ہمدردی', 'evaporation': 'تبخیر', 'exhaust': 'اخراج', 'expense': 'خرچ', 'explore': 'کھوج لگانا', 'friction': 'رگڑ',
 'goggles': 'حفاظتی عینک', 'hazard': 'خطرہ', 'headline': 'سرخی', 'helmet': 'ہیلمٹ', 'hemisphere': 'نصف کرہ', 'honest': 'دیانت دار', 'hygiene': 'صفائی ستھرائی',
 'kind': 'مہربان', 'longitude': 'طول بلد', 'magma': 'میگما', 'misconception': 'غلط فہمی', 'needle': 'سوئی', 'non-living': 'بے جان', 'output': 'آؤٹ پٹ',
 'packet': 'پیکٹ', 'palette': 'رنگوں کی تختی', 'pedagogy': 'علمِ تدریس', 'perspective': 'تناظر', 'pictorial': 'تصویری', 'pliers': 'پلاس', 'plot': 'پلاٹ',
 'pond': 'تالاب', 'precipitation': 'ترسیب', 'pyramid': 'ہرم', 'recall': 'یاد کرنا', 'rehabilitation': 'بحالی', 'rehearsal': 'دہرائی', 'remedy': 'علاج',
 'reorder': 'دوبارہ منگوانا', 'rhythm': 'ردھم', 'scaffold': 'مچان', 'screening': 'جالی سے چھاننا', 'seat belt': 'سیٹ بیلٹ', 'sediment': 'تلچھٹ',
 'spaced practice': 'وقفے دار مشق', 'steady state': 'مستحکم حالت', 'stitch': 'ٹانکا', 'stretch': 'کھنچاؤ', 'substrate': 'سبسٹریٹ', 'tidy': 'چیزیں سمیٹنا',
 'toddler': 'چلنا سیکھتا بچہ', 'tooth decay': 'دانتوں کی خرابی', 'traffic': 'ٹریفک', 'use-by date': 'استعمال کی آخری تاریخ', 'vanishing point': 'غائب ہونے کا نقطہ',
 'vital signs': 'اہم جسمانی علامات', 'vitamin': 'وٹامن', 'yield': 'پیداوار'}
TIM = lambda w: "یہ “" + G[w] + "” کا مطلب ہے۔"
WDM = lambda w: "“" + G[w] + "” کا کیا مطلب ہے؟"
