import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(
    page_title="Energía Eléctrica Global — Dashboard EDA",
    page_icon="⚡",
    layout="wide",
)

RENOVABLES = ["Solar", "Wind", "Hydro", "Geothermal", "Biomass", "Wave and Tidal"]


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Carga y prepara el dataset Global Power Plant Database."""
    df = pd.read_csv("global_power_plant_database.csv", low_memory=False)
    df["es_renovable"] = np.where(
        df["primary_fuel"].isin(RENOVABLES), "Renovable", "No renovable"
    )
    return df


df = cargar_datos()

# ==============================================================================
# ENCABEZADO PRINCIPAL
# ==============================================================================
st.title("⚡ Panorama Global de Plantas de Energía Eléctrica")
st.markdown(
    "Dashboard interactivo basado en el Análisis Exploratorio de Datos (EDA) de la base "
    "**Global Power Plant Database (WRI)** con cerca de **35.000 centrales eléctricas** en 167 países."
)
st.divider()

# ==============================================================================
# SIDEBAR — FILTROS INTERACTIVOS
# ==============================================================================
with st.sidebar:
    st.header("🎛️ Filtros de exploración")

    tipo_energia = st.selectbox(
        "Grupo de energía:",
        options=["Todas", "Renovable", "No renovable"],
        index=0,
    )

    if tipo_energia == "Todas":
        combustibles_disponibles = sorted(df["primary_fuel"].dropna().unique())
    else:
        combustibles_disponibles = sorted(
            df.loc[df["es_renovable"] == tipo_energia, "primary_fuel"].dropna().unique()
        )

    combustibles_sel = st.multiselect(
        "Tipo de fuente / combustible:",
        options=combustibles_disponibles,
        default=combustibles_disponibles,
    )

    paises_top = df["country_long"].value_counts().index.tolist()
    paises_sel = st.multiselect(
        "Países (vacío = todos):",
        options=sorted(paises_top),
        default=[],
    )

    cap_min = float(df["capacity_mw"].min())
    cap_max = float(df["capacity_mw"].max())
    rango_cap = st.slider(
        "Capacidad instalada (MW):",
        min_value=cap_min,
        max_value=cap_max,
        value=(cap_min, cap_max),
        step=50.0,
    )

    st.caption("Los filtros actualizan las métricas, la tabla y los gráficos de exploración.")

# Aplicar filtros
mask = df["capacity_mw"].between(rango_cap[0], rango_cap[1])
if tipo_energia != "Todas":
    mask &= df["es_renovable"] == tipo_energia
if combustibles_sel:
    mask &= df["primary_fuel"].isin(combustibles_sel)
else:
    mask &= False
if paises_sel:
    mask &= df["country_long"].isin(paises_sel)

df_filtrado = df[mask].copy()

# ==============================================================================
# SECCIÓN 1 — EXPLORACIÓN DE DATOS Y MÉTRICAS CLAVE
# ==============================================================================
st.header("1. Exploración de datos")

col1, col2, col3, col4 = st.columns(4)
n_registros = len(df_filtrado)
media_cap = df_filtrado["capacity_mw"].mean() if n_registros > 0 else 0.0
std_cap = df_filtrado["capacity_mw"].std() if n_registros > 1 else 0.0
total_gw = df_filtrado["capacity_mw"].sum() / 1000.0 if n_registros > 0 else 0.0

col1.metric("Cantidad de plantas", f"{n_registros:,}")
col2.metric("Capacidad promedio (MW)", f"{media_cap:,.2f}")
col3.metric("Desviación estándar (MW)", f"{std_cap:,.2f}")
col4.metric("Capacidad acumulada (GW)", f"{total_gw:,.1f}")

if df_filtrado.empty:
    st.warning("No hay plantas que coincidan con los filtros seleccionados. Ajusta los filtros en la barra lateral.")
    st.stop()

cols_mostrar = [
    "name",
    "country_long",
    "primary_fuel",
    "es_renovable",
    "capacity_mw",
    "commissioning_year",
    "generation_gwh_2019",
]
st.dataframe(
    df_filtrado[cols_mostrar].sort_values("capacity_mw", ascending=False),
    use_container_width=True,
    height=300,
)

# ==============================================================================
# SECCIÓN 2 — VISUALIZACIONES (ACTUALIZABLES CON FILTROS)
# ==============================================================================
st.header("2. Visualizaciones del sistema eléctrico")

g_col1, g_col2 = st.columns(2)

with g_col1:
    st.subheader("Plantas por tipo de fuente (Top 10)")
    top_fuels = df_filtrado["primary_fuel"].value_counts().head(10)
    fig1, ax1 = plt.subplots(figsize=(7, 4.5))
    bars = ax1.bar(top_fuels.index, top_fuels.values, color="#2b6cb0", edgecolor="white")
    ax1.set_title("Número de plantas según fuente principal", fontweight="bold")
    ax1.set_xlabel("Fuente de energía")
    ax1.set_ylabel("Número de plantas")
    plt.setp(ax1.get_xticklabels(), rotation=35, ha="right")
    for bar, val in zip(bars, top_fuels.values):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val:,}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

with g_col2:
    st.subheader("Distribución de capacidad por fuente")
    top8 = df_filtrado["primary_fuel"].value_counts().head(8).index
    df_box = df_filtrado[df_filtrado["primary_fuel"].isin(top8)]
    fig2, ax2 = plt.subplots(figsize=(7, 4.5))
    sns.boxplot(
        data=df_box,
        x="primary_fuel",
        y="capacity_mw",
        hue="primary_fuel",
        palette="Set2",
        order=top8,
        legend=False,
        ax=ax2,
    )
    ax2.set_yscale("log")
    ax2.set_title("Capacidad instalada por fuente (escala logarítmica)", fontweight="bold")
    ax2.set_xlabel("Fuente de energía")
    ax2.set_ylabel("Capacidad (MW)")
    plt.setp(ax2.get_xticklabels(), rotation=35, ha="right")
    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

g_col3, g_col4 = st.columns(2)

with g_col3:
    st.subheader("Evolución anual de nuevas plantas (desde 1950)")
    df_yr = df_filtrado.dropna(subset=["commissioning_year"]).copy()
    df_yr = df_yr[df_yr["commissioning_year"].between(1950, 2020)]
    if not df_yr.empty:
        df_yr["commissioning_year"] = df_yr["commissioning_year"].astype(int)
        tend = df_yr.groupby(["commissioning_year", "es_renovable"]).size().unstack(fill_value=0)
        fig3, ax3 = plt.subplots(figsize=(7, 4.5))
        if "Renovable" in tend.columns:
            ax3.plot(tend.index, tend["Renovable"], color="#2ecc71", linewidth=2, label="Renovable")
        if "No renovable" in tend.columns:
            ax3.plot(tend.index, tend["No renovable"], color="#e74c3c", linewidth=2, label="No renovable")
        ax3.set_title("Plantas puestas en operación por año", fontweight="bold")
        ax3.set_xlabel("Año")
        ax3.set_ylabel("Plantas nuevas")
        ax3.legend()
        ax3.grid(axis="y", alpha=0.3)
        fig3.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)
    else:
        st.info("No hay registros con año de apertura disponible para los filtros actuales.")

with g_col4:
    st.subheader("Capacidad total en los 5 países principales")
    top5_paises = df_filtrado["country_long"].value_counts().head(5).index
    df_top5 = df_filtrado[df_filtrado["country_long"].isin(top5_paises)]
    df_top5_grp = df_top5.groupby(["country_long", "es_renovable"])["capacity_mw"].sum().reset_index()
    fig4, ax4 = plt.subplots(figsize=(7, 4.5))
    sns.barplot(
        data=df_top5_grp,
        x="country_long",
        y="capacity_mw",
        hue="es_renovable",
        palette={"Renovable": "#2ecc71", "No renovable": "#e74c3c"},
        ax=ax4,
    )
    ax4.set_title("Capacidad total instalada por país y tipo", fontweight="bold")
    ax4.set_xlabel("País")
    ax4.set_ylabel("Capacidad total (MW)")
    plt.setp(ax4.get_xticklabels(), rotation=20, ha="right")
    ax4.legend(title="Tipo")
    fig4.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

# ==============================================================================
# SECCIÓN 3 — VALIDACIÓN ESTADÍSTICA
# ==============================================================================
st.header("3. Validación estadística (Comparación entre grupos)")

g_ren_global = df[df["es_renovable"] == "Renovable"]["capacity_mw"].dropna()
g_no_global = df[df["es_renovable"] == "No renovable"]["capacity_mw"].dropna()
t_stat, p_val = stats.ttest_ind(g_ren_global, g_no_global, equal_var=False)

v_col1, v_col2, v_col3 = st.columns(3)
v_col1.metric("Promedio plantas renovables", f"{g_ren_global.mean():,.2f} MW")
v_col2.metric("Promedio plantas no renovables", f"{g_no_global.mean():,.2f} MW")
v_col3.metric("Resultado de la prueba (p-value)", "< 0.0001" if p_val < 0.0001 else f"{p_val:.4f}")

st.success(
    f"**Interpretación en lenguaje claro:** Al comparar todas las plantas del mundo, "
    f"la diferencia de tamaño entre las centrales renovables (promedio de {g_ren_global.mean():.1f} MW) "
    f"y las no renovables (promedio de {g_no_global.mean():.1f} MW) **no se debe al azar**. "
    f"Las centrales tradicionales de carbón, gas o energía nuclear suelen construirse mucho más grandes "
    f"para abastecer redes completas, mientras que las plantas solares y eólicas suelen ser proyectos "
    f"más pequeños y distribuidos en el territorio."
)

if (
    "Renovable" in df_filtrado["es_renovable"].values
    and "No renovable" in df_filtrado["es_renovable"].values
):
    sub_ren = df_filtrado[df_filtrado["es_renovable"] == "Renovable"]["capacity_mw"]
    sub_no = df_filtrado[df_filtrado["es_renovable"] == "No renovable"]["capacity_mw"]
    if len(sub_ren) > 1 and len(sub_no) > 1:
        _, p_sub = stats.ttest_ind(sub_ren, sub_no, equal_var=False)
        st.caption(
            f"Con los filtros actuales: promedio renovable = {sub_ren.mean():,.1f} MW vs. "
            f"no renovable = {sub_no.mean():,.1f} MW (diferencia significativa: {'Sí' if p_sub < 0.05 else 'No'})."
        )

# ==============================================================================
# SECCIÓN 4 — HALLAZGOS Y NARRATIVA PARA AUDIENCIA NO TÉCNICA (COMPONENTE 2)
# ==============================================================================
st.divider()
st.header("4. Hallazgos clave — Resumen ejecutivo")

st.markdown(
    """
