import regex as re
import unicodedata
import csv

diccionario = {}

V = r"([aeiouáéíóúü]|y$)"
C = r"([bcdfghjklmnñpqrstvwxyz]|ll|ch|rr)"
R1 = fr"{V}{C}{V}"
R2A = fr"({V}[pcbgf][rl]{V})"
R2B = fr"({V}[dt]r{V})"
R2C = fr"({V}{C}{C}{V})"
R3A = fr"({V}(({C}[pcbgf][rl])|({C}[dt]r)){V})"
R3B = fr"({V}[bdnmlr]s{C}{V})"
R3C = fr"({V}st{C}{V})"
R4 = fr"({V}(([bdnmlr]s)|(st))[pcbgf][rl]{V})"
R5BI = fr"([aeo][íú])|([íú][aeo])"
R5BII = fr"aá|aa|áa|ée|eé|ee|íi|ií|ii|óo|oó|oo|úu|uú|uu"
R5BIII = fr"([aeo][aeo])|([aeo][áéó])|([áéó][aeo])"
palabraTildada = fr"(.*)(?P<acento>[áéíóú])(.*)"
notAguda = fr"(?P<cabeza>.*)(?P<tonica>{V})(?P<cuerpo>.*)(?P<vocal>{V})(?P<NoS>[n,s]?)"
notLlana = fr"(?P<cabeza>.*)(?P<tonica>{V})(?P<cola>{C})"

er_silabas = re.compile(
    f'(?i)(?P<R1>{R1})|(?P<R2A>{R2A})|(?P<R2B>{R2B})|(?P<R2C>{R2C})|(?P<R3A>{R3A})|(?P<R3B>{R3B})|(?P<R3C>{R3C})|(?P<R4>{R4})|(?P<R5BI>{R5BI})|(?P<R5BII>{R5BII})|(?P<R5BIII>{R5BIII})')
er_tildada = re.compile(f'(?i){palabraTildada}')
er_notAguda = re.compile(f'(?i){notAguda}')
er_notLlana = re.compile(f'(?i){notLlana}')
er_consonante = re.compile(f'(.*)([AEIOUÁÉÍÓÚÜ])(?P<terminacion>.*)')
er_asonante = re.compile(f'{V}')


def cargar_bbdd():
    try:
        with open('diccionario.csv', newline='', encoding='utf-8') as archivo_csv:
            reader = csv.reader(archivo_csv)
            for fila in reader:
                diccionario[fila[0]] = {'silabada': fila[1], 'entonada': fila[2], 'consonante': fila[3],
                                        'asonante': fila[4]}
    except FileNotFoundError:
        print('No se encontro la bbdd')


def guardar_bbdd():
    with open('diccionario.csv', mode='w', newline='', encoding='utf-8') as archivo_csv:
        writer = csv.writer(archivo_csv)
        for palabra, datos in diccionario.items():
            writer.writerow([palabra, datos['silabada'], datos['entonada'], datos['consonante'], datos['asonante']])


def quitar_tildes(letra):
    letra = unicodedata.normalize("NFD", letra)  # Forma unicode descompuesta(base+marca)
    letra = re.sub(r"\u0301", "",
                   letra)  # Sustituyo 0301 que es la codificacion unicode del acento por una cadena vacía, eliminando así la marca
    letra = unicodedata.normalize("NFC", letra)  # Forma unicode compuesta, ahora la letra no tiene acento
    return letra


def silabar(palabra):
    if palabra in diccionario:
        return diccionario[palabra]['silabada'].split(",")
    silabada = list()
    s = er_silabas.search(palabra)
    if (s['R1'] is not None) | (s['R2A'] is not None) | (s['R2B'] is not None):
        separacion = 1
    elif (s['R2C'] is not None) | (s['R3A'] is not None):
        separacion = 2
    else:
        separacion = 3
    fin = s.start() + separacion
    silabada.append(palabra[:fin])
    s = er_silabas.search(palabra[fin:])
    while s:
        if (s['R1'] is not None) | (s['R2A'] is not None) | (s['R2B'] is not None) | (s['R5BI'] is not None) | (
                s['R5BII'] is not None) | (s['R5BIII'] is not None):
            separacion = 1
        elif (s['R2C'] is not None) | (s['R3A'] is not None):
            separacion = 2
        else:
            separacion = 3
        silabada.append(palabra[fin:s.start() + separacion + fin])
        fin += separacion + s.start()
        s = er_silabas.search(palabra[fin:])
    silabada.append(palabra[fin:])
    return silabada


def entonar(palabra):
    if palabra in diccionario:
        return diccionario[palabra]['entonada']
    entonada = str()
    s = er_tildada.fullmatch(palabra)
    if s:
        entonada = s[1] + quitar_tildes(s[2].upper()) + s[3]
        return entonada
    else:
        s = er_notAguda.fullmatch(palabra)
        if s:
            entonada = s['cabeza'] + quitar_tildes(s['tonica'].upper()) + s['cuerpo'] + s['vocal'] + s['NoS']
            return entonada
        else:
            s = er_notLlana.fullmatch(palabra)
            entonada = s['cabeza'] + quitar_tildes(s['tonica'].upper()) + s['cola']
            return entonada


def rima(palabra):
    rimas_consonantes = list()
    rimas_asonantes = list()
    for rima, datos in diccionario.items():
        if diccionario[rima]['consonante'] == diccionario[palabra]['consonante']:
            rimas_consonantes.append(rima)
        elif diccionario[rima]['asonante'] == diccionario[palabra]['asonante']:
            rimas_asonantes.append(rima)
    print(palabra, '\n tiene rima consonante con: ', rimas_consonantes, '\n tiene rima asonante con: ', rimas_asonantes)


def registrar_datos(palabra):
    entonada = entonar(palabra)
    silabada = silabar(palabra)
    if palabra not in diccionario:
        diccionario[palabra] = {'silabada': '', 'entonada': '', 'consonante': '', 'asonante': ''}
        s = er_consonante.fullmatch(entonada)
        consonante = s['terminacion']
        asonante = "".join(er_asonante.findall(consonante))
        diccionario[palabra]['silabada'] = ','.join(
            silabada)  # la guardo como una cadena de silabas separadas por , para poder volver a transformarla en formato lista cuando cargue el archivo csv
        diccionario[palabra]['entonada'] = entonada
        diccionario[palabra]['consonante'] = consonante
        diccionario[palabra]['asonante'] = asonante


# Programa:
exit = False
cargar_bbdd()
print(silabar('hola'))
while not exit:
    print(
        "(1)Silabar palabra.\n(2)Entonar palabra.\n(3)Obtener palabras que riman con la palabra.\n(4)Justificar palabra.\n(5)Salir. ")
    opcion = int(input("Introduce una opcion: "))
    if opcion == 1:

        palabra = input("Introduce una palabra: ")
        registrar_datos(palabra)
        silabada = silabar(palabra)
        silabada = '-'.join(silabada)
        print(silabada)

    elif opcion == 2:
        palabra = input("Introduce una palabra: ")
        registrar_datos(palabra)
        print(entonar(palabra))

    elif opcion == 3:
        palabra = input("Introduce una palabra: ")
        registrar_datos(palabra)
        rima(palabra)

    elif opcion == 4:
        palabra = input("Introduce una palabra: ")
        registrar_datos(palabra)

    elif opcion == 5:
        guardar_bbdd()
        exit = True

    else:
        print("Opcion invalida.")
