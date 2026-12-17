# AI-written (Claude) pattern templates; not checked by native speakers. Order = ids.txt
P = {}
F = {}
P["spa"] = """Una bolsa tiene {N1} bolas rojas y {N2} bolas azules.
Una enfermedad afecta a {N1} de las personas.
Un rectángulo mide {N1} cm de largo y {N2} cm de ancho.
Un triángulo rectángulo tiene hipotenusa {N1} y un ángulo de {N2}°.
Un triángulo rectángulo tiene hipotenusa {N1} y un cateto {N2}.
Un triángulo rectángulo tiene catetos {N1} y {N2}.
Una prueba lo detecta en {N1} de las personas enfermas y da un falso positivo en {N2} de las personas sanas.
Un ensayo tiene éxito con probabilidad {N1}.
Un triángulo tiene ángulos de {N1}° y {N2}°.
Una cadena de dos estados pasa de A a B con probabilidad {N1} y de B a A con probabilidad {N2}.
Calcula la integral de {F1} dx desde {N1} hasta {N2}.
Halla {F1} cuando x = {N1}.
Halla el término número {N1} de la sucesión {F1}
Halla el MCD de {N1} y {N2}.
Halla el mcm de {N1} y {N2}.
Halla el área de un círculo de radio {N1}, con {N2} decimal.
Halla la longitud de la circunferencia de radio {N1}, con {N2} decimal.
Halla el coeficiente de {F1} en la serie de Taylor de {F2} alrededor de {N1}.
Halla el determinante de {F1}.
Halla el producto escalar de {F1} y {F2}.
Halla la pendiente de la recta que pasa por {F1} y {F2}.
Halla la parte imaginaria de {F1}.
Halla la parte real de {F1}.
Halla el mayor valor propio de {F1}.
Halla la pendiente b de mínimos cuadrados para los puntos {F1}.
Halla el límite cuando x → {N1} de {F1}.
Halla el módulo del vector {F1}.
Halla la media de {F1}.
Halla la mediana de {F1}.
Halla la varianza poblacional de {F1}.
Halla el radio de convergencia de la serie {F1} (n desde {N1} hasta ∞).
Halla el rango de {F1}.
Halla el cateto adyacente al ángulo, con {N1} cifras decimales.
Halla el cateto opuesto al ángulo, con {N1} cifras decimales.
Halla la suma de los primeros {N1} términos de la serie geométrica de primer término {N2} y razón {N3}.
Halla la suma infinita de la serie geométrica de primer término {N1} y razón {N2}.
Para {F1}, halla la mayor raíz de la ecuación característica.
¿Cuántos centímetros hay en {N1} m?
¿Cuántos gramos hay en {N1} kg?
¿Cuántos metros hay en {N1} km?
¿Cuántos mililitros hay en {N1} litros?
¿Cuántas unidades hay en {N1}?
¿Cuántas decenas hay en {N1}?
¿De cuántas maneras puedes ordenar {N1} de {N2} objetos distintos en fila?
¿De cuántas maneras puedes elegir {N1} objetos de {N2} si el orden no importa?
En {N1} ensayos independientes, ¿cuánto vale {F1}?
Uno mide {N1}°.
Reparte {N1} en la razón {N2}.
Simplifica {F1} por completo.
Resuelve {F1}. x = ?
Resuelve: {F1} y {F2}.
Resuelve {F1}.
¿Cuál es el menor factor primo de {N1}?
¿Cuánto es el {N1}% de {N2}?
Escribe {N1} cm en metros.
Escribe {F1} como número decimal.
log en base {N1} de {N2} = ?
(Si {N1} es primo, escribe {N2}.)
(escríbelo como {F1})
¿Qué número multiplicado por {N1} da {N2}?
Empieza en {N1} y cuenta {N2} hacia delante.
Empieza en {N1} y cuenta {N2} hacia atrás.
{N1} decenas + {N2} unidades = {N3}
{F1}: escribe {N1} y llevas {N2}.
Así que {F1}.
Respuesta: {N1}.
Empieza con {N1}.
{N1} ÷ {N2} = {N3}, resto {N4}.
año {N1}
{N1} años
{N1} d. C.
{N1} a. C.
Sumar hasta {N1}
Contar hasta {N1}
{N1} grados
{N1} segundos
Halla {F1}."""
F["spa"] = ({"FILL": "Completa el espacio: {0}", "WWM": "¿Qué palabra significa: “{0}”?", "WDM": "¿Qué significa “{0}”?", "TIM": "Ese es el significado de “{0}”."},
            ["Completa el espacio: La gente bebe _____ todos los días.", "¿Qué palabra significa: “Un líquido transparente que la gente bebe.”?", "¿Qué significa “agua”?", "Ese es el significado de “agua”."])