### ¿Qué analicé?
Revisamos un inventario mundial público con información de casi **35.000 plantas de generación eléctrica** en 167 países. El análisis buscó entender cómo se genera la electricidad en el planeta, qué tan grandes son las centrales según el tipo de energía que utilizan y cómo ha cambiado la construcción de nuevas plantas a lo largo de las últimas décadas.

### ¿Qué encontré?
1. **Hay muchas más plantas limpias que tradicionales:** Alrededor de 7 de cada 10 instalaciones registradas funcionan con fuentes renovables (principalmente energía solar, hidroeléctrica y viento). Desde el año 2010, el mundo construye cada año más proyectos renovables que de combustibles fósiles.
2. **Las plantas tradicionales siguen siendo mucho más grandes:** Aunque hay menos centrales de carbón, gas o nucleares, cada una tiene en promedio más de seis veces la potencia de una planta renovable típica.
3. **El tamaño instalado va de la mano con la energía producida:** Las plantas con mayor capacidad instalada tienden a entregar mucha más electricidad al año. Sin embargo, tener mayor capacidad no garantiza por sí solo que la planta produzca todo el tiempo: también influye qué tanto se mantiene operando durante el año y la disponibilidad del recurso (como agua, sol o combustible).

### ¿Qué significa?
La transición hacia energías limpias está avanzando rápido en cantidad de proyectos, porque hoy es más barato y rápido instalar parques solares o eólicos medianos que construir grandes centrales térmicas. Sin embargo, para reemplazar por completo la potencia que hoy entregan las plantas tradicionales, no basta con contar el número de proyectos: se necesita sumar mucha capacidad instalada y contar con respaldo energético.

