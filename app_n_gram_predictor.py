import streamlit as st
from collections import defaultdict, Counter
import re
import random
import pickle
from pathlib import Path
import os

# ========================= RUTAS BASE =========================
APP_DIR = Path(__file__).resolve().parent
DOTENV_PATH = APP_DIR / ".env"

# ========================= CARGA .ENV =========================
try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=DOTENV_PATH, override=True)
except Exception:
    pass

# ========================= CONFIGURACIÓN =========================
st.set_page_config(
    page_title="CineScript Predictor",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================= ESTILOS =========================
st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: "Inter", "Segoe UI", sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(180,30,50,0.18), transparent 30%),
        radial-gradient(circle at top right, rgba(240,180,60,0.10), transparent 25%),
        linear-gradient(180deg, #0b0b10 0%, #11111a 45%, #171723 100%);
    color: #f4f4f4;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101014 0%, #16161d 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}

h1, h2, h3, h4, h5 {
    color: #ffffff !important;
}

p, label, div, span, li {
    color: #ececec;
}

.hero {
    position: relative;
    padding: 2.2rem;
    border-radius: 26px;
    overflow: hidden;
    margin-bottom: 1.2rem;
    border: 1px solid rgba(255,255,255,0.10);
    box-shadow: 0 14px 40px rgba(0,0,0,0.32);
    background:
        linear-gradient(rgba(0,0,0,0.42), rgba(0,0,0,0.72)),
        url("https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=1600&q=80");
    background-size: cover;
    background-position: center;
}

.hero-title {
    font-size: 2.7rem;
    font-weight: 800;
    color: white;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    font-size: 1.05rem;
    line-height: 1.8;
    color: #f4f4f4;
    max-width: 860px;
}

.metric-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 20px;
    padding: 1rem;
    text-align: center;
    box-shadow: 0 8px 24px rgba(0,0,0,0.18);
}

.metric-title {
    font-size: 0.95rem;
    color: #d7d7d7;
    margin-bottom: 0.4rem;
}

.metric-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: white;
}

.info-card {
    background: linear-gradient(135deg, rgba(188,25,45,0.20), rgba(255,190,70,0.10));
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 20px;
    padding: 1rem 1.1rem;
    margin: 0.7rem 0 1rem 0;
}

.output-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 1.2rem;
    line-height: 1.9;
    font-size: 1.04rem;
    white-space: pre-wrap;
}

div[data-baseweb="input"] > div,
div[data-baseweb="base-input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div {
    background: #1d1d28 !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 14px !important;
}

.stTextInput input,
.stNumberInput input,
textarea {
    color: white !important;
    background: #1d1d28 !important;
}