P["fra"] = """Un sac contient {N1} boules rouges et {N2} boules bleues.
Une maladie touche {N1} des personnes.
Un rectangle mesure {N1} cm de long et {N2} cm de large.
Un triangle rectangle a une hypoténuse de {N1} et un angle de {N2}°.
Un triangle rectangle a une hypoténuse de {N1} et un côté de {N2}.
Les deux plus petits côtés d'un triangle rectangle mesurent {N1} et {N2}.
Un test le détecte chez {N1} des personnes malades et donne à tort un résultat positif chez {N2} des personnes en bonne santé.
Une épreuve réussit avec une probabilité de {N1}.
Un triangle a des angles de {N1}° et {N2}°.
Une chaîne à deux états passe de A à B avec une probabilité de {N1} et de B à A avec une probabilité de {N2}.
Calcule l'intégrale de {F1} dx de {N1} à {N2}.
Trouve {F1} quand x = {N1}.
Trouve le terme numéro {N1} de la suite {F1}
Trouve le PGCD de {N1} et {N2}.
Trouve le PPCM de {N1} et {N2}.
Trouve l'aire d'un disque de rayon {N1}, à {N2} décimale près.
Trouve le périmètre d'un cercle de rayon {N1}, à {N2} décimale près.
Trouve le coefficient de {F1} dans la série de Taylor de {F2} au voisinage de {N1}.
Trouve le déterminant de {F1}.
Trouve le produit scalaire de {F1} et {F2}.
Trouve la pente de la droite passant par {F1} et {F2}.
Trouve la partie imaginaire de {F1}.
Trouve la partie réelle de {F1}.
Trouve la plus grande valeur propre de {F1}.
Trouve la pente b des moindres carrés pour les points {F1}.
Trouve la limite quand x → {N1} de {F1}.
Trouve la norme du vecteur {F1}.
Trouve la moyenne de {F1}.
Trouve la médiane de {F1}.
Trouve la variance de la population de {F1}.
Trouve le rayon de convergence de la série {F1} (n de {N1} à ∞).
Trouve l'étendue de {F1}.
Trouve le côté adjacent à l'angle, à {N1} décimales près.
Trouve le côté opposé à l'angle, à {N1} décimales près.
Trouve la somme des {N1} premiers termes de la série géométrique de premier terme {N2} et de raison {N3}.
Trouve la somme infinie de la série géométrique de premier terme {N1} et de raison {N2}.
Pour {F1}, trouve la plus grande racine de l'équation caractéristique.
Combien y a-t-il de centimètres dans {N1} m ?
Combien y a-t-il de grammes dans {N1} kg ?
Combien y a-t-il de mètres dans {N1} km ?
Combien y a-t-il de millilitres dans {N1} litres ?
Combien y a-t-il d'unités dans {N1} ?
Combien y a-t-il de dizaines dans {N1} ?
De combien de façons peux-tu ranger en ligne {N1} objets choisis parmi {N2} objets différents ?
De combien de façons peux-tu choisir {N1} objets parmi {N2} si l'ordre ne compte pas ?
Sur {N1} épreuves indépendantes, que vaut {F1} ?
L'un mesure {N1}°.
Partage {N1} selon le rapport {N2}.
Simplifie complètement {F1}.
Résous {F1}. x = ?
Résous : {F1} et {F2}.
Résous {F1}.
Quel est le plus petit facteur premier de {N1} ?
Combien font {N1}% de {N2} ?
Écris {N1} cm en mètres.
Écris {F1} sous forme décimale.
log en base {N1} de {N2} = ?
(Si {N1} est premier, tape {N2}.)
(écris-le comme {F1})
Quel nombre multiplié par {N1} donne {N2} ?
Commence à {N1} et compte {N2} en avançant.
Commence à {N1} et compte {N2} en reculant.
{N1} dizaines + {N2} unités = {N3}
{F1} : j'écris {N1} et je retiens {N2}.
Donc {F1}.
Réponse : {N1}.
Commence par {N1}.
{N1} ÷ {N2} = {N3} reste {N4}.
année {N1}
{N1} ans
{N1} apr. J.-C.
{N1} av. J.-C.
Additionner jusqu'à {N1}
Compter jusqu'à {N1}
{N1} degrés
{N1} secondes
Trouve {F1}."""
F["fra"] = ({"FILL": "Complète le trou : {0}", "WWM": "Quel mot signifie : “{0}” ?", "WDM": "Que signifie “{0}” ?", "TIM": "C'est le sens de “{0}”."},
            ["Complète le trou : Les gens boivent _____ tous les jours.", "Quel mot signifie : “Un liquide transparent que les gens boivent.” ?", "Que signifie “eau” ?", "C'est le sens de “eau”."])