### ¿Qué se recomendaría?
- **Planificar por potencia real y no solo por cantidad de obras:** Los equipos directivos y de planeación energética deben medir las metas en megavatios disponibles y energía entregada, no solo en número de parques inaugurados.
- **Priorizar redes distribuidas y almacenamiento:** Como las plantas renovables son más pequeñas y dependen del clima, conviene acompañar su crecimiento con baterías y redes de transmisión flexibles para mantener estable el suministro eléctrico.
"""
)

# Dos visualizaciones en lenguaje no técnico para ilustrar los hallazgos (Componente 2)
n_col1, n_col2 = st.columns(2)

with n_col1:
    conteo_global = df["es_renovable"].value_counts()
    fig_n1, ax_n1 = plt.subplots(figsize=(6.5, 4.5))
    ax_n1.pie(
        conteo_global.values,
        labels=["Energías limpias\n(Solar, Viento, Agua)", "Fuentes tradicionales\n(Carbón, Gas, Nuclear, Petróleo)"],
        autopct="%1.0f%%",
        colors=["#27ae60", "#c0392b"],
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    ax_n1.set_title("Proporción de plantas en el mundo según su origen", fontweight="bold")
    fig_n1.tight_layout()
    st.pyplot(fig_n1)
    plt.close(fig_n1)

with n_col2:
    prom_global = (
        df.groupby("es_renovable")["capacity_mw"]
        .mean()
        .reindex(["Renovable", "No renovable"])
    )
    fig_n2, ax_n2 = plt.subplots(figsize=(6.5, 4.5))
    etiquetas = ["Energías limpias\n(Renovables)", "Fuentes tradicionales\n(No renovables)"]
    colores = ["#27ae60", "#c0392b"]
    barras = ax_n2.bar(etiquetas, prom_global.values, color=colores, width=0.5)
    ax_n2.set_title("Tamaño promedio de una planta eléctrica", fontweight="bold")
    ax_n2.set_ylabel("Potencia promedio (MW)")
    for b, v in zip(barras, prom_global.values):
        ax_n2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 8,
            f"{v:,.0f} MW",
            ha="center",
            va="bottom",
            fontweight="bold",
        )
    ax_n2.set_ylim(0, prom_global.max() * 1.18)
    fig_n2.tight_layout()
    st.pyplot(fig_n2)
    plt.close(fig_n2)
