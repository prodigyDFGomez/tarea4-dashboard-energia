# ⚡ Dashboard Interactivo — Panorama Global de Plantas de Energía Eléctrica

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://TU_APP_AQUI.streamlit.app)

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo construido en **Python + Streamlit** a partir del Análisis Exploratorio de Datos (EDA) desarrollado sobre la **Global Power Plant Database (v1.3.0)** del World Resources Institute (WRI). La base reúne cerca de **35.000 plantas de generación eléctrica** en 167 países, con información sobre ubicación geográfica, tipo de combustible primario, capacidad instalada (MW), año de puesta en operación y generación histórica anual.

El objetivo de la aplicación es comunicar los hallazgos del análisis técnico de la Tarea 3 en un formato visual, interactivo y comprensible para audiencias no técnicas (directivos, tomadores de decisiones o profesionales de otras áreas), permitiendo filtrar dinámicamente por grupo energético, tipo de fuente, país y rango de capacidad instalada.

---

## Dashboard publicado

🔗 **Link directo a la aplicación en Streamlit Community Cloud:**  
`https://TU_APP_AQUI.streamlit.app` *(Reemplaza este enlace con la URL pública generada al hacer deploy en share.streamlit.io)*

### Captura de pantalla del dashboard

![Captura del dashboard](captura_dashboard.png)

*(Guarda una captura de pantalla del dashboard abierto en tu navegador con el nombre `captura_dashboard.png` en esta misma carpeta para que se vea aquí en GitHub).*

---

## Hallazgos principales del EDA

1. **Predominio en cantidad de plantas limpias:** Cerca del **71%** de las centrales registradas funcionan con fuentes renovables (principalmente solar, hidroeléctrica y eólica), y desde 2010 se construyen más plantas renovables al año que tradicionales.
2. **Mayor tamaño en centrales convencionales:** Aunque son menos en número (~29%), las plantas de fuentes tradicionales (carbón, gas, nuclear) tienen una potencia promedio de **409,7 MW**, frente a **62,6 MW** en las plantas renovables (diferencia estadísticamente significativa).
3. **Relación entre capacidad y generación:** Las centrales con mayor capacidad instalada tienden a entregar mucha más energía anual, aunque su producción efectiva también depende de su factor de uso y disponibilidad del recurso.
4. **Valores extremos justificados:** Los valores más altos de capacidad corresponden a grandes centrales hidroeléctricas (como Three Gorges e Itaipú), no a errores en los datos.

---

## Instalación y ejecución local

Para ejecutar este proyecto en tu computador local, sigue estos pasos:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
   cd TU_REPOSITORIO
   ```

2. **Crear un entorno virtual (opcional, recomendado):**
   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux/Mac:
   source venv/bin/activate
   ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación Streamlit:**
   ```bash
   streamlit run app.py
   ```

5. Abrir el navegador en `http://localhost:8501`.

---

## Autor

- **Estudiante:** Daniel Felipe Gómez Ferreira  
- **Curso:** Programación para el Análisis de Datos (Código 203008069) — Grupo 3  
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD) — ECBTI  
- **Fecha:** Diciembre 2026
