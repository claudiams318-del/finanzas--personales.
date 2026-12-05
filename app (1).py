import pandas as pd
import streamlit as st

# 1. Configuración básica de la página
st.set_page_config(
    page_title="Mi Presupuesto Personal", page_icon="💰", layout="wide"
)

st.title("💰 Control de Presupuesto Personal")
st.write(
    "Sube tu archivo de movimientos (.csv o .xlsx) para analizar tus ingresos,"
    " gastos y ahorro."
)

# 2. Botón para subir el archivo
archivo_subido = st.file_uploader(
    "Elige un archivo CSV o Excel", type=["csv", "xlsx"]
)

if archivo_subido is not None:
    try:
        # 3. Leer el archivo según su extensión
        if archivo_subido.name.endswith(".csv"):
            df = pd.read_csv(archivo_subido)
        else:
            df = pd.read_excel(archivo_subido, engine="openpyxl")

        # Limpiar posibles espacios en los nombres de las columnas
        df.columns = df.columns.str.strip()

        # Verificar que estén las columnas requeridas
        columnas_requeridas = [
            "Fecha",
            "Tipo",
            "Categoria",
            "Descripcion",
            "Monto",
        ]
        if not all(col in df.columns for col in columnas_requeridas):
            st.error(
                "El archivo debe contener exactamente estas columnas:"
                f" {', '.join(columnas_requeridas)}"
            )
        else:
            # Asegurar que la columna Monto sea numérica
            df["Monto"] = pd.to_numeric(df["Monto"], errors="coerce").fillna(0)

            # Normalizar texto en 'Tipo' (ej. 'ingreso' -> 'Ingreso')
            df["Tipo"] = df["Tipo"].astype(str).str.strip().str.capitalize()

            # 4. Cálculos de indicadores clave
            total_ingresos = df[df["Tipo"] == "Ingreso"]["Monto"].sum()
            total_gastos = df[df["Tipo"] == "Gasto"]["Monto"].sum()
            balance_neto = total_ingresos - total_gastos

            st.subheader("📊 Resumen Financiero")
            col1, col2, col3 = st.columns(3)

            col1.metric("Total Ingresos", f"${total_ingresos:,.2f}")
            col2.metric("Total Gastos", f"${total_gastos:,.2f}")
            col3.metric(
                "Balance Neto (Ahorro)",
                f"${balance_neto:,.2f}",
                delta=f"{balance_neto:,.2f}",
            )

            st.divider()

            # 5. Gráfico de barras de gastos por categoría
            st.subheader("📉 Gastos por Categoría")
            df_gastos = df[df["Tipo"] == "Gasto"]

            if not df_gastos.empty:
                gastos_por_cat = (
                    df_gastos.groupby("Categoria")["Monto"]
                    .sum()
                    .sort_values(ascending=False)
                )
                st.bar_chart(gastos_por_cat)
            else:
                st.info("No hay gastos registrados en este archivo.")

            st.divider()

            # 6. Tabla filtrable de movimientos
            st.subheader("📋 Detalle de Movimientos")
            categorias_disponibles = ["Todas"] + sorted(
                df["Categoria"].unique().tolist()
            )
            categoria_elegida = st.selectbox(
                "Filtrar por categoría:", categorias_disponibles
            )

            if categoria_elegida != "Todas":
                df_filtrado = df[df["Categoria"] == categoria_elegida]
            else:
                df_filtrado = df

            st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    except Exception as e:
        st.error(f"Ocurrió un error al procesar el archivo: {e}")
else:
    st.info(
        "👆 Por favor, sube un archivo para comenzar a visualizar tus datos."
    )