P["por"] = """Um saco tem {N1} bolas vermelhas e {N2} bolas azuis.
Uma doença afeta {N1} das pessoas.
Um retângulo tem {N1} cm de comprimento e {N2} cm de largura.
Um triângulo retângulo tem hipotenusa {N1} e um ângulo de {N2}°.
Um triângulo retângulo tem hipotenusa {N1} e um cateto {N2}.
Um triângulo retângulo tem catetos {N1} e {N2}.
Um teste o detecta em {N1} das pessoas doentes e dá falso positivo em {N2} das pessoas saudáveis.
Uma tentativa tem sucesso com probabilidade {N1}.
Um triângulo tem ângulos de {N1}° e {N2}°.
Uma cadeia de dois estados passa de A para B com probabilidade {N1} e de B para A com probabilidade {N2}.
Calcule a integral de {F1} dx de {N1} a {N2}.
Encontre {F1} quando x = {N1}.
Encontre o termo número {N1} da sequência {F1}
Encontre o MDC de {N1} e {N2}.
Encontre o MMC de {N1} e {N2}.
Encontre a área de um círculo de raio {N1}, com {N2} casa decimal.
Encontre o comprimento da circunferência de raio {N1}, com {N2} casa decimal.
Encontre o coeficiente de {F1} na série de Taylor de {F2} em torno de {N1}.
Encontre o determinante de {F1}.
Encontre o produto escalar de {F1} e {F2}.
Encontre a inclinação da reta que passa por {F1} e {F2}.
Encontre a parte imaginária de {F1}.
Encontre a parte real de {F1}.
Encontre o maior autovalor de {F1}.
Encontre a inclinação b de mínimos quadrados para os pontos {F1}.
Encontre o limite quando x → {N1} de {F1}.
Encontre o módulo do vetor {F1}.
Encontre a média de {F1}.
Encontre a mediana de {F1}.
Encontre a variância populacional de {F1}.
Encontre o raio de convergência da série {F1} (n de {N1} até ∞).
Encontre a amplitude de {F1}.
Encontre o cateto adjacente ao ângulo, com {N1} casas decimais.
Encontre o cateto oposto ao ângulo, com {N1} casas decimais.
Encontre a soma dos primeiros {N1} termos da série geométrica com primeiro termo {N2} e razão {N3}.
Encontre a soma infinita da série geométrica com primeiro termo {N1} e razão {N2}.
Para {F1}, encontre a maior raiz da equação característica.
Quantos centímetros há em {N1} m?
Quantos gramas há em {N1} kg?
Quantos metros há em {N1} km?
Quantos mililitros há em {N1} litros?
Quantas unidades há em {N1}?
Quantas dezenas há em {N1}?
De quantas maneiras você pode organizar {N1} de {N2} objetos diferentes em fila?
De quantas maneiras você pode escolher {N1} objetos de {N2} se a ordem não importa?
Em {N1} tentativas independentes, qual é {F1}?
Um deles mede {N1}°.
Divida {N1} na razão {N2}.
Simplifique {F1} completamente.
Resolva {F1}. x = ?
Resolva: {F1} e {F2}.
Resolva {F1}.
Qual é o menor fator primo de {N1}?
Quanto é {N1}% de {N2}?
Escreva {N1} cm em metros.
Escreva {F1} como decimal.
log na base {N1} de {N2} = ?
(Se {N1} for primo, digite {N2}.)
(escreva como {F1})
Qual número vezes {N1} dá {N2}?
Comece em {N1} e conte {N2} para a frente.
Comece em {N1} e conte {N2} para trás.
{N1} dezenas + {N2} unidades = {N3}
{F1}: escreva {N1} e vai {N2}.
Então {F1}.
Resposta: {N1}.
Comece com {N1}.
{N1} ÷ {N2} = {N3}, resto {N4}.
ano {N1}
{N1} anos
{N1} d.C.
{N1} a.C.
Somar até {N1}
Contar até {N1}
{N1} graus
{N1} segundos
Encontre {F1}."""
F["por"] = ({"FILL": "Preencha a lacuna: {0}", "WWM": "Qual palavra significa: “{0}”?", "WDM": "O que significa “{0}”?", "TIM": "Esse é o significado de “{0}”."},
            ["Preencha a lacuna: As pessoas bebem _____ todos os dias.", "Qual palavra significa: “Um líquido transparente que as pessoas bebem.”?", "O que significa “água”?", "Esse é o significado de “água”."])
