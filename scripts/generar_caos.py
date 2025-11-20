import pandas as pd
import numpy as np
import random

# Escenario: Inmobiliaria (Datos heterogéneos)
cantidad = 50

data = {
    # Columna de ID con nombre raro
    'REF_Interna': [f'INM-{i:04d}' for i in range(cantidad)],
    
    # TRAMPA 1: Números gigantes (Dinero)
    'Presupuesto_Maximo': [random.randint(100000, 5000000) for _ in range(cantidad)],
    
    # TRAMPA 2: Números muy pequeños (Hijos/Mascotas)
    'Cant_Hijos': [random.randint(0, 5) for _ in range(cantidad)],
    
    # TRAMPA 3: Una columna binaria (0 o 1)
    'Tiene_Credito_Aprobado': [random.choice([0, 1]) for _ in range(cantidad)],
    
    # TRAMPA 4: Texto sucio con nulos
    'Interes_Zona': [random.choice(['Norte', 'Sur', 'Centro', None, 'Norte ']) for _ in range(cantidad)]
}

df = pd.DataFrame(data)

# Guardamos el archivo trampa
nombre_archivo = "datos_trampa.csv"
df.to_csv(nombre_archivo, index=False)

print(f"⚠️ ALERTA: Se ha creado '{nombre_archivo}'. ¡Prepárate para procesarlo!")