.stButton > button {
    background: linear-gradient(90deg, #b51d33, #f2a93b) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    padding: 0.7rem 1rem !important;
    box-shadow: 0 8px 20px rgba(0,0,0,0.22);
}

.stDownloadButton > button {
    background: linear-gradient(90deg, #2a2a36, #444456) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
}

.streamlit-expanderHeader {
    background: #1a1a24 !important;
    color: white !important;
    border-radius: 12px !important;
}

details {
    background: rgba(255,255,255,0.02);
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.06);
    padding: 0.2rem 0.4rem;
}

pre, code {
    color: #f4f4f4 !important;
    background: #181821 !important;
    border-radius: 12px !important;
}

.stSlider p {
    color: white !important;
}

hr {
    border-color: rgba(255,255,255,0.10);
}
</style>
""", unsafe_allow_html=True)

# ========================= PORTADA =========================
st.markdown("""
<div class="hero">
    <div class="hero-title">🎬 CineScript Predictor</div>
    <div class="hero-subtitle">
        Genera continuaciones de texto a partir de un corpus de guiones de películas
        usando modelos de n-gramas con <b>backoff automático hasta 9-gramas</b>.
        Si el contexto elegido no existe, el sistema baja progresivamente de orden
        hasta encontrar una continuación posible.
    </div>
</div>
""", unsafe_allow_html=True)

# ========================= ARCHIVOS =========================
corpus_folder = APP_DIR / "Mi_Corpus"
corpus_file = APP_DIR / "corpus_espanol.txt"

if not corpus_folder.exists():
    st.error("❌ No se encontró la carpeta Mi_Corpus.")
    st.stop()

if not corpus_file.exists():
    st.error("❌ No se encontró el archivo corpus_espanol.txt. Ejecuta primero concatenar_corpus.py.")
    st.stop()

archivos_originales = sorted([f.name for f in corpus_folder.glob("*.txt")])

# ========================= FUNCIONES NLP =========================
@st.cache_data
def cargar_y_tokenizar():
    with open(corpus_file, "r", encoding="utf-8", errors="ignore") as f:
        texto = f.read()
    texto = texto.lower()
    texto = re.sub(r"[^\w\sáéíóúñü]", " ", texto)
    tokens = re.findall(r"\b\w+\b", texto)
    return tokens

def construir_modelo(tokens, n):
    model = defaultdict(Counter)
    for i in range(len(tokens) - n + 1):
        contexto = tuple(tokens[i:i + n - 1]) if n > 1 else ()
        siguiente = tokens[i + n - 1]
        model[contexto][siguiente] += 1
    return model

def guardar_modelo(model, n, mas_comun):
    model_path = APP_DIR / f"model_{n}gram.pkl"
    with open(model_path, "wb") as f:
        pickle.dump((model, mas_comun), f)

def cargar_modelo(n):
    model_path = APP_DIR / f"model_{n}gram.pkl"
    if model_path.exists():
        with open(model_path, "rb") as f:
            return pickle.load(f)
    return None, None

def cargar_o_construir_modelos(tokens, n_max, mas_comun):
    modelos = {}
    for n_actual in range(1, n_max + 1):
        modelo, loaded_mas_comun = cargar_modelo(n_actual)
        if modelo is not None:
            modelos[n_actual] = (modelo, loaded_mas_comun)
        else:
            modelo = construir_modelo(tokens, n_actual)
            guardar_modelo(modelo, n_actual, mas_comun)
            modelos[n_actual] = (modelo, mas_comun)
    return modelos

def obtener_siguiente_palabra_con_backoff(palabras, modelos, n_objetivo, mas_comun, usos_backoff):
    for n_actual in range(n_objetivo, 0, -1):
        modelo, _ = modelos[n_actual]

        if n_actual == 1:
            contexto = ()
        else:
            if len(palabras) < (n_actual - 1):
                continue
            contexto = tuple(palabras[-(n_actual - 1):])

        if contexto in modelo and len(modelo[contexto]) > 0:
            candidatos = list(modelo[contexto].keys())
            pesos = list(modelo[contexto].values())
            siguiente = random.choices(candidatos, weights=pesos, k=1)[0]
            usos_backoff[n_actual] += 1
            return siguiente, n_actual

    usos_backoff[0] += 1
    return mas_comun, 0

# ========================= CARGA CORPUS =========================
tokens = cargar_y_tokenizar()
vocab = Counter(tokens)
mas_comun = vocab.most_common(1)[0][0]

# ========================= MÉTRICAS =========================
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">📚 Archivos del corpus</div>
        <div class="metric-value">{len(archivos_originales)}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">📝 Palabras totales</div>
        <div class="metric-value">{len(tokens):,}</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">🎯 Tamaño del vocabulario</div>
        <div class="metric-value">{len(vocab):,}</div>
    </div>
    """, unsafe_allow_html=True)

# ========================= SIDEBAR =========================
with st.sidebar:
    st.markdown("## ⚙️ Configuración")
    st.write("Ajusta el orden del modelo y la generación del texto.")

    n = st.select_slider(
        "Orden del modelo (n-gramas)",
        options=[1, 2, 3, 4, 5, 6, 7, 8, 9],
        value=4
    )

    st.markdown("---")

    with st.expander("📁 Ver archivos del corpus"):
        for archivo in archivos_originales:
            st.write(f"• {archivo}")