P["ind"] = """Sebuah kantong berisi {N1} bola merah dan {N2} bola biru.
Suatu penyakit menyerang {N1} dari semua orang.
Sebuah persegi panjang memiliki panjang {N1} cm dan lebar {N2} cm.
Sebuah segitiga siku-siku memiliki sisi miring {N1} dan sudut {N2}°.
Sebuah segitiga siku-siku memiliki sisi miring {N1} dan salah satu sisi {N2}.
Sebuah segitiga siku-siku memiliki sisi siku-siku {N1} dan {N2}.
Sebuah tes mendeteksinya pada {N1} orang sakit dan keliru menyatakan positif pada {N2} orang sehat.
Sebuah percobaan berhasil dengan peluang {N1}.
Sebuah segitiga memiliki sudut {N1}° dan {N2}°.
Sebuah rantai dua keadaan berpindah dari A ke B dengan peluang {N1} dan dari B ke A dengan peluang {N2}.
Hitung integral {F1} dx dari {N1} sampai {N2}.
Tentukan {F1} ketika x = {N1}.
Tentukan suku nomor {N1} dari barisan {F1}
Tentukan FPB dari {N1} dan {N2}.
Tentukan KPK dari {N1} dan {N2}.
Tentukan luas lingkaran berjari-jari {N1}, sampai {N2} angka desimal.
Tentukan keliling lingkaran berjari-jari {N1}, sampai {N2} angka desimal.
Tentukan koefisien {F1} dalam deret Taylor dari {F2} di sekitar {N1}.
Tentukan determinan dari {F1}.
Tentukan hasil kali titik dari {F1} dan {F2}.
Tentukan gradien garis yang melalui {F1} dan {F2}.
Tentukan bagian imajiner dari {F1}.
Tentukan bagian real dari {F1}.
Tentukan nilai eigen terbesar dari {F1}.
Tentukan kemiringan kuadrat terkecil b untuk titik-titik {F1}.
Tentukan limit ketika x → {N1} dari {F1}.
Tentukan besar vektor {F1}.
Tentukan rata-rata dari {F1}.
Tentukan median dari {F1}.
Tentukan varians populasi dari {F1}.
Tentukan jari-jari kekonvergenan deret {F1} (n dari {N1} sampai ∞).
Tentukan jangkauan dari {F1}.
Tentukan sisi samping sudut tersebut, sampai {N1} angka desimal.
Tentukan sisi di depan sudut tersebut, sampai {N1} angka desimal.
Tentukan jumlah {N1} suku pertama deret geometri dengan suku pertama {N2} dan rasio {N3}.
Tentukan jumlah tak hingga deret geometri dengan suku pertama {N1} dan rasio {N2}.
Untuk {F1}, tentukan akar terbesar dari persamaan karakteristik.
Berapa sentimeter dalam {N1} m?
Berapa gram dalam {N1} kg?
Berapa meter dalam {N1} km?
Berapa mililiter dalam {N1} liter?
Ada berapa satuan dalam {N1}?
Ada berapa puluhan dalam {N1}?
Ada berapa cara menyusun {N1} dari {N2} benda berbeda dalam satu baris?
Ada berapa cara memilih {N1} benda dari {N2} jika urutan tidak penting?
Dalam {N1} percobaan independen, berapakah {F1}?
Salah satunya {N1}°.
Bagilah {N1} dengan perbandingan {N2}.
Sederhanakan {F1} sepenuhnya.
Selesaikan {F1}. x = ?
Selesaikan: {F1} dan {F2}.
Selesaikan {F1}.
Berapakah faktor prima terkecil dari {N1}?
Berapakah {N1}% dari {N2}?
Tuliskan {N1} cm dalam meter.
Tuliskan {F1} sebagai desimal.
log basis {N1} dari {N2} = ?
(Jika {N1} prima, ketik {N2}.)
(tuliskan seperti {F1})
Bilangan berapa dikali {N1} hasilnya {N2}?
Mulai dari {N1} dan hitung maju {N2}.
Mulai dari {N1} dan hitung mundur {N2}.
{N1} puluhan + {N2} satuan = {N3}
{F1}: tulis {N1}, simpan {N2}.
Jadi {F1}.
Jawaban {N1}.
Mulai dengan {N1}.
{N1} ÷ {N2} = {N3} sisa {N4}.
tahun {N1}
{N1} tahun
{N1} M
{N1} SM
Penjumlahan sampai {N1}
Berhitung sampai {N1}
{N1} derajat
{N1} detik
Tentukan {F1}."""
F["ind"] = ({"FILL": "Lengkapi bagian yang kosong: {0}", "WWM": "Kata mana yang berarti: “{0}”", "WDM": "Apa arti “{0}”?", "TIM": "Itulah arti “{0}”."},
            ["Lengkapi bagian yang kosong: Orang minum _____ setiap hari.", "Kata mana yang berarti: “Cairan bening yang diminum orang.”", "Apa arti “air”?", "Itulah arti “air”."])
