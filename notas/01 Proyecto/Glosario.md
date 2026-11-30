# Glosario

Primero una frase para cualquier persona y luego el detalle técnico. Volver a [[00 Inicio]].

- **Recall (sensibilidad) de roya:** de cada 100 hojas con roya, cuántas detecta el sistema. VP / (VP + FN).
- **Precisión de roya:** de cada 100 alertas, cuántas son roya de verdad. VP / (VP + FP).
- **AUC:** qué tan bien ordena el modelo las hojas de más a menos riesgo, sin importar el umbral. Es el área bajo la curva ROC.
- **Umbral por costo:** el punto de corte de la alerta que minimiza 5·FN + FP en validación ([[Registro de decisiones#D08]]).
- **Grupo (planta ∪ duplicados):** el conjunto de fotos que nunca se separa entre entrenamiento, validación y prueba ([[Registro de decisiones#D05]]).
- **Fuga de datos (*leakage*):** cuando el modelo «ve» durante el entrenamiento información que no tendría en la vida real, lo que infla las métricas.
- **d (tamaño del efecto):** cuántas desviaciones estándar separan dos grupos; 0,2, 0,5 y 0,8 son efectos pequeño, mediano y grande ([[@cohen1988statistical]]).
- **Bootstrap por grupos:** repetir el cálculo muchas veces remuestreando plantas completas para estimar la incertidumbre.
- **Logit y `BCEWithLogitsLoss`:** la red entrega un puntaje sin acotar; la sigmoide lo convierte en probabilidad dentro de la pérdida, que es más estable numéricamente.
- **Parada temprana:** detener el entrenamiento cuando la pérdida de validación deja de mejorar y restaurar el mejor estado.
- **Aprendizaje por transferencia:** reutilizar una red entrenada con millones de fotos (ImageNet) y adaptarla a las hojas. Puede hacerse por **extracción de rasgos** (red congelada, solo se entrena la cabeza nueva) o por **ajuste fino** (se reentrenan también las últimas capas) ([[@he2016deep]], [[@tan2019efficientnet]]).
- **Grad-CAM:** un mapa de calor que muestra qué zona de la foto usó la red para decidir ([[@selvaraju2017gradcam]]).
- **LSTM y GRU:** redes recurrentes con compuertas que deciden qué recordar del pasado ([[@hochreiter1997long]], [[@cho2014learning]]).
- **Desvanecimiento del gradiente:** en una RNN simple, la señal de aprendizaje se encoge al retroceder muchos pasos, y la red «olvida» lo lejano.
- **Embedding:** el vector de números con el que una rama resume lo que vio, para pasárselo a la fusión.
- **Fusión tardía:** concatenar los embeddings de imagen y de clima y decidir con una cabeza densa ([[@baltrusaitis2019multimodal]]).
- **Ablación:** comparar solo imagen, solo clima y fusión para medir cuánto aporta cada fuente.
- **ARIMA:** un modelo estadístico clásico que pronostica una serie con sus propios valores pasados y errores, con relaciones lineales ([[@box2016time]]).
- **Persistencia:** la predicción más simple posible, «mañana igual que hoy»; cualquier modelo útil debe superarla.
- **RMSE, MAE y MAPE:** cuánto se equivoca el pronóstico en promedio; el RMSE castiga más los errores grandes, el MAE los pesa igual y el MAPE los expresa en porcentaje.
- **Macro F1:** el promedio del F1 de cada clase, sin dar más peso a la clase con más fotos.
- **One-hot:** codificar una categoría (por ejemplo, el día de toma) como un vector con un 1 en su posición y 0 en las demás.
