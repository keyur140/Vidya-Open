# Vidya Open: hand-written translations of the shortest interface words (Home, Back, Save...)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Why this file exists: a translation model cannot know that "Home" on a button means "start page", not "house".
One- and two-word buttons are therefore translated from this word list, and only longer text goes to the model.

Honest note on origin: this word list was drafted by an AI assistant (Claude, by Anthropic) and has NOT yet been checked
by native speakers. Confidence is higher for widely used languages and lower for Pashto, Hausa and Amharic, where only
the most common words are given and the rest are left to the translation model or to English. Every entry is marked
"glossary" in the generated interface files so reviewers can find and correct it."""

TERMS = ["Home", "Back", "Settings", "Language", "Save", "Cancel", "OK", "Check", "Next", "Lesson", "Lessons", "Subject", "Subjects",
         "Test", "Practice", "Mixed practice", "Flashcards", "Certificate", "Certificates", "Score", "Level", "Name", "Age group", "Adult",
         "Answer", "Your answer", "Hint", "Story", "Picture", "Example", "Worked example", "Search", "Continue", "Start", "Progress",
         "Learner", "Teacher view", "About", "Data", "Standard", "Easy words", "More depth", "Mastered", "Great job!", "Keep going!",
         "Again", "Retake", "Passed!", "Thinking…", "Error", "Calculator", "Dark mode", "Large text", "High contrast", "Early childhood",
         "Primary", "Lower secondary", "Upper secondary", "Vocational", "Doctorate", "Yes", "No", "Close", "Menu"]

FULL = {
    "hin": ["होम", "वापस", "सेटिंग्स", "भाषा", "सहेजें", "रद्द करें", "ठीक है", "जाँचें", "आगे", "पाठ", "पाठ", "विषय", "विषय",
            "परीक्षा", "अभ्यास", "मिश्रित अभ्यास", "फ़्लैशकार्ड", "प्रमाणपत्र", "प्रमाणपत्र", "अंक", "स्तर", "नाम", "आयु वर्ग", "वयस्क",
            "उत्तर", "आपका उत्तर", "संकेत", "कहानी", "चित्र", "उदाहरण", "हल किया हुआ उदाहरण", "खोजें", "जारी रखें", "शुरू करें", "प्रगति",
            "शिक्षार्थी", "शिक्षक दृश्य", "परिचय", "डेटा", "सामान्य", "आसान शब्द", "और गहराई", "महारत हासिल", "बहुत बढ़िया!", "लगे रहो!",
            "फिर से", "दोबारा दें", "उत्तीर्ण!", "सोच रहा हूँ…", "त्रुटि", "कैलकुलेटर", "डार्क मोड", "बड़े अक्षर", "उच्च कंट्रास्ट", "प्रारंभिक बाल्यावस्था",
            "प्राथमिक", "निम्न माध्यमिक", "उच्च माध्यमिक", "व्यावसायिक", "डॉक्टरेट", "हाँ", "नहीं", "बंद करें", "मेनू"],
    "spa": ["Inicio", "Atrás", "Ajustes", "Idioma", "Guardar", "Cancelar", "Aceptar", "Comprobar", "Siguiente", "Lección", "Lecciones", "Materia", "Materias",
            "Prueba", "Práctica", "Práctica mixta", "Tarjetas de repaso", "Certificado", "Certificados", "Puntuación", "Nivel", "Nombre", "Grupo de edad", "Adulto",
            "Respuesta", "Tu respuesta", "Pista", "Cuento", "Imagen", "Ejemplo", "Ejemplo resuelto", "Buscar", "Continuar", "Empezar", "Progreso",
            "Estudiante", "Vista del docente", "Acerca de", "Datos", "Estándar", "Palabras fáciles", "Más a fondo", "Dominado", "¡Muy bien!", "¡Sigue así!",
            "Otra vez", "Repetir", "¡Aprobado!", "Pensando…", "Error", "Calculadora", "Modo oscuro", "Texto grande", "Alto contraste", "Primera infancia",
            "Primaria", "Secundaria baja", "Secundaria alta", "Formación profesional", "Doctorado", "Sí", "No", "Cerrar", "Menú"],
    "arb": ["الرئيسية", "رجوع", "الإعدادات", "اللغة", "حفظ", "إلغاء", "موافق", "تحقّق", "التالي", "درس", "الدروس", "مادة", "المواد",
            "اختبار", "تدريب", "تدريب متنوع", "بطاقات تعليمية", "شهادة", "الشهادات", "النتيجة", "المستوى", "الاسم", "الفئة العمرية", "بالغ",
            "الإجابة", "إجابتك", "تلميح", "قصة", "صورة", "مثال", "مثال محلول", "بحث", "متابعة", "ابدأ", "التقدّم",
            "المتعلّم", "عرض المعلّم", "حول", "البيانات", "عادي", "كلمات سهلة", "تعمّق أكثر", "أتقنته", "أحسنت!", "واصل!",
            "مرة أخرى", "أعد الاختبار", "نجحت!", "جارٍ التفكير…", "خطأ", "آلة حاسبة", "الوضع الداكن", "نص كبير", "تباين عالٍ", "الطفولة المبكرة",
            "الابتدائي", "الإعدادي", "الثانوي", "مهني", "الدكتوراه", "نعم", "لا", "إغلاق", "القائمة"],
    "fra": ["Accueil", "Retour", "Paramètres", "Langue", "Enregistrer", "Annuler", "OK", "Vérifier", "Suivant", "Leçon", "Leçons", "Matière", "Matières",
            "Test", "Entraînement", "Entraînement mixte", "Cartes mémoire", "Certificat", "Certificats", "Score", "Niveau", "Nom", "Tranche d'âge", "Adulte",
            "Réponse", "Ta réponse", "Indice", "Histoire", "Image", "Exemple", "Exemple résolu", "Rechercher", "Continuer", "Commencer", "Progrès",
            "Apprenant", "Vue enseignant", "À propos", "Données", "Standard", "Mots simples", "Plus en détail", "Maîtrisé", "Bravo !", "Continue !",
            "Encore", "Repasser", "Réussi !", "Réflexion…", "Erreur", "Calculatrice", "Mode sombre", "Grand texte", "Contraste élevé", "Petite enfance",
            "Primaire", "Premier cycle du secondaire", "Second cycle du secondaire", "Professionnel", "Doctorat", "Oui", "Non", "Fermer", "Menu"],
    "cmn": ["首页", "返回", "设置", "语言", "保存", "取消", "确定", "检查", "下一步", "课", "课程", "科目", "科目",
            "测试", "练习", "混合练习", "抽认卡", "证书", "证书", "得分", "级别", "姓名", "年龄段", "成人",
            "答案", "你的答案", "提示", "故事", "图片", "例子", "例题详解", "搜索", "继续", "开始", "进度",
            "学习者", "教师视图", "关于", "数据", "标准", "简单说法", "更深入", "已掌握", "做得好！", "继续加油！",
            "再来一次", "重考", "通过了！", "思考中…", "错误", "计算器", "深色模式", "大字体", "高对比度", "幼儿阶段",
            "小学", "初中", "高中", "职业教育", "博士", "是", "否", "关闭", "菜单"],
    "ben": ["হোম", "পিছনে", "সেটিংস", "ভাষা", "সংরক্ষণ করুন", "বাতিল", "ঠিক আছে", "যাচাই করুন", "পরবর্তী", "পাঠ", "পাঠ", "বিষয়", "বিষয়",
            "পরীক্ষা", "অনুশীলন", "মিশ্র অনুশীলন", "ফ্ল্যাশকার্ড", "সনদ", "সনদ", "স্কোর", "স্তর", "নাম", "বয়সের দল", "প্রাপ্তবয়স্ক",
            "উত্তর", "তোমার উত্তর", "ইঙ্গিত", "গল্প", "ছবি", "উদাহরণ", "সমাধান করা উদাহরণ", "অনুসন্ধান", "চালিয়ে যান", "শুরু করুন", "অগ্রগতি",
            "শিক্ষার্থী", "শিক্ষকের ভিউ", "সম্পর্কে", "ডেটা", "সাধারণ", "সহজ শব্দ", "আরও গভীরে", "আয়ত্ত হয়েছে", "খুব ভালো!", "চালিয়ে যাও!",
            "আবার", "আবার দাও", "উত্তীর্ণ!", "ভাবছি…", "ত্রুটি", "ক্যালকুলেটর", "ডার্ক মোড", "বড় লেখা", "উচ্চ কনট্রাস্ট", "প্রারম্ভিক শৈশব",
            "প্রাথমিক", "নিম্ন মাধ্যমিক", "উচ্চ মাধ্যমিক", "বৃত্তিমূলক", "ডক্টরেট", "হ্যাঁ", "না", "বন্ধ করুন", "মেনু"],
    "por": ["Início", "Voltar", "Configurações", "Idioma", "Salvar", "Cancelar", "OK", "Verificar", "Próximo", "Lição", "Lições", "Disciplina", "Disciplinas",
            "Teste", "Prática", "Prática mista", "Cartões de memória", "Certificado", "Certificados", "Pontuação", "Nível", "Nome", "Faixa etária", "Adulto",
            "Resposta", "Sua resposta", "Dica", "História", "Imagem", "Exemplo", "Exemplo resolvido", "Pesquisar", "Continuar", "Começar", "Progresso",
            "Aluno", "Visão do professor", "Sobre", "Dados", "Padrão", "Palavras fáceis", "Mais a fundo", "Dominado", "Muito bem!", "Continue assim!",
            "De novo", "Refazer", "Aprovado!", "Pensando…", "Erro", "Calculadora", "Modo escuro", "Texto grande", "Alto contraste", "Primeira infância",
            "Primário", "Secundário inferior", "Secundário superior", "Profissional", "Doutorado", "Sim", "Não", "Fechar", "Menu"],
    "rus": ["Главная", "Назад", "Настройки", "Язык", "Сохранить", "Отмена", "ОК", "Проверить", "Далее", "Урок", "Уроки", "Предмет", "Предметы",
            "Тест", "Практика", "Смешанная практика", "Карточки", "Сертификат", "Сертификаты", "Результат", "Уровень", "Имя", "Возрастная группа", "Взрослый",
            "Ответ", "Твой ответ", "Подсказка", "История", "Картинка", "Пример", "Разобранный пример", "Поиск", "Продолжить", "Начать", "Прогресс",
            "Ученик", "Вид для учителя", "О приложении", "Данные", "Стандартно", "Простыми словами", "Подробнее", "Освоено", "Отлично!", "Так держать!",
            "Ещё раз", "Пересдать", "Сдано!", "Думаю…", "Ошибка", "Калькулятор", "Тёмная тема", "Крупный текст", "Высокая контрастность", "Раннее детство",
            "Начальная школа", "Средняя школа", "Старшая школа", "Профессиональное", "Докторантура", "Да", "Нет", "Закрыть", "Меню"],
    "urd": ["ہوم", "واپس", "ترتیبات", "زبان", "محفوظ کریں", "منسوخ کریں", "ٹھیک ہے", "جانچیں", "اگلا", "سبق", "اسباق", "مضمون", "مضامین",
            "ٹیسٹ", "مشق", "ملی جلی مشق", "فلیش کارڈ", "سند", "اسناد", "اسکور", "سطح", "نام", "عمر کا گروپ", "بالغ",
            "جواب", "آپ کا جواب", "اشارہ", "کہانی", "تصویر", "مثال", "حل شدہ مثال", "تلاش کریں", "جاری رکھیں", "شروع کریں", "پیش رفت",
            "طالب علم", "استاد کا منظر", "تعارف", "ڈیٹا", "معیاری", "آسان الفاظ", "مزید گہرائی", "مہارت حاصل", "بہت خوب!", "جاری رکھو!",
            "دوبارہ", "دوبارہ دیں", "کامیاب!", "سوچ رہا ہوں…", "خرابی", "کیلکولیٹر", "ڈارک موڈ", "بڑا متن", "زیادہ کنٹراسٹ", "ابتدائی بچپن",
            "پرائمری", "لوئر سیکنڈری", "اپر سیکنڈری", "پیشہ ورانہ", "ڈاکٹریٹ", "ہاں", "نہیں", "بند کریں", "مینو"],
    "ind": ["Beranda", "Kembali", "Pengaturan", "Bahasa", "Simpan", "Batal", "OK", "Periksa", "Berikutnya", "Pelajaran", "Pelajaran", "Mata pelajaran", "Mata pelajaran",
            "Tes", "Latihan", "Latihan campuran", "Kartu hafalan", "Sertifikat", "Sertifikat", "Skor", "Tingkat", "Nama", "Kelompok usia", "Dewasa",
            "Jawaban", "Jawabanmu", "Petunjuk", "Cerita", "Gambar", "Contoh", "Contoh soal dan pembahasan", "Cari", "Lanjutkan", "Mulai", "Kemajuan",
            "Pelajar", "Tampilan guru", "Tentang", "Data", "Standar", "Kata-kata mudah", "Lebih mendalam", "Dikuasai", "Bagus sekali!", "Teruskan!",
            "Lagi", "Ulangi tes", "Lulus!", "Berpikir…", "Kesalahan", "Kalkulator", "Mode gelap", "Teks besar", "Kontras tinggi", "Anak usia dini",
            "Sekolah dasar", "Sekolah menengah pertama", "Sekolah menengah atas", "Kejuruan", "Doktor", "Ya", "Tidak", "Tutup", "Menu"],
    "prs": ["خانه", "بازگشت", "تنظیمات", "زبان", "ذخیره", "لغو", "درست است", "بررسی", "بعدی", "درس", "درس‌ها", "مضمون", "مضامین",
            "آزمون", "تمرین", "تمرین ترکیبی", "فلش‌کارت", "تصدیق‌نامه", "تصدیق‌نامه‌ها", "نمره", "سطح", "نام", "گروه سنی", "بزرگسال",
            "جواب", "جواب شما", "راهنمایی", "قصه", "تصویر", "مثال", "مثال حل‌شده", "جستجو", "ادامه", "شروع", "پیشرفت",
            "شاگرد", "نمای معلم", "درباره", "داده‌ها", "معمولی", "کلمات آسان", "عمیق‌تر", "یاد گرفته شد", "آفرین!", "ادامه بده!",
            "دوباره", "امتحان دوباره", "کامیاب شدی!", "در حال فکر کردن…", "خطا", "ماشین حساب", "حالت تاریک", "متن بزرگ", "کنتراست بالا", "دوره پیش از مکتب",
            "ابتدایی", "متوسطه", "لیسه", "مسلکی", "دکترا", "بلی", "نه", "بستن", "منو"],
    "guj": ["હોમ", "પાછળ", "સેટિંગ્સ", "ભાષા", "સાચવો", "રદ કરો", "બરાબર", "તપાસો", "આગળ", "પાઠ", "પાઠ", "વિષય", "વિષયો",
            "કસોટી", "મહાવરો", "મિશ્ર મહાવરો", "ફ્લેશકાર્ડ", "પ્રમાણપત્ર", "પ્રમાણપત્રો", "ગુણ", "સ્તર", "નામ", "વય જૂથ", "પુખ્ત",
            "જવાબ", "તમારો જવાબ", "સંકેત", "વાર્તા", "ચિત્ર", "ઉદાહરણ", "ઉકેલેલું ઉદાહરણ", "શોધો", "ચાલુ રાખો", "શરૂ કરો", "પ્રગતિ",
            "શીખનાર", "શિક્ષક દૃશ્ય", "વિશે", "ડેટા", "સામાન્ય", "સરળ શબ્દો", "વધુ ઊંડાણમાં", "નિપુણતા મેળવી", "ખૂબ સરસ!", "ચાલુ રાખો!",
            "ફરીથી", "ફરી આપો", "પાસ!", "વિચારી રહ્યું છે…", "ભૂલ", "કેલ્ક્યુલેટર", "ડાર્ક મોડ", "મોટા અક્ષરો", "ઉચ્ચ કોન્ટ્રાસ્ટ", "પ્રારંભિક બાળપણ",
            "પ્રાથમિક", "નિમ્ન માધ્યમિક", "ઉચ્ચ માધ્યમિક", "વ્યાવસાયિક", "ડોક્ટરેટ", "હા", "ના", "બંધ કરો", "મેનુ"],
}

# Languages where only the words the drafter was sure of are given; everything else goes to the model or stays in English.
PARTIAL = {
    "swh": {"Home": "Mwanzo", "Back": "Rudi", "Settings": "Mipangilio", "Language": "Lugha", "Save": "Hifadhi", "Cancel": "Ghairi", "OK": "Sawa",
            "Check": "Kagua", "Next": "Ifuatayo", "Lesson": "Somo", "Lessons": "Masomo", "Test": "Jaribio", "Practice": "Mazoezi",
            "Mixed practice": "Mazoezi mchanganyiko", "Flashcards": "Kadi za kujifunzia", "Certificate": "Cheti", "Certificates": "Vyeti", "Score": "Alama",
            "Level": "Kiwango", "Name": "Jina", "Age group": "Kundi la umri", "Adult": "Mtu mzima", "Answer": "Jibu", "Your answer": "Jibu lako",
            "Hint": "Kidokezo", "Story": "Hadithi", "Picture": "Picha", "Example": "Mfano", "Worked example": "Mfano uliotatuliwa", "Search": "Tafuta",
            "Continue": "Endelea", "Start": "Anza", "Progress": "Maendeleo", "Learner": "Mwanafunzi", "Teacher view": "Mwonekano wa mwalimu",
            "About": "Kuhusu", "Data": "Data", "Standard": "Kawaida", "Easy words": "Maneno rahisi", "More depth": "Kwa kina zaidi",
            "Great job!": "Kazi nzuri!", "Keep going!": "Endelea hivyo!", "Again": "Tena", "Retake": "Rudia jaribio", "Passed!": "Umefaulu!",
            "Thinking…": "Inafikiri…", "Error": "Hitilafu", "Calculator": "Kikokotoo", "Dark mode": "Hali ya giza", "Large text": "Maandishi makubwa",
            "Primary": "Msingi", "Lower secondary": "Sekondari ya chini", "Upper secondary": "Sekondari ya juu", "Vocational": "Ufundi stadi",
            "Yes": "Ndiyo", "No": "Hapana", "Close": "Funga", "Menu": "Menyu"},
    "pbt": {"Home": "کور", "Back": "شاته", "Settings": "تنظیمات", "Language": "ژبه", "Save": "خوندي کړئ", "Cancel": "لغوه", "Next": "بل",
            "Lesson": "لوست", "Lessons": "لوستونه", "Subject": "مضمون", "Subjects": "مضامین", "Test": "ازموینه", "Practice": "تمرین",
            "Level": "کچه", "Name": "نوم", "Answer": "ځواب", "Your answer": "ستاسو ځواب", "Story": "کیسه", "Picture": "انځور", "Example": "بېلګه",
            "Search": "لټون", "Continue": "دوام ورکړئ", "Start": "پیل", "Progress": "پرمختګ", "Learner": "زده‌کوونکی", "About": "په اړه",
            "Again": "بیا", "Error": "تېروتنه", "Yes": "هو", "No": "نه", "Close": "بندول", "Great job!": "شاباس!"},
    "hau": {"Home": "Gida", "Back": "Koma", "Settings": "Saituna", "Language": "Harshe", "Save": "Ajiye", "Cancel": "Soke", "Next": "Na gaba",
            "Lesson": "Darasi", "Lessons": "Darussa", "Test": "Jarrabawa", "Level": "Mataki", "Name": "Suna", "Answer": "Amsa", "Story": "Labari",
            "Picture": "Hoto", "Example": "Misali", "Search": "Bincika", "Continue": "Ci gaba", "Start": "Fara", "Again": "Sake", "Error": "Kuskure",
            "Yes": "Eh", "No": "A'a", "Close": "Rufe", "Great job!": "Madalla!"},
    "amh": {"Home": "መነሻ", "Back": "ተመለስ", "Settings": "ቅንብሮች", "Language": "ቋንቋ", "Save": "አስቀምጥ", "Cancel": "ሰርዝ", "Next": "ቀጣይ",
            "Lesson": "ትምህርት", "Lessons": "ትምህርቶች", "Test": "ፈተና", "Practice": "ልምምድ", "Level": "ደረጃ", "Name": "ስም", "Answer": "መልስ",
            "Your answer": "የእርስዎ መልስ", "Story": "ታሪክ", "Picture": "ምስል", "Example": "ምሳሌ", "Search": "ፈልግ", "Continue": "ቀጥል", "Start": "ጀምር",
            "Progress": "እድገት", "Certificate": "የምስክር ወረቀት", "Calculator": "ካልኩሌተር", "Again": "እንደገና", "Error": "ስህተት", "Yes": "አዎ", "No": "አይ",
            "Close": "ዝጋ", "Great job!": "ጎበዝ!"},
}


# A second list: the most visible short phrases on the main screens.
EXTRA_TERMS = ["Hello", "Change", "Ask", "Dark", "Light", "Colours", "Show all", "Flip", "Learning language", "Search lessons", "Follow this device",
               "Light or dark", "Key facts", "Read aloud", "Switch learner", "Add a learner", "My certificates", "Go deeper", "Ask the AI teacher",
               "Who is learning?", "Time to review", "Buttons and menus"]
EXTRA = {
    "hin": ["नमस्ते", "बदलें", "पूछें", "गहरा", "हल्का", "रंग", "सभी दिखाएँ", "पलटें", "सीखने की भाषा", "पाठ खोजें", "इस डिवाइस के अनुसार",
            "हल्का या गहरा", "मुख्य तथ्य", "पढ़कर सुनाएँ", "शिक्षार्थी बदलें", "शिक्षार्थी जोड़ें", "मेरे प्रमाणपत्र", "और गहराई में जाएँ", "AI शिक्षक से पूछें",
            "कौन सीख रहा है?", "दोहराने का समय", "बटन और मेनू"],
    "spa": ["Hola", "Cambiar", "Preguntar", "Oscuro", "Claro", "Colores", "Mostrar todo", "Voltear", "Idioma de aprendizaje", "Buscar lecciones", "Seguir este dispositivo",
            "Claro u oscuro", "Datos clave", "Leer en voz alta", "Cambiar de estudiante", "Añadir un estudiante", "Mis certificados", "Profundizar", "Pregunta al profesor de IA",
            "¿Quién va a aprender?", "Hora de repasar", "Botones y menús"],
    "arb": ["مرحبًا", "تغيير", "اسأل", "داكن", "فاتح", "الألوان", "عرض الكل", "اقلب", "لغة التعلّم", "ابحث في الدروس", "اتبع إعداد الجهاز",
            "فاتح أو داكن", "حقائق أساسية", "اقرأ بصوت عالٍ", "تبديل المتعلّم", "إضافة متعلّم", "شهاداتي", "تعمّق أكثر", "اسأل المعلّم الآلي",
            "من سيتعلّم؟", "حان وقت المراجعة", "الأزرار والقوائم"],
    "fra": ["Bonjour", "Changer", "Demander", "Sombre", "Clair", "Couleurs", "Tout afficher", "Retourner", "Langue d'apprentissage", "Rechercher des leçons", "Suivre cet appareil",
            "Clair ou sombre", "Points clés", "Lire à voix haute", "Changer d'apprenant", "Ajouter un apprenant", "Mes certificats", "Approfondir", "Demander au professeur IA",
            "Qui apprend ?", "C'est l'heure de réviser", "Boutons et menus"],
    "cmn": ["你好", "更改", "提问", "深色", "浅色", "颜色", "显示全部", "翻面", "学习语言", "搜索课程", "跟随设备",
            "浅色或深色", "要点", "朗读", "切换学习者", "添加学习者", "我的证书", "深入学习", "问问AI老师",
            "谁在学习？", "该复习了", "按钮和菜单"],
    "ben": ["হ্যালো", "বদলান", "জিজ্ঞাসা করুন", "গাঢ়", "হালকা", "রং", "সব দেখান", "উল্টান", "শেখার ভাষা", "পাঠ খুঁজুন", "এই ডিভাইস অনুযায়ী",
            "হালকা বা গাঢ়", "মূল তথ্য", "জোরে পড়ুন", "শিক্ষার্থী বদলান", "শিক্ষার্থী যোগ করুন", "আমার সনদ", "আরও গভীরে যান", "এআই শিক্ষককে জিজ্ঞাসা করুন",
            "কে শিখছে?", "পুনরালোচনার সময়", "বোতাম ও মেনু"],
    "por": ["Olá", "Alterar", "Perguntar", "Escuro", "Claro", "Cores", "Mostrar tudo", "Virar", "Idioma de aprendizagem", "Pesquisar lições", "Seguir este dispositivo",
            "Claro ou escuro", "Fatos principais", "Ler em voz alta", "Trocar de aluno", "Adicionar um aluno", "Meus certificados", "Aprofundar", "Pergunte ao professor de IA",
            "Quem vai aprender?", "Hora de revisar", "Botões e menus"],
    "rus": ["Привет", "Изменить", "Спросить", "Тёмная", "Светлая", "Цвета", "Показать всё", "Перевернуть", "Язык обучения", "Поиск уроков", "Как на устройстве",
            "Светлая или тёмная", "Главное", "Читать вслух", "Сменить ученика", "Добавить ученика", "Мои сертификаты", "Углубиться", "Спросить ИИ-учителя",
            "Кто учится?", "Пора повторить", "Кнопки и меню"],
    "urd": ["خوش آمدید", "تبدیل کریں", "پوچھیں", "گہرا", "ہلکا", "رنگ", "سب دکھائیں", "پلٹیں", "سیکھنے کی زبان", "اسباق تلاش کریں", "اس آلے کے مطابق",
            "ہلکا یا گہرا", "اہم حقائق", "بلند آواز سے پڑھیں", "طالب علم بدلیں", "طالب علم شامل کریں", "میری اسناد", "مزید گہرائی میں جائیں", "اے آئی استاد سے پوچھیں",
            "کون سیکھ رہا ہے؟", "دہرانے کا وقت", "بٹن اور مینو"],
    "ind": ["Halo", "Ubah", "Tanya", "Gelap", "Terang", "Warna", "Tampilkan semua", "Balik", "Bahasa belajar", "Cari pelajaran", "Ikuti perangkat ini",
            "Terang atau gelap", "Fakta penting", "Bacakan", "Ganti pelajar", "Tambah pelajar", "Sertifikat saya", "Pelajari lebih dalam", "Tanya guru AI",
            "Siapa yang belajar?", "Waktunya mengulang", "Tombol dan menu"],
    "prs": ["سلام", "تغییر", "بپرس", "تاریک", "روشن", "رنگ‌ها", "نمایش همه", "برگردان", "زبان آموزش", "جستجوی درس‌ها", "مطابق این دستگاه",
            "روشن یا تاریک", "نکات مهم", "بلند بخوان", "تغییر شاگرد", "افزودن شاگرد", "تصدیق‌نامه‌های من", "عمیق‌تر برو", "از معلم هوش مصنوعی بپرس",
            "چه کسی یاد می‌گیرد؟", "وقت مرور است", "دکمه‌ها و منوها"],
    "guj": ["નમસ્તે", "બદલો", "પૂછો", "ઘેરો", "આછો", "રંગો", "બધું બતાવો", "પલટાવો", "શીખવાની ભાષા", "પાઠ શોધો", "આ ઉપકરણ મુજબ",
            "આછો કે ઘેરો", "મુખ્ય તથ્યો", "મોટેથી વાંચો", "શીખનાર બદલો", "શીખનાર ઉમેરો", "મારાં પ્રમાણપત્રો", "વધુ ઊંડાણમાં જાઓ", "AI શિક્ષકને પૂછો",
            "કોણ શીખે છે?", "પુનરાવર્તનનો સમય", "બટનો અને મેનુ"],
}



def glossary(lang: str) -> dict:
    if lang in FULL:
        assert len(FULL[lang]) == len(TERMS), (lang, len(FULL[lang]), len(TERMS))
        g = dict(zip(TERMS, FULL[lang]))
        if lang in EXTRA:
            assert len(EXTRA[lang]) == len(EXTRA_TERMS), (lang, len(EXTRA[lang]))
            g.update(zip(EXTRA_TERMS, EXTRA[lang]))
        if lang in COURSE:
            assert len(COURSE[lang]) == len(COURSE_TERMS), (lang, len(COURSE[lang]))
            g.update(zip(COURSE_TERMS, COURSE[lang]))
        if lang in PHASE1:
            assert len(PHASE1[lang]) == len(PHASE1_TERMS), (lang, len(PHASE1[lang]))
            g.update(zip(PHASE1_TERMS, PHASE1[lang]))
        return g
    return dict(PARTIAL.get(lang, {}))



# A third list (added 2026-11-12, decision D23): the "Learn a language" course. Drafted by an AI assistant (Claude, by Anthropic);
# not yet checked by native speakers. Same order in every language.
COURSE_TERMS = ["🌍 Learn a language", "Learn a language", "I speak", "I want to learn", "▶ Start learning", "Course progress", "Progress by unit",
                "Letters and sounds", "Numbers", "Days and months", "Simple sentences", "Meaning:", "🔊 Listen", "◀ Back", "Next ▶", "✏️ Practice",
                "✏️ Practice now", "Back to course", "Full course", "Basics course", "Word course", "Information only", "Every language has a module",
                "Course not yet available", "Which word matches?", "What does this mean?", "Match the pairs", "Listen and choose the word", "🔊 Play",
                "Which letter is this?", "Search languages…", "Correct!",
                "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
                "Hello and goodbye", "People and family", "My body", "Colours", "Food and drink", "Animals", "Home and school", "Nature and weather",
                "Doing things", "Describing things", "Questions",
                "✓ Two sources agree", "From Wiktionary editors", "Machine translation"]
COURSE = {
    "hin": ["🌍 कोई भाषा सीखें", "कोई भाषा सीखें", "मैं बोलता/बोलती हूँ", "मैं सीखना चाहता/चाहती हूँ", "▶ सीखना शुरू करें", "पाठ्यक्रम की प्रगति", "इकाई के अनुसार प्रगति",
            "अक्षर और ध्वनियाँ", "संख्याएँ", "दिन और महीने", "सरल वाक्य", "अर्थ:", "🔊 सुनें", "◀ पीछे", "आगे ▶", "✏️ अभ्यास",
            "✏️ अभी अभ्यास करें", "पाठ्यक्रम पर लौटें", "पूरा पाठ्यक्रम", "बुनियादी पाठ्यक्रम", "शब्द पाठ्यक्रम", "केवल जानकारी", "हर भाषा का एक मॉड्यूल है",
            "पाठ्यक्रम अभी उपलब्ध नहीं है", "कौन-सा शब्द मेल खाता है?", "इसका क्या अर्थ है?", "जोड़े मिलाएँ", "सुनें और शब्द चुनें", "🔊 चलाएँ",
            "यह कौन-सा अक्षर है?", "भाषाएँ खोजें…", "सही!",
            "सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार",
            "नमस्ते और अलविदा", "लोग और परिवार", "मेरा शरीर", "रंग", "खाना और पीना", "जानवर", "घर और स्कूल", "प्रकृति और मौसम",
            "काम करना", "चीज़ों का वर्णन", "प्रश्न", "✓ दो स्रोत सहमत हैं", "विक्शनरी संपादकों से", "मशीन अनुवाद"],
    "spa": ["🌍 Aprende un idioma", "Aprende un idioma", "Hablo", "Quiero aprender", "▶ Empezar a aprender", "Progreso del curso", "Progreso por unidad",
            "Letras y sonidos", "Números", "Días y meses", "Frases sencillas", "Significado:", "🔊 Escuchar", "◀ Atrás", "Siguiente ▶", "✏️ Practicar",
            "✏️ Practicar ahora", "Volver al curso", "Curso completo", "Curso básico", "Curso de palabras", "Solo información", "Cada idioma tiene un módulo",
            "Curso aún no disponible", "¿Qué palabra corresponde?", "¿Qué significa esto?", "Une las parejas", "Escucha y elige la palabra", "🔊 Reproducir",
            "¿Qué letra es esta?", "Buscar idiomas…", "¡Correcto!",
            "lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo",
            "Hola y adiós", "Personas y familia", "Mi cuerpo", "Colores", "Comida y bebida", "Animales", "Casa y escuela", "Naturaleza y tiempo",
            "Hacer cosas", "Describir cosas", "Preguntas", "✓ Dos fuentes coinciden", "De los editores de Wikcionario", "Traducción automática"],
    "arb": ["🌍 تعلّم لغة", "تعلّم لغة", "أتحدث", "أريد أن أتعلّم", "▶ ابدأ التعلّم", "تقدّم الدورة", "التقدّم حسب الوحدة",
            "الحروف والأصوات", "الأعداد", "الأيام والشهور", "جمل بسيطة", "المعنى:", "🔊 استمع", "رجوع ▶", "التالي ◀", "✏️ تدرّب",
            "✏️ تدرّب الآن", "العودة إلى الدورة", "دورة كاملة", "دورة أساسية", "دورة كلمات", "معلومات فقط", "لكل لغة وحدة",
            "الدورة غير متاحة بعد", "أي كلمة تطابق؟", "ماذا يعني هذا؟", "طابق الأزواج", "استمع واختر الكلمة", "🔊 تشغيل",
            "ما هذا الحرف؟", "ابحث عن اللغات…", "صحيح!",
            "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد",
            "مرحبًا ووداعًا", "الناس والعائلة", "جسمي", "الألوان", "الطعام والشراب", "الحيوانات", "البيت والمدرسة", "الطبيعة والطقس",
            "القيام بالأشياء", "وصف الأشياء", "أسئلة", "✓ مصدران متفقان", "من محرري ويكاموس", "ترجمة آلية"],
    "fra": ["🌍 Apprendre une langue", "Apprendre une langue", "Je parle", "Je veux apprendre", "▶ Commencer", "Progression du cours", "Progression par unité",
            "Lettres et sons", "Nombres", "Jours et mois", "Phrases simples", "Sens :", "🔊 Écouter", "◀ Retour", "Suivant ▶", "✏️ S'entraîner",
            "✏️ S'entraîner maintenant", "Retour au cours", "Cours complet", "Cours de base", "Cours de mots", "Informations seulement", "Chaque langue a un module",
            "Cours pas encore disponible", "Quel mot correspond ?", "Qu'est-ce que cela veut dire ?", "Associe les paires", "Écoute et choisis le mot", "🔊 Lire",
            "Quelle est cette lettre ?", "Rechercher des langues…", "Correct !",
            "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche",
            "Bonjour et au revoir", "Les gens et la famille", "Mon corps", "Couleurs", "Manger et boire", "Animaux", "Maison et école", "Nature et météo",
            "Faire des choses", "Décrire les choses", "Questions", "✓ Deux sources concordent", "Des rédacteurs du Wiktionnaire", "Traduction automatique"],
    "cmn": ["🌍 学一门语言", "学一门语言", "我会说", "我想学", "▶ 开始学习", "课程进度", "各单元进度",
            "字母和发音", "数字", "星期和月份", "简单句子", "意思：", "🔊 听", "◀ 返回", "下一个 ▶", "✏️ 练习",
            "✏️ 现在练习", "返回课程", "完整课程", "基础课程", "词汇课程", "仅有信息", "每种语言都有一个模块",
            "课程暂未提供", "哪个词相符？", "这是什么意思？", "配对", "听一听，选出词语", "🔊 播放",
            "这是哪个字母？", "搜索语言…", "正确！",
            "星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日",
            "你好和再见", "人和家庭", "我的身体", "颜色", "食物和饮料", "动物", "家和学校", "自然和天气",
            "做事情", "描述事物", "问题", "✓ 两个来源一致", "来自维基词典编者", "机器翻译"],
    "ben": ["🌍 একটি ভাষা শিখুন", "একটি ভাষা শিখুন", "আমি বলি", "আমি শিখতে চাই", "▶ শেখা শুরু করুন", "কোর্সের অগ্রগতি", "ইউনিট অনুযায়ী অগ্রগতি",
            "অক্ষর ও ধ্বনি", "সংখ্যা", "দিন ও মাস", "সহজ বাক্য", "অর্থ:", "🔊 শুনুন", "◀ পিছনে", "পরের ▶", "✏️ অনুশীলন",
            "✏️ এখন অনুশীলন করুন", "কোর্সে ফিরে যান", "পূর্ণ কোর্স", "প্রাথমিক কোর্স", "শব্দ কোর্স", "শুধু তথ্য", "প্রতিটি ভাষার একটি মডিউল আছে",
            "কোর্স এখনও পাওয়া যায় না", "কোন শব্দটি মেলে?", "এর অর্থ কী?", "জোড়া মেলান", "শুনুন এবং শব্দটি বেছে নিন", "🔊 চালান",
            "এটি কোন অক্ষর?", "ভাষা খুঁজুন…", "সঠিক!",
            "সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার", "শনিবার", "রবিবার",
            "হ্যালো ও বিদায়", "মানুষ ও পরিবার", "আমার শরীর", "রং", "খাদ্য ও পানীয়", "প্রাণী", "বাড়ি ও স্কুল", "প্রকৃতি ও আবহাওয়া",
            "কাজ করা", "জিনিসের বর্ণনা", "প্রশ্ন", "✓ দুটি উৎস একমত", "উইকিঅভিধান সম্পাদকদের থেকে", "যন্ত্র অনুবাদ"],
    "por": ["🌍 Aprenda um idioma", "Aprenda um idioma", "Eu falo", "Quero aprender", "▶ Começar a aprender", "Progresso do curso", "Progresso por unidade",
            "Letras e sons", "Números", "Dias e meses", "Frases simples", "Significado:", "🔊 Ouvir", "◀ Voltar", "Próximo ▶", "✏️ Praticar",
            "✏️ Praticar agora", "Voltar ao curso", "Curso completo", "Curso básico", "Curso de palavras", "Apenas informações", "Cada idioma tem um módulo",
            "Curso ainda não disponível", "Qual palavra corresponde?", "O que isto significa?", "Combine os pares", "Ouça e escolha a palavra", "🔊 Tocar",
            "Que letra é esta?", "Pesquisar idiomas…", "Correto!",
            "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo",
            "Olá e tchau", "Pessoas e família", "Meu corpo", "Cores", "Comida e bebida", "Animais", "Casa e escola", "Natureza e clima",
            "Fazer coisas", "Descrever coisas", "Perguntas", "✓ Duas fontes concordam", "Dos editores do Wikcionário", "Tradução automática"],
    "rus": ["🌍 Выучить язык", "Выучить язык", "Я говорю на", "Я хочу выучить", "▶ Начать учиться", "Прогресс курса", "Прогресс по разделам",
            "Буквы и звуки", "Числа", "Дни и месяцы", "Простые предложения", "Значение:", "🔊 Слушать", "◀ Назад", "Далее ▶", "✏️ Практика",
            "✏️ Практиковаться", "Назад к курсу", "Полный курс", "Базовый курс", "Курс слов", "Только сведения", "У каждого языка есть модуль",
            "Курс пока недоступен", "Какое слово подходит?", "Что это значит?", "Соедините пары", "Послушайте и выберите слово", "🔊 Воспроизвести",
            "Какая это буква?", "Поиск языков…", "Верно!",
            "понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье",
            "Привет и пока", "Люди и семья", "Моё тело", "Цвета", "Еда и напитки", "Животные", "Дом и школа", "Природа и погода",
            "Действия", "Описание предметов", "Вопросы", "✓ Два источника совпадают", "От редакторов Викисловаря", "Машинный перевод"],
    "urd": ["🌍 کوئی زبان سیکھیں", "کوئی زبان سیکھیں", "میں بولتا/بولتی ہوں", "میں سیکھنا چاہتا/چاہتی ہوں", "▶ سیکھنا شروع کریں", "کورس کی پیش رفت", "یونٹ کے لحاظ سے پیش رفت",
            "حروف اور آوازیں", "اعداد", "دن اور مہینے", "آسان جملے", "معنی:", "🔊 سنیں", "پیچھے ▶", "اگلا ◀", "✏️ مشق",
            "✏️ ابھی مشق کریں", "کورس پر واپس جائیں", "مکمل کورس", "بنیادی کورس", "الفاظ کا کورس", "صرف معلومات", "ہر زبان کا ایک ماڈیول ہے",
            "کورس ابھی دستیاب نہیں", "کون سا لفظ ملتا ہے؟", "اس کا کیا مطلب ہے؟", "جوڑے ملائیں", "سنیں اور لفظ چنیں", "🔊 چلائیں",
            "یہ کون سا حرف ہے؟", "زبانیں تلاش کریں…", "درست!",
            "پیر", "منگل", "بدھ", "جمعرات", "جمعہ", "ہفتہ", "اتوار",
            "سلام اور خدا حافظ", "لوگ اور خاندان", "میرا جسم", "رنگ", "کھانا اور پینا", "جانور", "گھر اور اسکول", "فطرت اور موسم",
            "کام کرنا", "چیزوں کی وضاحت", "سوالات", "✓ دو ذرائع متفق ہیں", "ویکی لغت کے مدیران سے", "مشینی ترجمہ"],
    "ind": ["🌍 Belajar bahasa", "Belajar bahasa", "Saya berbicara", "Saya ingin belajar", "▶ Mulai belajar", "Kemajuan kursus", "Kemajuan per unit",
            "Huruf dan bunyi", "Angka", "Hari dan bulan", "Kalimat sederhana", "Arti:", "🔊 Dengarkan", "◀ Kembali", "Berikutnya ▶", "✏️ Latihan",
            "✏️ Latihan sekarang", "Kembali ke kursus", "Kursus lengkap", "Kursus dasar", "Kursus kata", "Informasi saja", "Setiap bahasa punya modul",
            "Kursus belum tersedia", "Kata mana yang cocok?", "Apa artinya ini?", "Cocokkan pasangannya", "Dengarkan dan pilih katanya", "🔊 Putar",
            "Huruf apa ini?", "Cari bahasa…", "Benar!",
            "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu",
            "Halo dan sampai jumpa", "Orang dan keluarga", "Tubuhku", "Warna", "Makanan dan minuman", "Hewan", "Rumah dan sekolah", "Alam dan cuaca",
            "Melakukan sesuatu", "Menjelaskan benda", "Pertanyaan", "✓ Dua sumber sepakat", "Dari penyunting Wikikamus", "Terjemahan mesin"],
    "prs": ["🌍 یک زبان بیاموز", "یک زبان بیاموز", "من صحبت می‌کنم", "می‌خواهم بیاموزم", "▶ آغاز یادگیری", "پیشرفت دوره", "پیشرفت به تفکیک بخش",
            "حروف و آواها", "اعداد", "روزها و ماه‌ها", "جمله‌های ساده", "معنا:", "🔊 بشنو", "برگشت ▶", "بعدی ◀", "✏️ تمرین",
            "✏️ اکنون تمرین کن", "بازگشت به دوره", "دوره کامل", "دوره پایه", "دوره واژه‌ها", "فقط معلومات", "هر زبان یک بخش دارد",
            "دوره هنوز در دسترس نیست", "کدام واژه جور است؟", "این چه معنا دارد؟", "جفت‌ها را جور کن", "بشنو و واژه را انتخاب کن", "🔊 پخش",
            "این کدام حرف است؟", "جستجوی زبان‌ها…", "درست!",
            "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه",
            "سلام و خداحافظ", "مردم و خانواده", "بدن من", "رنگ‌ها", "خوراک و نوشیدنی", "حیوانات", "خانه و مکتب", "طبیعت و هوا",
            "انجام کارها", "توصیف چیزها", "پرسش‌ها", "✓ دو منبع هم‌نظرند", "از ویراستاران ویکی‌واژه", "ترجمه ماشینی"],
    "guj": ["🌍 કોઈ ભાષા શીખો", "કોઈ ભાષા શીખો", "હું બોલું છું", "હું શીખવા માગું છું", "▶ શીખવાનું શરૂ કરો", "અભ્યાસક્રમની પ્રગતિ", "એકમ મુજબ પ્રગતિ",
            "અક્ષરો અને ધ્વનિ", "સંખ્યાઓ", "દિવસો અને મહિનાઓ", "સરળ વાક્યો", "અર્થ:", "🔊 સાંભળો", "◀ પાછળ", "આગળ ▶", "✏️ અભ્યાસ",
            "✏️ હમણાં અભ્યાસ કરો", "અભ્યાસક્રમ પર પાછા જાઓ", "પૂર્ણ અભ્યાસક્રમ", "મૂળભૂત અભ્યાસક્રમ", "શબ્દ અભ્યાસક્રમ", "માત્ર માહિતી", "દરેક ભાષાનું એક મોડ્યુલ છે",
            "અભ્યાસક્રમ હજી ઉપલબ્ધ નથી", "કયો શબ્દ મેળ ખાય છે?", "આનો અર્થ શું છે?", "જોડીઓ મેળવો", "સાંભળો અને શબ્દ પસંદ કરો", "🔊 વગાડો",
            "આ કયો અક્ષર છે?", "ભાષાઓ શોધો…", "સાચું!",
            "સોમવાર", "મંગળવાર", "બુધવાર", "ગુરુવાર", "શુક્રવાર", "શનિવાર", "રવિવાર",
            "નમસ્તે અને આવજો", "લોકો અને પરિવાર", "મારું શરીર", "રંગો", "ખોરાક અને પીણાં", "પ્રાણીઓ", "ઘર અને શાળા", "પ્રકૃતિ અને હવામાન",
            "કામ કરવું", "વસ્તુઓનું વર્ણન", "પ્રશ્નો", "✓ બે સ્ત્રોતો સહમત છે", "વિક્શનરી સંપાદકો તરફથી", "મશીન અનુવાદ"],
}


# A fourth list (added 2026-11-14, decisions D25-D30): updates, navigation and feedback. Drafted by an AI assistant (Claude, by
# Anthropic); not yet checked by native speakers. Same order in every language.
PHASE1_TERMS = ["Update available", "Update", "Updates", "Later", "Check now", "Previous", "Try again", "Why trust this?", "Got it", "Today's goal",
                "🎯 Today's goal", "🩺 Show me why", "Continue", "What is new"]
PHASE1 = {
    "hin": ["अपडेट उपलब्ध है", "अपडेट करें", "अपडेट", "बाद में", "अभी जाँचें", "पिछला", "फिर कोशिश करें", "इस पर भरोसा क्यों करें?", "समझ गया", "आज का लक्ष्य", "🎯 आज का लक्ष्य", "🩺 मुझे कारण दिखाएँ", "जारी रखें", "नया क्या है"],
    "guj": ["અપડેટ ઉપલબ્ધ છે", "અપડેટ કરો", "અપડેટ્સ", "પછીથી", "હમણાં તપાસો", "પાછલું", "ફરી પ્રયાસ કરો", "આના પર વિશ્વાસ કેમ કરવો?", "સમજાઈ ગયું", "આજનું લક્ષ્ય", "🎯 આજનું લક્ષ્ય", "🩺 મને કારણ બતાવો", "ચાલુ રાખો", "નવું શું છે"],
    "spa": ["Actualización disponible", "Actualizar", "Actualizaciones", "Más tarde", "Comprobar ahora", "Anterior", "Inténtalo de nuevo", "¿Por qué confiar en esto?", "Entendido", "Meta de hoy", "🎯 Meta de hoy", "🩺 Muéstrame por qué", "Continuar", "Novedades"],
    "arb": ["يوجد تحديث", "تحديث", "التحديثات", "لاحقًا", "تحقق الآن", "السابق", "حاول مرة أخرى", "لماذا أثق بهذا؟", "فهمت", "هدف اليوم", "🎯 هدف اليوم", "🩺 أرني السبب", "متابعة", "ما الجديد"],
    "fra": ["Mise à jour disponible", "Mettre à jour", "Mises à jour", "Plus tard", "Vérifier maintenant", "Précédent", "Réessayer", "Pourquoi faire confiance à ceci ?", "Compris", "Objectif du jour", "🎯 Objectif du jour", "🩺 Montre-moi pourquoi", "Continuer", "Nouveautés"],
    "cmn": ["有可用更新", "更新", "更新", "以后再说", "立即检查", "上一个", "再试一次", "为什么可以相信？", "明白了", "今日目标", "🎯 今日目标", "🩺 告诉我原因", "继续", "新内容"],
    "ben": ["আপডেট পাওয়া যাচ্ছে", "আপডেট করুন", "আপডেট", "পরে", "এখনই দেখুন", "আগের", "আবার চেষ্টা করুন", "এটি কেন বিশ্বাস করব?", "বুঝেছি", "আজকের লক্ষ্য", "🎯 আজকের লক্ষ্য", "🩺 কারণ দেখান", "চালিয়ে যান", "নতুন কী আছে"],
    "por": ["Atualização disponível", "Atualizar", "Atualizações", "Mais tarde", "Verificar agora", "Anterior", "Tentar de novo", "Por que confiar nisto?", "Entendi", "Meta de hoje", "🎯 Meta de hoje", "🩺 Mostre-me por quê", "Continuar", "Novidades"],
    "rus": ["Доступно обновление", "Обновить", "Обновления", "Позже", "Проверить сейчас", "Назад", "Попробовать ещё раз", "Почему этому можно верить?", "Понятно", "Цель на сегодня", "🎯 Цель на сегодня", "🩺 Покажи почему", "Продолжить", "Что нового"],
    "urd": ["اپ ڈیٹ دستیاب ہے", "اپ ڈیٹ کریں", "اپ ڈیٹس", "بعد میں", "ابھی چیک کریں", "پچھلا", "دوبارہ کوشش کریں", "اس پر بھروسہ کیوں کریں؟", "سمجھ گیا", "آج کا ہدف", "🎯 آج کا ہدف", "🩺 مجھے وجہ دکھائیں", "جاری رکھیں", "نیا کیا ہے"],
    "ind": ["Pembaruan tersedia", "Perbarui", "Pembaruan", "Nanti", "Periksa sekarang", "Sebelumnya", "Coba lagi", "Mengapa ini bisa dipercaya?", "Mengerti", "Target hari ini", "🎯 Target hari ini", "🩺 Tunjukkan alasannya", "Lanjutkan", "Yang baru"],
    "prs": ["به‌روزرسانی موجود است", "به‌روزرسانی", "به‌روزرسانی‌ها", "بعداً", "اکنون بررسی کن", "قبلی", "دوباره کوشش کن", "چرا به این اعتماد کنم؟", "فهمیدم", "هدف امروز", "🎯 هدف امروز", "🩺 دلیل را نشان بده", "ادامه", "چه چیز تازه است"],
}


if __name__ == "__main__":
    for k in list(FULL) + list(PARTIAL):
        print(k, len(glossary(k)))