P["swh"] = """Mfuko una mipira {N1} myekundu na mipira {N2} ya buluu.
Ugonjwa huathiri {N1} ya watu.
Mstatili una urefu wa {N1} cm na upana wa {N2} cm.
Pembetatu mraba ina hipotenusi {N1} na pembe ya {N2}°.
Pembetatu mraba ina hipotenusi {N1} na upande mmoja wa {N2}.
Pembetatu mraba ina pande fupi {N1} na {N2}.
Kipimo hugundua ugonjwa kwa {N1} ya wagonjwa na kwa makosa husema ni chanya kwa {N2} ya watu wenye afya.
Jaribio hufanikiwa kwa uwezekano wa {N1}.
Pembetatu ina pembe za {N1}° na {N2}°.
Mnyororo wa hali mbili huhama kutoka A hadi B kwa uwezekano wa {N1} na kutoka B hadi A kwa uwezekano wa {N2}.
Tathmini kamilisho ya {F1} dx kutoka {N1} hadi {N2}.
Tafuta {F1} wakati x = {N1}.
Tafuta kipengele namba {N1} cha mfuatano {F1}
Tafuta kigawanyo kikubwa cha shirika cha {N1} na {N2}.
Tafuta kigawe kidogo cha shirika cha {N1} na {N2}.
Tafuta eneo la duara lenye nusukipenyo {N1}, hadi nafasi {N2} ya desimali.
Tafuta mzingo wa duara lenye nusukipenyo {N1}, hadi nafasi {N2} ya desimali.
Tafuta mgawo wa {F1} katika mfululizo wa Taylor wa {F2} kuzunguka {N1}.
Tafuta diterminanti ya {F1}.
Tafuta zao la nukta la {F1} na {F2}.
Tafuta mwinuko wa mstari unaopita {F1} na {F2}.
Tafuta sehemu ya kufikirika ya {F1}.
Tafuta sehemu halisi ya {F1}.
Tafuta thamani eigen kubwa zaidi ya {F1}.
Tafuta mwinuko b wa miraba midogo zaidi kwa nukta {F1}.
Tafuta kikomo cha {F1} wakati x → {N1}.
Tafuta ukubwa wa vekta {F1}.
Tafuta wastani wa {F1}.
Tafuta wastani wa kati wa {F1}.
Tafuta varians ya kundi zima la {F1}.
Tafuta nusukipenyo cha muungano wa mfululizo {F1} (n kutoka {N1} hadi ∞).
Tafuta masafa ya {F1}.
Tafuta upande ulio karibu na pembe, hadi nafasi {N1} za desimali.
Tafuta upande ulio mkabala na pembe, hadi nafasi {N1} za desimali.
Tafuta jumla ya vipengele {N1} vya kwanza vya mfululizo wa kijiometri wenye kipengele cha kwanza {N2} na uwiano {N3}.
Tafuta jumla hadi isiyo na mwisho ya mfululizo wa kijiometri wenye kipengele cha kwanza {N1} na uwiano {N2}.
Kwa {F1}, tafuta mzizi mkubwa zaidi wa mlinganyo bainishi.
Kuna sentimita ngapi katika {N1} m?
Kuna gramu ngapi katika {N1} kg?
Kuna mita ngapi katika {N1} km?
Kuna mililita ngapi katika lita {N1}?
Kuna mamoja mangapi katika {N1}?
Kuna makumi mangapi katika {N1}?
Kuna njia ngapi za kupanga vitu {N1} kati ya vitu {N2} tofauti katika mstari?
Kuna njia ngapi za kuchagua vitu {N1} kati ya {N2} ikiwa mpangilio haujalishi?
Katika majaribio {N1} huru, {F1} ni nini?
Moja ni {N1}°.
Gawanya {N1} kwa uwiano {N2}.
Rahisisha {F1} kikamilifu.
Tatua {F1}. x = ?
Tatua: {F1} na {F2}.
Tatua {F1}.
Kigawo tasa kidogo zaidi cha {N1} ni kipi?
{N1}% ya {N2} ni ngapi?
Andika {N1} cm kwa mita.
Andika {F1} kama desimali.
log ya msingi {N1} ya {N2} = ?
(Ikiwa {N1} ni namba tasa, andika {N2}.)
(iandike kama {F1})
Namba gani ikizidishwa na {N1} ni {N2}?
Anza kwa {N1} na uhesabu mbele {N2}.
Anza kwa {N1} na uhesabu nyuma {N2}.
makumi {N1} + mamoja {N2} = {N3}
{F1}: andika {N1}, beba {N2}.
Kwa hiyo {F1}.
Jibu {N1}.
Anza na {N1}.
{N1} ÷ {N2} = {N3} baki {N4}.
mwaka {N1}
miaka {N1}
{N1} BK
{N1} KK
Kujumlisha hadi {N1}
Kuhesabu hadi {N1}
nyuzi {N1}
sekunde {N1}
Tafuta {F1}."""
F["swh"] = ({"FILL": "Jaza pengo: {0}", "WWM": "Neno lipi lina maana: “{0}”", "WDM": "“{0}” ina maana gani?", "TIM": "Hiyo ndiyo maana ya “{0}”."},
            ["Jaza pengo: Watu hunywa _____ kila siku.", "Neno lipi lina maana: “Kimiminika safi ambacho watu hunywa.”", "“maji” ina maana gani?", "Hiyo ndiyo maana ya “maji”."])
