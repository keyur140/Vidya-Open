import json,glob,os,re,sys
os.chdir('/home/user/work/vidya-open')
s=json.load(open('vidya/mt_review/spa.json'))['items']
M={'Explica':'Explicar','Describe':'Describir','Nombra':'Nombrar','Usa':'Usar','Escribe':'Escribir','Lee':'Leer','Distingue':'Distinguir','Sigue':'Seguir',
'Encuentra':'Encontrar','Elige':'Elegir','Guarda':'Guardar','Cuenta':'Contar','Da':'Dar','Enumera':'Enumerar','Construye':'Construir','Evita':'Evitar',
'Enhebra':'Enhebrar','Toca':'Tocar','Llévate':'Llevarse','Alinea':'Alinear','Mezcla':'Mezclar','Marca':'Marcar','Copia':'Copiar','Dibuja':'Dibujar',
'Siembra':'Sembrar','Identifica':'Identificar','Registra':'Registrar','Calcula':'Calcular','Haz':'Hacer','Lleva':'Llevar','Decide':'Decidir',
'Prepárate':'Prepararse','Di':'Decir','Encuéntralas':'Encontrarlas','Relaciona':'Relacionar','Clasifica':'Clasificar','Convierte':'Convertir',
'Detecta':'Detectar','Crea':'Crear','Toma':'Tomar','Respeta':'Respetar','Trata':'Tratar','Practica':'Practicar','Mantén':'Mantener','Compón':'Componer',
'Habla':'Hablar','Vuelve':'Volver','Úsala':'Usarla','Ordena':'Ordenar','Comprueba':'Comprobar','Aprende':'Aprender','Pon':'Poner','Mide':'Medir','Sé':'Ser',
'Busca':'Buscar','Resuelve':'Resolver','Compara':'Comparar','Muestra':'Mostrar','Escucha':'Escuchar','Planifica':'Planificar','Reconoce':'Reconocer'}
out={}
for f in glob.glob('app/packs/*-en.json'):
    for sk in json.load(open(f))['skills']:
        for o in sk.get('objectives',[]):
            if o not in s: continue
            tr=s[o]['tr']; w=tr.split()[0]
            if w in M:
                new=M[w]+tr[len(w):]
                out[o]={'tr':new,'why':'objective under "Lo que aprenderás": infinitive, like the other objectives'}
                print(w,'|',tr,'=>',new)
json.dump(out,open('/home/user/work/review/spa_sweeps/obj_inf.json','w'),ensure_ascii=False,indent=1)
print(len(out))
