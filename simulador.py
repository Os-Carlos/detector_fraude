import pickle
import pandas as pd
import csv
from datetime import datetime


# Cargar modelo y scaler
with open("models/modelo_fraude.pkl", "rb") as f:
    model, scaler, columnas = pickle.load(f)

log_file = "logs/log_transacciones.csv"

def procesar_transaccion(transaccion):
    df = pd.DataFrame([transaccion], columns=columnas)
    X_scaled = scaler.transform(df)
    prob = model.predict_proba(X_scaled)[0][1] * 100
    timestamp = datetime.now()

    if prob < 20:
        clasificacion = "Normal"
    elif prob < 50:
        clasificacion = "Sospechosa"
    elif prob < 80:
        clasificacion = "Potencial"
    else:
        clasificacion = "Fraude"

    # Guardar en log
    with open(log_file, "a", newline="") as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow([
                "fecha_hora","type","amount","oldbalanceOrg","newbalanceOrig",
                "oldbalanceDest","newbalanceDest","prediccion","probabilidad %"
            ])
        writer.writerow([
            timestamp, transaccion["type"], transaccion["amount"],
            transaccion["oldbalanceOrg"], transaccion["newbalanceOrig"],
            transaccion["oldbalanceDest"], transaccion["newbalanceDest"],
            clasificacion, round(prob, 2)
        ])

    transaccion.update({
        "clasificacion": clasificacion,
        "probabilidad %": round(prob, 2),
        "timestamp": timestamp})
    #print("post: ", transaccion)
    return transaccion