P["hau"] = """Jaka tana da ƙwallaye ja guda {N1} da shuɗi guda {N2}.
Wata cuta tana shafar {N1} na mutane.
Murabba'i mai tsawo yana da tsawon {N1} cm da faɗin {N2} cm.
Alwatika mai kusurwa madaidaiciya yana da gefe mafi tsawo {N1} da kusurwa {N2}°.
Alwatika mai kusurwa madaidaiciya yana da gefe mafi tsawo {N1} da wani gefe {N2}.
Alwatika mai kusurwa madaidaiciya yana da gajerun gefuna {N1} da {N2}.
Wani gwaji yana gano ta a cikin {N1} na marasa lafiya kuma yana cewa tabbatacce bisa kuskure ga {N2} na masu lafiya.
Wani gwaji yana yin nasara da yiwuwar {N1}.
Alwatika yana da kusurwoyi {N1}° da {N2}°.
Sarka mai yanayi biyu tana motsawa daga A zuwa B da yiwuwar {N1} kuma daga B zuwa A da yiwuwar {N2}.
Ƙididdige integral na {F1} dx daga {N1} zuwa {N2}.
Nemo {F1} idan x = {N1}.
Nemo lamba ta {N1} a jerin {F1}
Nemo HCF na {N1} da {N2}.
Nemo LCM na {N1} da {N2}.
Nemo fili na da'ira mai radius {N1}, zuwa lambobi {N2} bayan ɗigo.
Nemo kewayen da'ira mai radius {N1}, zuwa lambobi {N2} bayan ɗigo.
Nemo coefficient na {F1} a cikin jerin Taylor na {F2} kusa da {N1}.
Nemo determinant na {F1}.
Nemo dot product na {F1} da {F2}.
Nemo gangaren layin da ya ratsa {F1} da {F2}.
Nemo ɓangaren hasashe na {F1}.
Nemo ɓangaren gaske na {F1}.
Nemo mafi girman eigenvalue na {F1}.
Nemo gangaren least-squares b don maki {F1}.
Nemo iyaka yayin da x → {N1} na {F1}.
Nemo girman vector {F1}.
Nemo matsakaicin {F1}.
Nemo tsakiyar ƙima na {F1}.
Nemo variance na yawan jama'a na {F1}.
Nemo radius na haɗuwa na jerin {F1} (n daga {N1} zuwa ∞).
Nemo kewayon {F1}.
Nemo gefen da ke kusa da kusurwar, zuwa lambobi {N1} bayan ɗigo.
Nemo gefen da ke gaban kusurwar, zuwa lambobi {N1} bayan ɗigo.
Nemo jimillar lambobi {N1} na farko na jerin geometric mai lamba ta farko {N2} da rabo {N3}.
Nemo jimilla zuwa marar iyaka na jerin geometric mai lamba ta farko {N1} da rabo {N2}.
Don {F1}, nemo babban tushe na characteristic equation.
Santimita nawa ne a cikin {N1} m?
Giram nawa ne a cikin {N1} kg?
Mita nawa ne a cikin {N1} km?
Mililita nawa ne a cikin lita {N1}?
Ɗaya-ɗaya nawa ne a cikin {N1}?
Goma-goma nawa ne a cikin {N1}?
Ta hanyoyi nawa za ka iya jera {N1} daga cikin abubuwa {N2} daban-daban a layi?
Ta hanyoyi nawa za ka iya zaɓar abubuwa {N1} daga {N2} idan tsari bai da muhimmanci?
A cikin gwaje-gwaje {N1} masu zaman kansu, menene {F1}?
Ɗaya shine {N1}°.
Raba {N1} a cikin rabo {N2}.
Sauƙaƙa {F1} gaba ɗaya.
Warware {F1}. x = ?
Warware: {F1} da {F2}.
Warware {F1}.
Menene mafi ƙanƙantar prime factor na {N1}?
Menene {N1}% na {N2}?
Rubuta {N1} cm a mita.
Rubuta {F1} a matsayin decimal.
log mai tushe {N1} na {N2} = ?
(Idan {N1} lambar prime ce, rubuta {N2}.)
(rubuta shi kamar {F1})
Wace lamba idan an ninka ta da {N1} za ta zama {N2}?
Fara daga {N1} ka ƙirga gaba {N2}.
Fara daga {N1} ka ƙirga baya {N2}.
goma {N1} + ɗaya {N2} = {N3}
{F1}: rubuta {N1}, ɗauki {N2}.
Don haka {F1}.
Amsa {N1}.
Fara da {N1}.
{N1} ÷ {N2} = {N3} saura {N4}.
shekara {N1}
shekaru {N1}
{N1} miladiyya
{N1} kafin miladiyya
Ƙari har zuwa {N1}
Ƙirga har zuwa {N1}
digiri {N1}
daƙiƙa {N1}
Nemo {F1}."""
F["hau"] = ({"FILL": "Cike gurbin: {0}", "WWM": "Wace kalma ce ke nufin: “{0}”", "WDM": "Me “{0}” ke nufi?", "TIM": "Wannan shine ma'anar “{0}”."},
            ["Cike gurbin: Mutane suna shan _____ kowace rana.", "Wace kalma ce ke nufin: “Abin sha mai haske da mutane ke sha.”", "Me “ruwa” ke nufi?", "Wannan shine ma'anar “ruwa”."])
