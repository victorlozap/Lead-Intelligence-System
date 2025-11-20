import openai
import os
import pandas as pd
import numpy as np

def load_and_clean_data(uploaded_file):
    """Carga datos y estandariza limpieza básica"""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        # Limpieza táctica para Hackathon: Eliminar duplicados y rellenar nulos
        df = df.drop_duplicates()
        
        # Relleno inteligente de nulos
        numeric_cols = df.select_dtypes(include=['number']).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        
        text_cols = df.select_dtypes(include=['object']).columns
        df[text_cols] = df[text_cols].fillna("Desconocido")
        
        return df
    except Exception as e:
        return None

def calculate_lead_score(df, rules):
    """Calcula el puntaje basado en pesos dinámicos"""
    df['Score_Final'] = 0
    
    for col, weight in rules.items():
        if col in df.columns:
            # Normalización Min-Max para que una variable grande no rompa el modelo
            max_val = df[col].max()
            if max_val > 0:
                df['Score_Final'] += (df[col] / max_val) * weight
            else:
                df['Score_Final'] += 0
                
    # Escalar a 0-100
    max_score = df['Score_Final'].max()
    if max_score > 0:
        df['Score_Final'] = (df['Score_Final'] / max_score) * 100
    
    return df.round(2)

def segment_leads(df):
    """Clasifica y asigna estrategia de Marketing"""
    conditions = [
        (df['Score_Final'] >= 80),
        (df['Score_Final'] >= 40) & (df['Score_Final'] < 80),
        (df['Score_Final'] < 40)
    ]
    choices = ['🔥 Caliente', '⛅ Tibio', '❄️ Frío']
    
    df['Estado'] = np.select(conditions, choices, default='❄️ Frío')
    
    # El "Valor Agregado": Estrategia prescriptiva
    strategies = {
        '🔥 Caliente': 'Llamada Prioritaria + Demo',
        '⛅ Tibio': 'Nurturing (Email Marketing)',
        '❄️ Frío': 'Remarketing General'
    }
    df['Accion_Sugerida'] = df['Estado'].map(strategies)
    return df

def generate_ai_sales_email(cliente_data, api_key):
    """
    Genera un correo de ventas ALTAMENTE PERSUASIVO y HUMANO usando GPT.
    """
    try:
        client = openai.OpenAI(api_key=api_key)
        
        # --- 1. PREPARACIÓN DE DATOS (Humanización) ---
        score = cliente_data.get('Score_Final', 0)
        estado = cliente_data.get('Estado', 'Frío')
        
        # Convertir segundos a minutos para que la IA tenga mejor contexto
        segundos = float(cliente_data.get('duration', cliente_data.get('Tiempo_Sitio_Seg', 0)))
        minutos = round(segundos / 60, 1)
        
        # Formatear dinero (si es un número)
        raw_balance = cliente_data.get('balance', cliente_data.get('Ingreso_Mensual', 0))
        try:
            balance = f"${float(raw_balance):,.0f}" # Formato $1,000,000
        except:
            balance = str(raw_balance)

        # --- 2. ESTRATEGIA PSICOLÓGICA (El "Cerebro" de Ventas) ---
        if estado == '🔥 Caliente':
            rol = "Asesor VIP Ejecutivo"
            tono = "Exclusivo, directo, de alto nivel (C-Level)."
            objetivo = "El cliente ya invirtió mucho tiempo. Hazle sentir que pertenece a un grupo selecto. Cierra la reunión YA."
            apertura = f"Vi que dedicaste {minutos} minutos a revisar nuestra propuesta financiera."
        elif estado == '⛅ Tibio':
            rol = "Consultor Empático"
            tono = "Cálido, servicial, generador de confianza."
            objetivo = "Tiene dudas. Usa el sesgo de 'Prueba Social' (menciona que otros como él han ganado dinero)."
            apertura = "Noté que has estado explorando opciones, pero quizás algo te detiene."
        else:
            rol = "Estratega de Reactivación"
            tono = "Intrigante, breve, cero presión."
            objetivo = "Despertar curiosidad. Ofrécele un 'Lead Magnet' (un reporte o dato clave) gratis."
            apertura = "Te escribo porque encontré un dato en tu sector que podría interesarte."

        # --- 3. EL PROMPT MAESTRO (Aquí ocurre la magia) ---
        prompt = f"""
        Actúa como un {rol} con 15 años de experiencia. Tu trabajo NO es vender, es ASESORAR.
        
        CONTEXTO DEL CLIENTE:
        - Perfil: {estado} (Score: {score}/100)
        - Capacidad Financiera: {balance}
        - Tiempo Invertido: {minutos} minutos (Esto demuestra su interés real).
        
        TU MISIÓN:
        Redacta un correo electrónico para este cliente siguiendo estas REGLAS ESTRICTAS:
        1. APERTURA: Usa esta idea: "{apertura}" (Pero redáctala natural).
        2. TONO: {tono}
        3. PERSONALIZACIÓN: Menciona sutilmente que, con su capacidad de {balance}, puede acceder a mejores oportunidades.
        4. CIERRE: Usa una pregunta de "Opción Doble" (ej: ¿Martes o Jueves?).
        5. PROHIBIDO: No uses frases cliché como "Espero que estés bien" o "Estimado cliente". Sé humano.
        6. LONGITUD: Máximo 70 palabras. La gente ocupada no lee correos largos.
        
        FORMATO DE SALIDA:
        Asunto: [Un asunto corto y magnético, max 5 palabras, que genere curiosidad]
        Cuerpo: [El mensaje]
        """

        # --- 4. LLAMADA A LA API ---
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", 
            messages=[
                {"role": "system", "content": "Eres el mejor copywriter de ventas del mundo. Escribes como hablas: natural y persuasivo."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8 # Subimos un poco la creatividad para que sea menos "frío"
        )
        
        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Error: {str(e)}"