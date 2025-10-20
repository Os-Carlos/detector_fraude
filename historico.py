import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
import altair as alt

def mostrar_historico():
    log_file = "logs/log_transacciones.csv"
    dfg = pd.read_csv(log_file)
    dfg["fecha_hora"] = pd.to_datetime(dfg["fecha_hora"])
    fecha_min = dfg["fecha_hora"].dt.date.min()
    hoy = datetime.date.today()

    alerta = st.empty()
    col_titulo, col_fecha, col_vacia = st.columns([3, 1, 1])
    with col_titulo:
        st.title("Historial de Transacciones Financieras ")
    with col_fecha:
        rango = st.date_input(
            "",
            value=(fecha_min, hoy),
            format="DD/MM/YYYY"
        )
    with col_vacia:
        st.empty()

    # filtro de fecha
    if len(rango) > 1:
        inicio, fin = rango
    else:
        inicio = rango[0]
        fin = inicio

    mask = (dfg["fecha_hora"].dt.date >= inicio) & (dfg["fecha_hora"].dt.date <= fin)
    dfg = dfg[mask]
    dfg = dfg.sort_values(by="fecha_hora", ascending=False)
    dfg_charts = dfg

    # resumen
    fraudes = dfg[dfg["prediccion"] == "Fraude"]
    sospechosas = dfg[dfg["prediccion"] == "Sospechosa"]
    potenciales = dfg[dfg["prediccion"] == "Potencial"]
    col1, col2, col3, col4 = st.columns(4)
    m_total = col1.empty()
    m_fraudes = col2.empty()
    m_potenciales = col3.empty()
    m_sospechosas = col4.empty()
    m_total.metric("Transacciones Totales", len(dfg))
    m_fraudes.metric("Fraudes", len(fraudes))
    m_potenciales.metric("Potenciales", len(potenciales))
    m_sospechosas.metric("Sospechosas", len(sospechosas))

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        # filtro de clasificacion
        opcion = st.selectbox("Filtrar por clasificación", ["Todas"] + dfg["prediccion"].unique().tolist())
        if opcion != "Todas":
            dfg = dfg[dfg["prediccion"] == opcion]

    tabla_general = st.empty()
    tabla_general.dataframe(
        dfg[[  # columnas que se muestran
            "fecha_hora",
            "type",
            "prediccion",
            "probabilidad %",
            "amount",
            "oldbalanceOrg",
            "newbalanceOrig",
            "oldbalanceDest",
            "newbalanceDest"
        ]],
        hide_index=True,
        use_container_width=True,
        column_config={  # cambiar nombre/formato de columnas solo en la vista
            "fecha_hora": st.column_config.DatetimeColumn("Fecha y Hora", format="DD/MM/YYYY - HH:mm:ss"),
            "type": st.column_config.TextColumn("Tipo"),
            "prediccion": st.column_config.TextColumn("Clasificación"),
            "amount": st.column_config.NumberColumn("Monto"),
            "probabilidad %": st.column_config.NumberColumn("Probabilidad %"),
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
        conteo = dfg_charts["prediccion"].value_counts().reset_index()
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
        dfg_charts["hora"] = dfg_charts["fecha_hora"].dt.hour
        conteo_horas = (
            dfg_charts[dfg_charts["prediccion"].isin(["Fraude", "Sospechosa", "Potencial"])]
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
