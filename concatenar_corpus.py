import os
import re

# ================= CONFIGURA AQUÍ =================
carpeta = "Mi_Corpus"           # carpeta donde están los guiones .txt
salida = "corpus_espanol.txt"
# =================================================

def limpiar_guion(texto):
    """
    Limpieza base para guiones de películas.
    Conserva el texto útil, pero elimina exceso de símbolos,
    espacios y algunas marcas comunes de formato.
    """
    texto = texto.replace("\ufeff", " ")
    texto = re.sub(r"\r", "\n", texto)

    # Quitar encabezados técnicos frecuentes
    texto = re.sub(
        r"^\s*(fade in:|fade out\.?|cut to:|dissolve to:)\s*$",
        "",
        texto,
        flags=re.IGNORECASE | re.MULTILINE
    )

    # Quitar líneas tipo numeración sola
    texto = re.sub(r"^\s*\d+\s*$", "", texto, flags=re.MULTILINE)

    # Quitar exceso de espacios
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)

    return texto.strip()

# ====================== EJECUCIÓN ======================
if not os.path.exists(carpeta):
    print(f"No se encontró la carpeta: {carpeta}")
    raise SystemExit

archivos_txt = [f for f in os.listdir(carpeta) if f.lower().endswith(".txt")]
print(f"Se encontraron {len(archivos_txt)} archivos .txt\n")

with open(salida, "w", encoding="utf-8") as outfile:
    for i, nombre_archivo in enumerate(sorted(archivos_txt), 1):
        ruta = os.path.join(carpeta, nombre_archivo)
        print(f"[{i}/{len(archivos_txt)}] Procesando: {nombre_archivo}")

        with open(ruta, "r", encoding="utf-8", errors="ignore") as infile:
            contenido = infile.read()

        contenido_limpio = limpiar_guion(contenido)

        outfile.write(f"\n\n=== INICIO DE GUIÓN: {nombre_archivo} ===\n\n")
        outfile.write(contenido_limpio)
        outfile.write(f"\n\n=== FIN DE GUIÓN: {nombre_archivo} ===\n\n")

print(f"\n¡Listo! Archivo creado: {salida}")
print(f"Tamaño final: {os.path.getsize(salida) / (1024*1024):.1f} MB")
print("El corpus ya está limpio y listo para usar en la app.")