# UI audit 662 (PASS, 0 serious, 48 minor): every minor fixed, plus the same change in sister strings (consistency)
# and the scan fixes (y -> e before i/hi, o -> u before o/ho, no article on topic names, check = verificación).
# FIX: en -> new Spanish text.  Kept with a reason: review/spa_ui_kept_662.json.
import json, re
FIX = {
 # audit 662 minors
 'Foundation tier': 'Nivel básico',
 'Higher tier': 'Nivel superior',
 'Figurative language': 'Lenguaje figurado',
 'Romanised spelling is shown where available. Installing a font for this script will fix it.': 'Se muestra la transcripción romanizada cuando está disponible. Instalar una fuente para este sistema de escritura lo solucionará.',
 'Regional histories': 'Historia regional',
 'Cleaning and hygiene': 'Limpieza e higiene',
 'Last checked': 'Última verificación',
 '🎓 See my {0} certificate': '🎓 Ver mi certificado de {0}',
 '⬇ Save all {0} for offline ({1})': '⬇ Guardar todos los cursos ({0}) para usar sin conexión ({1})',
 'Dental medicine': 'Odontología',
 'Information science': 'Ciencia de la información',
 'Best next for me': 'Las más adecuadas para mí ahora',
 'No lesson matches all of these. Remove a filter to see more.': 'Ninguna lección cumple todos estos filtros. Quita un filtro para ver más.',
 'Flip the card': 'Voltear la tarjeta',
 'Medieval world': 'Mundo medieval',
 'Each source sentence is fingerprinted, so anyone can repeat the check.': 'Cada frase de las fuentes recibe una huella digital, para que cualquiera pueda repetir la verificación.',
 'Practice with hints, a mistakes list and reviews spaced over days': 'Práctica con pistas, una lista de errores y repasos espaciados a lo largo de varios días',
 '· re-check due': '· pendiente de nueva verificación',
 '{0} independent publisher groups agree so far': '{0} grupos editoriales independientes coinciden hasta ahora',
 'A fact that was not checked is never shown as checked. A machine translation always says so.': 'Un dato sin verificar nunca se muestra como verificado. Una traducción automática siempre lo indica.',
 'Animals and plants around us': 'Animales y plantas que nos rodean',
 'Building and civil engineering': 'Construcción e ingeniería civil',
 'Basics course': 'Curso de nociones básicas',
 'Social media marketing': 'Marketing en redes sociales',
 'Battery saver uses a black screen and no moving effects. It saves the most power on phones with OLED screens.': 'El ahorro de batería usa una pantalla negra, sin efectos en movimiento. Donde más energía ahorra es en los teléfonos con pantalla OLED.',
 'World literature': 'Literatura universal',
 'Nature and weather': 'Naturaleza y tiempo atmosférico',
 'Modern world': 'Mundo moderno',
 'Teacher training with subject specialisation': 'Formación docente con especialización en una materia',
 'Imaging basics': 'Nociones básicas de diagnóstico por imagen',
 'Research mathematics': 'Matemáticas de investigación',
 'Shown above in {0}. Switch on the on-device AI in Settings for a personal explanation.': 'Se muestra arriba en {0}. Activa la IA del dispositivo en Ajustes para obtener una explicación personalizada.',
 'International security studies': 'Estudios de seguridad internacional',
 'Camera and lighting': 'Cámara e iluminación',
 'It is fine not to know. Guessing would start you too high.': 'No pasa nada por no saberlo. Si adivinaras, empezarías en un nivel demasiado alto.',
 'This course could not be downloaded just now. Please try again in a moment.': 'No se pudo descargar este curso ahora mismo. Vuelve a intentarlo en un momento.',
 'Recommended next:': 'Siguiente paso recomendado:',
 'Mastered': 'Dominada',
 '🏆 Take the {0} test for a certificate': '🏆 Hacer la prueba {0} para obtener un certificado',
 'For teachers and subject experts: check the facts of lessons still waiting for three independent publishers, and approve them by name.': 'Para docentes y especialistas en la materia: verifica los datos de las lecciones que aún esperan la confirmación de tres editoriales independientes y apruébalas con tu nombre.',
 'Easiest levels first. Check each fact against a source you trust (a textbook, a syllabus, an official website). Approve only what you would teach.': 'Primero los niveles más fáciles. Verifica cada dato con una fuente de confianza (un libro de texto, un programa de estudios, una web oficial). Aprueba solo lo que enseñarías.',
 'Military and defence': 'Ciencias militares y defensa',
 'No tracking: no analytics, no fingerprinting, no profiling.': 'Sin rastreo: sin analítica, sin huella digital del dispositivo, sin elaboración de perfiles.',
 'Sketching ideas': 'Hacer bocetos de ideas',
 'Waste and hygiene in communities': 'Residuos e higiene en las comunidades',
 'Teacher training without subject specialisation': 'Formación docente sin especialización en una materia',
 'Every language counted.': 'Todos los idiomas cuentan.',
 '✅ Checked facts': '✅ Datos verificados',
 # sister strings (same change, for consistency)
 '1 independent publisher group agrees so far': '1 grupo editorial independiente coincide hasta ahora',
 '⭐ Mastered.': '⭐ Dominada.',
 'New': 'Nueva',
 'Easiest to read first': 'Las más fáciles de leer primero',
 'Due for review first': 'Las pendientes de repaso primero',
 'For teachers and subject experts: check the facts of lessons that are still waiting for three independent publishers, and approve them by name.': 'Para docentes y especialistas en la materia: verifica los datos de las lecciones que todavía esperan la confirmación de tres editoriales independientes y apruébalas con tu nombre.',
 'A learning record created on this device. It is not an official qualification. The fingerprint shows the details were not changed: check it in Vidya Open → My certificates → Check a certificate.': 'Un registro de aprendizaje creado en este dispositivo. No es una titulación oficial. La huella digital muestra que los datos no se han cambiado: verifícalo en Vidya Open → Mis certificados → Verificar un certificado.',
 # scan fixes (same rules as the minors above)
 'Maternal and child health': 'Salud materna e infantil',
 'Light or dark colours': 'Colores claros u oscuros',
 'Weather and seasons': 'Tiempo atmosférico y estaciones',
}
bad = 0
for en, tr in FIX.items():
    if sorted(re.findall(r'\{\d\}', en)) != sorted(re.findall(r'\{\d\}', tr)): print('PLACEHOLDER', en); bad += 1
    if sorted(re.findall(r'\d+(?:\.\d+)?', en)) != sorted(re.findall(r'\d+(?:\.\d+)?', tr)): print('NUM', en, '|', tr); bad += 1
json.dump(FIX, open('/home/user/work/review/decisions/spa_ui_fix662.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(FIX), 'bad', bad)
