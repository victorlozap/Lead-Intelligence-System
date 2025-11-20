import streamlit as st
import plotly.express as px
import pandas as pd
# Importamos todas las funciones necesarias de logic.py
from logic import load_and_clean_data, calculate_lead_score, segment_leads, generate_ai_sales_email

# --- 1. CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Lead Scoring AI",
    page_icon="🚀",
    layout="wide"
)

# Título Principal
st.title("🚀 Lead Scoring Intelligence System")
st.markdown("**Sistema Inteligente de Clasificación y Persuasión de Clientes**")
st.markdown("---")

# --- 2. ESTADO DE LA SESIÓN (MEMORIA) ---
# Esto evita que la app se reinicie cuando escribes la API Key
if 'datos_procesados' not in st.session_state:
    st.session_state.datos_procesados = None
if 'ejecuto_analisis' not in st.session_state:
    st.session_state.ejecuto_analisis = False
if 'selected_features_mem' not in st.session_state:
    st.session_state.selected_features_mem = []

# --- 3. SIDEBAR (ENTRADAS) ---
st.sidebar.header("1. Carga de Datos")
uploaded_file = st.sidebar.file_uploader("Sube el dataset (CSV/Excel)", type=['csv', 'xlsx'])

st.sidebar.header("2. Configuración")

# --- LÓGICA PRINCIPAL ---
if uploaded_file is not None:
    # Cargar datos (usamos caché definido en logic.py)
    df_raw = load_and_clean_data(uploaded_file)
    
    if df_raw is not None:
        numeric_columns = df_raw.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_columns:
            # Selectores de variables
            selected_features = st.sidebar.multiselect(
                "Variables Clave", 
                numeric_columns, 
                default=numeric_columns[:2] if len(numeric_columns) >= 2 else numeric_columns
            )
            
            # Sliders dinámicos para los pesos
            weights = {}
            for feature in selected_features:
                weights[feature] = st.sidebar.slider(f"Peso: {feature}", 1, 10, 5)
            
            # --- BOTÓN DE EJECUCIÓN ---
            if st.sidebar.button("EJECUTAR ANÁLISIS ⚡", type="primary"):
                # 1. Calcular Scores
                df_scored = calculate_lead_score(df_raw.copy(), weights)
                df_final = segment_leads(df_scored)
                
                # 2. Guardar en Memoria (Session State)
                st.session_state.datos_procesados = df_final
                st.session_state.ejecuto_analisis = True
                st.session_state.selected_features_mem = selected_features

        # --- 4. MOSTRAR RESULTADOS (Solo si ya se calculó) ---
        if st.session_state.ejecuto_analisis:
            df_final = st.session_state.datos_procesados
            features_to_show = st.session_state.selected_features_mem
            
            # MÉTRICAS KPI
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Leads", len(df_final))
            col2.metric("Calientes 🔥", len(df_final[df_final['Estado'] == '🔥 Caliente']))
            col3.metric("Tibios ⛅", len(df_final[df_final['Estado'] == '⛅ Tibio']))
            
            st.divider()
            
            # PESTAÑAS
            tab1, tab2 = st.tabs(["📊 Dashboard Estratégico", "🤖 Generador de Ventas IA"])
            
            # --- TAB 1: DASHBOARD VISUAL ---
            with tab1:
                c1, c2 = st.columns(2)
                
                with c1:
                    st.subheader("Embudo de Conversión")
                    funnel_data = df_final['Estado'].value_counts().reset_index()
                    funnel_data.columns = ['Estado', 'Cantidad']
                    # Colores fijos para consistencia
                    fig_funnel = px.funnel(funnel_data, x='Cantidad', y='Estado', color='Estado',
                                         color_discrete_map={
                                             '🔥 Caliente': '#FF4B4B', 
                                             '⛅ Tibio': '#FFA500', 
                                             '❄️ Frío': '#1E88E5'
                                         })
                    st.plotly_chart(fig_funnel, use_container_width=True)
                
                with c2:
                    st.subheader("Top Clientes (Ordenados)")
                    # CORRECCIÓN: Ordenar la tabla visualmente por Score
                    df_dashboard_sorted = df_final.sort_values(by="Score_Final", ascending=False)
                    
                    # Seleccionar columnas para mostrar limpio
                    cols_visuales = ['Estado', 'Score_Final'] + features_to_show
                    
                    st.dataframe(
                        df_dashboard_sorted[cols_visuales], 
                        use_container_width=True,
                        hide_index=False # Muestra el ID original
                    )

            # --- TAB 2: GENERADOR IA ---
            with tab2:
                st.header("🤖 Neuro-Marketing AI Generator")
                
                col_ia_1, col_ia_2 = st.columns([1, 2])
                
                with col_ia_1:
                    st.info("Motor: OpenAI GPT-3.5 Turbo")
                    st.markdown("Genera correos hiper-personalizados basados en psicología de ventas.")
                    # Input de API Key
                    api_key_input = st.text_input("Tu API Key de OpenAI", type="password", placeholder="sk-...")
                
                with col_ia_2:
                    # 1. Ordenar datos para el selector (Mejores arriba)
                    df_sorted_ia = df_final.sort_values(by="Score_Final", ascending=False)
                    
                    # 2. Crear texto del menú con formato seguro
                    # Formato: "🔥 Caliente (99.0) --ID--> 25"
                    opciones_visuales = df_sorted_ia.apply(
                        lambda x: f"{x['Estado']} (Score: {x['Score_Final']}) --ID--> {x.name}", 
                        axis=1
                    )
                    
                    # 3. Selector (Top 100)
                    seleccion_texto = st.selectbox("🎯 Selecciona Cliente Objetivo (Top 100):", opciones_visuales.head(100))
                    
                    # 4. Botón de Generación
                    if st.button("✨ Redactar Correo Persuasivo"):
                        if not api_key_input:
                            st.error("⚠️ Falta la API Key.")
                        else:
                            try:
                                # Recuperar ID usando el separador mágico
                                id_real = int(seleccion_texto.split(" --ID--> ")[1])
                                
                                # Buscar datos
                                datos_cliente = df_final.loc[id_real]
                                
                                with st.spinner("🧠 La IA está escribiendo la estrategia..."):
                                    resultado = generate_ai_sales_email(datos_cliente, api_key_input)
                                
                                st.success(f"¡Estrategia lista para Cliente {id_real}!")
                                st.text_area("📧 Copiar y Pegar:", value=resultado, height=300)
                                
                            except Exception as e:
                                st.error(f"Ocurrió un error: {e}. Intenta recargar (F5).")
                                
    else:
        st.error("Hubo un error leyendo el archivo.")
else:
    st.info("👈 Sube tu archivo para comenzar.")