# ========================= BLOQUE INFO =========================
st.markdown("""
<div class="info-card">
    <b>Backoff hasta 9-gramas:</b> si eliges un modelo alto, por ejemplo 9-gramas,
    y ese contexto exacto no existe en el corpus, el sistema baja automáticamente
    a 8, luego a 7, luego a 6, y así sucesivamente hasta encontrar una continuación posible.
    Eso hace que el modelo sea más flexible cuando el corpus no es tan grande.
</div>
""", unsafe_allow_html=True)

# ========================= MODELOS =========================
st.subheader("🧠 Construcción de modelos")

if "modelos_cargados" not in st.session_state:
    st.session_state["modelos_cargados"] = None

if st.session_state["modelos_cargados"] is None:
    if st.button("🚀 Construir / cargar modelos del 1 al 9"):
        with st.spinner("Construyendo y cargando modelos..."):
            st.session_state["modelos_cargados"] = cargar_o_construir_modelos(tokens, 9, mas_comun)
        st.success("✅ Modelos listos")
        st.rerun()
else:
    st.success("✅ Los modelos ya están cargados en esta sesión")

modelos = st.session_state["modelos_cargados"]

# ========================= GENERACIÓN =========================
if modelos is not None:
    st.subheader("✍️ Generación de texto")

    col1, col2 = st.columns([2, 1])

    with col1:
        seed_text = st.text_area(
            "Texto inicial o semilla",
            value="",
            placeholder="Escribe aquí una frase del guion o cualquier semilla y la generación comenzará automáticamente...",
            height=120,
            key="seed_text_input"
        )

    with col2:
        num_palabras = st.number_input(
            "Número de palabras a generar",
            min_value=1,
            max_value=500,
            value=30,
            step=1,
            key="num_palabras_input"
        )

    st.caption("La generación se ejecuta automáticamente cuando escribes una semilla.")

    col_a, col_b = st.columns([1, 5])

    with col_a:
        if st.button("Limpiar"):
            st.session_state["seed_text_input"] = ""
            st.rerun()

    if seed_text.strip():
        with st.spinner("Generando texto..."):
            palabras = seed_text.lower().split()
            usos_backoff = {i: 0 for i in range(0, 10)}

            for _ in range(num_palabras):
                siguiente, nivel_usado = obtener_siguiente_palabra_con_backoff(
                    palabras=palabras,
                    modelos=modelos,
                    n_objetivo=n,
                    mas_comun=mas_comun,
                    usos_backoff=usos_backoff
                )
                palabras.append(siguiente)

            texto_generado = " ".join(palabras)

        st.markdown("### 📝 Texto generado")
        st.markdown(f"""
        <div class="output-card">
            {texto_generado}
        </div>
        """, unsafe_allow_html=True)

        st.download_button(
            label="⬇️ Descargar texto generado",
            data=texto_generado,
            file_name=f"prediccion_backoff_{n}gram.txt",
            mime="text/plain"
        )

        st.markdown("### 📊 Uso del backoff")

        niveles = []
        frecuencias = []

        for nivel in range(n, 0, -1):
            if usos_backoff[nivel] > 0:
                niveles.append(f"{nivel}-grama")
                frecuencias.append(usos_backoff[nivel])

        if usos_backoff[0] > 0:
            niveles.append("palabra más común")
            frecuencias.append(usos_backoff[0])

        if frecuencias:
            chart_data = {
                "Nivel usado": niveles,
                "Veces": frecuencias
            }
            st.bar_chart(chart_data, x="Nivel usado", y="Veces")
        else:
            st.info("No hubo datos suficientes para mostrar el uso del backoff.")
    else:
        st.info("Escribe una semilla para que la generación comience automáticamente.")
else:
    st.warning("Primero construye o carga los modelos para poder generar texto.")

# ========================= FOOTER =========================
st.markdown("---")
st.caption("CineScript Predictor · n-gramas con backoff automático hasta 9 · corpus de guiones de películas")