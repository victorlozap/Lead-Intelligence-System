import pandas as pd
import numpy as np
import random

# Configuración: Crearemos 100 clientes falsos
cantidad = 100

data = {
    'ID_Cliente': [f'C-{i:03d}' for i in range(cantidad)],
    # Variables Numéricas (Las que usaremos para los sliders)
    'Visitas_Web': [random.randint(0, 30) for _ in range(cantidad)],
    'Emails_Abiertos': [random.randint(0, 10) for _ in range(cantidad)],
    'Tiempo_en_Sitio_Min': [random.randint(1, 60) for _ in range(cantidad)],
    'Clicks_en_Ads': [random.randint(0, 5) for _ in range(cantidad)],
    # Variable de Texto (Para probar que la limpieza funciona)
    'Ciudad': [random.choice(['Bogotá', 'Medellín', 'Cali', 'Pereira', None]) for _ in range(cantidad)]
}

df = pd.DataFrame(data)

# Guardamos el archivo en la misma carpeta
nombre_archivo = "datos_practica.csv"
df.to_csv(nombre_archivo, index=False)

print(f"✅ ¡ÉXITO! Se ha creado el archivo '{nombre_archivo}' con {cantidad} clientes falsos.")