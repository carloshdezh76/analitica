import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Dashboard de ventas | EDA",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Dashboard de ventas")
st.caption("Análisis exploratorio de datos (EDA) con 1.000 registros sintéticos.")

REGIONES = ["Antioquia", "Cundinamarca", "Valle del Cauca", "Atlántico", "Santander"]
CIUDADES = {
    "Antioquia": ["Medellín", "Envigado", "Rionegro"],
    "Cundinamarca": ["Bogotá", "Chía", "Soacha"],
    "Valle del Cauca": ["Cali", "Palmira", "Buenaventura"],
    "Atlántico": ["Barranquilla", "Soledad", "Malambo"],
    "Santander": ["Bucaramanga", "Floridablanca", "Girón"],
}
CATEGORIAS = ["Tecnología", "Hogar", "Deportes", "Oficina", "Accesorios"]
PRODUCTOS = {
    "Tecnología": ["Audífonos", "Teclado", "Monitor", "Mouse"],
    "Hogar": ["Lámpara", "Cafetera", "Organizador", "Ventilador"],
    "Deportes": ["Balón", "Mancuernas", "Mat de yoga", "Botella deportiva"],
    "Oficina": ["Silla", "Escritorio", "Cuaderno", "Archivador"],
    "Accesorios": ["Mochila", "Reloj", "Cartera", "Gafas"],
}

