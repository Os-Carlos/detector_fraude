import streamlit as st
import pandas as pd
import time
import generador
import simulador
import plotly.express as px
import datetime

def mostrar_dashboard():
    log_file = "logs/log_transacciones.csv"
    hoy = datetime.date.today()

    alerta = st.empty()
    col_titulo, col_btn = st.columns([5, 1])
    with col_titulo:
        st.title("Monitor de Transacciones Financieras " + hoy.strftime("%d/%m/%Y"))
    with col_btn:
        auto_generacion = st.toggle("Generación automática")

    # dashboard diario--------------------------------------------------------------------------------------------------
    # filtrado por fecha actual
    df = pd.read_csv(log_file)
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
    mask = (df["fecha_hora"].dt.date == hoy)
    df = df[mask]
    df = df.sort_values(by="fecha_hora", ascending=False)

    # resumen
    fraudes = df[df["prediccion"] == "Fraude"]
    sospechosas = df[df["prediccion"] == "Sospechosa"]
    potenciales = df[df["prediccion"] == "Potencial"]
    col1, col2, col3, col4 = st.columns(4)
    m_total = col1.empty()
    m_fraudes = col2.empty()
    m_potenciales = col3.empty()
    m_sospechosas = col4.empty()
    m_total.metric("Transacciones Totales", len(df))
    m_fraudes.metric("Fraudes", len(fraudes))
    m_potenciales.metric("Potenciales", len(potenciales))
    m_sospechosas.metric("Sospechosas", len(sospechosas))

    # tablas fraudes - sospechosas/potenciales
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Fraudes")
        tabla_fraudes = st.empty()
        tabla_fraudes.dataframe(
            df[[  # columnas que se muestran
                "fecha_hora",
                "type",
                "probabilidad %",
                "amount",
                "oldbalanceOrg",
                "newbalanceOrig",
                "oldbalanceDest",
                "newbalanceDest"
            ]]
            [df["prediccion"] == "Fraude"],  # filtro
            hide_index=True,
            use_container_width=True,
            column_config={  # cambiar nombre/formato de columnas solo en la vista
                "fecha_hora": st.column_config.DatetimeColumn("Hora", format="HH:mm:ss"),
                "type": st.column_config.TextColumn("Tipo"),
                "amount": st.column_config.NumberColumn("Monto"),
                "probabilidad %": st.column_config.NumberColumn("Prob.%"),
                "oldbalanceOrg": st.column_config.NumberColumn("Emisor -A"),
                "newbalanceOrig": st.column_config.NumberColumn("Emisor -D"),
                "oldbalanceDest": st.column_config.NumberColumn("Receptor -A"),
                "newbalanceDest": st.column_config.NumberColumn("Receptor -D")
            }
        )
    with col2:
        st.subheader("Sospechosas - Potenciales")
        tabla_mixta = st.empty()
        tabla_mixta.dataframe(
            df[[  # columnas que se muestran
                "fecha_hora",
                "type",
                "prediccion",
                "probabilidad %",
                "amount",
                "oldbalanceOrg",
                "newbalanceOrig",
                "oldbalanceDest",
                "newbalanceDest"
            ]]
            [df["prediccion"].isin(["Sospechosa", "Potencial"])],
            hide_index=True,
            use_container_width=True,
            column_config={  # cambiar nombre/formato de columnas solo en la vista
                "fecha_hora": st.column_config.DatetimeColumn("Hora", format="HH:mm:ss"),
                "type": st.column_config.TextColumn("Tipo"),
                "prediccion": st.column_config.TextColumn("Clasificación"),
                "amount": st.column_config.NumberColumn("Monto"),
                "probabilidad %": st.column_config.NumberColumn("Prob.%"),
                "oldbalanceOrg": st.column_config.NumberColumn("Emisor -A"),
                "newbalanceOrig": st.column_config.NumberColumn("Emisor -D"),
                "oldbalanceDest": st.column_config.NumberColumn("Receptor -A"),
                "newbalanceDest": st.column_config.NumberColumn("Receptor -D")
            }
        )

    # graficas----------------------------------------------------------------------------------------------------------
    col1, col2 = st.columns(2)
    with col1:
        # pie
        st.subheader("Distribución de transacciones")
        conteo = df["prediccion"].value_counts().reset_index()
        conteo.columns = ["Categoria", "Cantidad"]
        fig = px.pie(
            conteo,
            names="Categoria",
            values="Cantidad",
            hole=0.3
        )
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        # histograma
        st.subheader("Transacciones por hora")
        df["hora"] = df["fecha_hora"].dt.hour
        conteo_horas = (
            df[df["prediccion"].isin(["Fraude", "Sospechosa", "Potencial"])]
            .groupby(["hora", "prediccion"])
            .size()
            .reset_index(name="conteo")
        )
        horas = pd.DataFrame({"hora": range(24)})
        conteo_completo = (
            horas.merge(conteo_horas, on="hora", how="left")
            .fillna({"conteo": 0})
        )
        fig = px.line(
            conteo_horas,
            x="hora",
            y="conteo",
            color="prediccion",
            markers=True
        )
        fig.update_layout(
            xaxis=dict(dtick=1, title="Hora (0–23)"),
            yaxis_title="Cantidad de transacciones",
            legend_title="Clasificación",
        )
        st.plotly_chart(fig, use_container_width=True)

    # simulacion -------------------------------------------------------------------------------------------------------
    while auto_generacion:
        tr = generador.generar_transaccion()
        tx = simulador.procesar_transaccion(tr)
        categoria = tx["clasificacion"]
        timestamp = tx["timestamp"]

        # Mostrar alerta si no es normal
        if categoria == "Fraude":
            alerta.error(f"Transacción {categoria} detectada en: {timestamp}")
        if categoria == "Potencial" or categoria == "Sospechosa":
            alerta.warning(f"Transacción {categoria} detectada en: {timestamp}")

        # Leer log actualizado
        df = pd.read_csv(log_file)
        df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
        mask = (df["fecha_hora"].dt.date == hoy)
        df = df[mask]
        df = df.sort_values(by="fecha_hora", ascending=False)

        fraudes = df[df["prediccion"] == "Fraude"]
        sospechosas = df[df["prediccion"] == "Sospechosa"]
        potenciales = df[df["prediccion"] == "Potencial"]
        m_total.metric("Transacciones Totales", len(df))
        m_fraudes.metric("Fraudes", len(fraudes))
        m_potenciales.metric("Potenciales", len(potenciales))
        m_sospechosas.metric("Sospechosas", len(sospechosas))

        # Actualizar tablas
        tabla_fraudes.dataframe(
            df[[  # columnas que se muestran
                "fecha_hora",
                "type",
                "probabilidad %",
                "amount",
                "oldbalanceOrg",
                "newbalanceOrig",
                "oldbalanceDest",
                "newbalanceDest"
            ]]
            [df["prediccion"] == "Fraude"],  # filtro
            hide_index=True,
            use_container_width=True,
            column_config={  # cambiar nombre/formato de columnas solo en la vista
                "fecha_hora": st.column_config.DatetimeColumn("Hora", format="HH:mm:ss"),
                "type": st.column_config.TextColumn("Tipo"),
                "amount": st.column_config.NumberColumn("Monto"),
                "probabilidad %": st.column_config.NumberColumn("Prob.%"),
                "oldbalanceOrg": st.column_config.NumberColumn("Emisor -A"),
                "newbalanceOrig": st.column_config.NumberColumn("Emisor -D"),
                "oldbalanceDest": st.column_config.NumberColumn("Receptor -A"),
                "newbalanceDest": st.column_config.NumberColumn("Receptor -D")
            }
        )
        tabla_mixta.dataframe(
            df[[  # columnas que se muestran
                "fecha_hora",
                "type",
                "prediccion",
                "probabilidad %",
                "amount",
                "oldbalanceOrg",
                "newbalanceOrig",
                "oldbalanceDest",
                "newbalanceDest"
            ]]
            [df["prediccion"].isin(["Sospechosa", "Potencial"])],
            hide_index=True,
            use_container_width=True,
            column_config={  # cambiar nombre/formato de columnas solo en la vista
                "fecha_hora": st.column_config.DatetimeColumn("Hora", format="HH:mm:ss"),
                "type": st.column_config.TextColumn("Tipo"),
                "prediccion": st.column_config.TextColumn("Clasificación"),
                "amount": st.column_config.NumberColumn("Monto"),
                "probabilidad %": st.column_config.NumberColumn("Prob.%"),
                "oldbalanceOrg": st.column_config.NumberColumn("Emisor -A"),
                "newbalanceOrig": st.column_config.NumberColumn("Emisor -D"),
                "oldbalanceDest": st.column_config.NumberColumn("Receptor -A"),
                "newbalanceDest": st.column_config.NumberColumn("Receptor -D")
            }
        )

        time.sleep(0.1)