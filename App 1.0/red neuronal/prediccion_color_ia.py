
import numpy as np
from sklearn.preprocessing import OneHotEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

# =========================
# FUNCIONES AUXILIARES
# =========================

def numero_a_color(numero):
    if numero == 0:
        return 'verde'
    elif numero in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]:
        return 'rojo'
    else:
        return 'negro'

def preparar_datos(historial, tamaño_ventana=5):
    X = []
    y = []
    for i in range(len(historial) - tamaño_ventana):
        entrada = historial[i:i + tamaño_ventana]
        siguiente_color = numero_a_color(historial[i + tamaño_ventana])
        X.append(entrada)
        y.append(siguiente_color)
    return np.array(X), np.array(y).reshape(-1, 1)

def predecir_color(modelo, ultima_secuencia, encoder):
    entrada = np.array(ultima_secuencia).reshape(1, -1)
    prediccion = modelo.predict(entrada, verbose=0)
    indice = np.argmax(prediccion)
    color_predicho = encoder.categories_[0][indice]
    return color_predicho

# =========================
# DATOS DE EJEMPLO
# =========================

# Simulación de historial
historial = [23, 5, 0, 17, 33, 8, 36, 0, 1, 12, 18, 22, 35, 3, 7, 19, 28, 9, 24, 11, 6, 32, 13, 0, 2, 21]

# =========================
# PREPARACIÓN DE DATOS
# =========================

X, y = preparar_datos(historial)
encoder = OneHotEncoder(sparse=False)
y_codificado = encoder.fit_transform(y)

# =========================
# MODELO
# =========================

modelo = Sequential([
    Dense(64, activation='relu', input_shape=(5,)),
    Dense(32, activation='relu'),
    Dense(3, activation='softmax')
])

modelo.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
modelo.fit(X, y_codificado, epochs=50, batch_size=8, verbose=1)

# =========================
# PREDICCIÓN
# =========================

ultimos = historial[-5:]
color = predecir_color(modelo, ultimos, encoder)
print("🤖 La IA predice que el siguiente color será:", color)
