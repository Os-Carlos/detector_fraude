import streamlit as st
import os
import dashboard
import historico

#titulo
st.set_page_config(page_title="Monitor de Transacciones", layout="wide", initial_sidebar_state="collapsed")

#sidebar
st.sidebar.title("Navegación")
pagina = st.sidebar.radio("Selecciona una vista:", ["Dashboard Diario", "Histórico General"])

log_file = "logs/log_transacciones.csv"

if os.path.exists(log_file):
    if pagina == "Dashboard Diario":
        dashboard.mostrar_dashboard()
    else:
        historico.mostrar_historico()
else:
    st.error("No se encontró el log de transacciones.")