@st.cache_data
def generar_datos(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = 1000

    fechas = pd.to_datetime(
        rng.integers(
            pd.Timestamp("2025-01-01").value // 10**9,
            pd.Timestamp("2025-12-31").value // 10**9,
            size=n
        ),
        unit="s"
    ).normalize()

    regiones = rng.choice(REGIONES, size=n)
    ciudades = [rng.choice(CIUDADES[r]) for r in regiones]
    categorias = rng.choice(CATEGORIAS, size=n, p=[0.28, 0.22, 0.18, 0.17, 0.15])
    productos = [rng.choice(PRODUCTOS[c]) for c in categorias]
    unidades = rng.integers(1, 16, size=n)
    precios = np.round(rng.uniform(25000, 900000, size=n), 0)
    descuentos = np.round(rng.choice(
        [0, 0.05, 0.10, 0.15, 0.20], size=n,
        p=[0.35, 0.20, 0.25, 0.15, 0.05]
    ), 2)
    ventas = np.round(unidades * precios * (1 - descuentos), 0)

    return pd.DataFrame({
        "fecha": fechas,
        "pedido_id": [f"PED-{i:04d}" for i in range(1, n + 1)],
        "region": regiones,
        "ciudad": ciudades,
        "categoria": categorias,
        "producto": productos,
        "unidades": unidades,
        "precio_unitario": precios,
        "descuento": descuentos,
        "ventas": ventas,
    })

if "seed" not in st.session_state:
    st.session_state.seed = 42

with st.sidebar:
    st.header("Filtros")
    if st.button("🎲 Generar otra muestra aleatoria", use_container_width=True):
        st.session_state.seed += 1
    df = generar_datos(st.session_state.seed)

    regiones_sel = st.multiselect(
        "Región", options=sorted(df["region"].unique()),
        default=sorted(df["region"].unique())
    )
    categorias_sel = st.multiselect(
        "Categoría", options=sorted(df["categoria"].unique()),
        default=sorted(df["categoria"].unique())
    )
    fecha_min, fecha_max = st.date_input(
        "Rango de fechas",
        value=(df["fecha"].min().date(), df["fecha"].max().date()),
        min_value=df["fecha"].min().date(),
        max_value=df["fecha"].max().date()
    )

filtrado = df[
    df["region"].isin(regiones_sel)
    & df["categoria"].isin(categorias_sel)
    & df["fecha"].dt.date.between(fecha_min, fecha_max)
].copy()

if filtrado.empty:
    st.warning("No hay registros para los filtros seleccionados.")
    st.stop()

# Indicadores principales
total_ventas = filtrado["ventas"].sum()
total_pedidos = filtrado["pedido_id"].nunique()
ticket_promedio = filtrado["ventas"].mean()
unidades_vendidas = filtrado["unidades"].sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ventas totales", f"${total_ventas:,.0f}")
c2.metric("Número de pedidos", f"{total_pedidos:,}")
c3.metric("Venta promedio por pedido", f"${ticket_promedio:,.0f}")
c4.metric("Unidades vendidas", f"{unidades_vendidas:,}")

st.divider()

tab1, tab2, tab3 = st.tabs(["📈 Resumen de ventas", "🔎 Análisis exploratorio (EDA)", "🧾 Datos"])

with tab1:
    col1, col2 = st.columns(2)

    ventas_tiempo = (
        filtrado.set_index("fecha")
        .resample("MS")["ventas"].sum()
        .reset_index()
    )
    with col1:
        st.subheader("Ventas por mes")
        fig = px.line(
            ventas_tiempo, x="fecha", y="ventas", markers=True,
            labels={"fecha": "Mes", "ventas": "Ventas ($)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    ventas_categoria = (
        filtrado.groupby("categoria", as_index=False)["ventas"]
        .sum().sort_values("ventas", ascending=False)
    )
    with col2:
        st.subheader("Ventas por categoría")
        fig = px.bar(
            ventas_categoria, x="categoria", y="ventas",
            labels={"categoria": "Categoría", "ventas": "Ventas ($)"},
            text_auto=".2s"
        )
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Ventas por región")
        por_region = filtrado.groupby("region", as_index=False)["ventas"].sum()
        fig = px.pie(por_region, names="region", values="ventas", hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    with col4:
        st.subheader("Productos más vendidos")
        top_productos = (
            filtrado.groupby("producto", as_index=False)["unidades"]
            .sum().nlargest(10, "unidades")
        )
        fig = px.bar(
            top_productos.sort_values("unidades"),
            x="unidades", y="producto", orientation="h",
            labels={"unidades": "Unidades", "producto": "Producto"}
        )
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Dimensiones y tipos de datos")
    info = pd.DataFrame({
        "columna": filtrado.columns,
        "tipo_de_dato": [str(t) for t in filtrado.dtypes],
        "valores_no_nulos": filtrado.notna().sum().values,
        "valores_nulos": filtrado.isna().sum().values,
        "valores_unicos": filtrado.nunique().values,
    })
    st.dataframe(info, use_container_width=True, hide_index=True)

    st.subheader("Estadística descriptiva")
    st.dataframe(filtrado.describe(include="all").T, use_container_width=True)

    numericas = filtrado.select_dtypes(include=np.number)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Distribución de las ventas")
        fig = px.histogram(
            filtrado, x="ventas", nbins=30, marginal="box",
            labels={"ventas": "Ventas ($)"}
        )
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Distribución de unidades")
        fig = px.histogram(
            filtrado, x="unidades", nbins=15,
            labels={"unidades": "Unidades"}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Matriz de correlación")
    corr = numericas.corr()
    fig = px.imshow(
        corr, text_auto=".2f", aspect="auto",
        color_continuous_scale="RdBu_r", zmin=-1, zmax=1
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Ventas vs. unidades")
    fig = px.scatter(
        filtrado, x="unidades", y="ventas", color="categoria",
        hover_data=["producto", "region", "descuento"],
        labels={"unidades": "Unidades", "ventas": "Ventas ($)"}
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader(f"Registros filtrados: {len(filtrado):,}")
    st.dataframe(filtrado, use_container_width=True, hide_index=True)
    csv = filtrado.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Descargar datos filtrados (CSV)",
        data=csv,
        file_name="datos_ventas.csv",
        mime="text/csv"
    )

st.caption(
    "Datos sintéticos generados aleatoriamente para fines de demostración. "
    "La tabla contiene exactamente 10 columnas y 1.000 registros antes de aplicar filtros."
)
