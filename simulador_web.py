"""
============================================================================
 SIMULADOR WEB DE TORNILLO TRANSPORTADOR / SINFÍN
 Streamlit + Plotly + NumPy
 Ejecutar:  streamlit run simulador_web.py
============================================================================
 Fórmulas:
   ω      = 2πN/60
   θ(t)   = ω·t
   n(t)   = θ/(2π)
   x(t)   = n·p
   A      = π/4·(D² - d²)
   Q      = A·p·N/60
   Q_real = η·Q
   T      = F·R
   P      = T·ω
   τ      = 16·T·1000 / (π·d³)
============================================================================
"""

import numpy as np
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------------------------------------------------------------------------
# Configuración de página
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Simulador Tornillo Transportador",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CSS personalizado (look moderno, tipo dashboard)
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stMetric {
        background-color: #1e2530;
        padding: 15px;
        border-radius: 12px;
        border-left: 5px solid #89b4fa;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    .stMetric label { color: #89b4fa !important; font-weight: bold; }
    .stMetric [data-testid="stMetricValue"] {
        color: #a6e3a1 !important; font-size: 1.6rem !important;
    }
    h1 { color: #89b4fa; text-align: center; }
    h2 { color: #cba6f7; border-bottom: 2px solid #45475a; padding-bottom: 5px; }
    .stSlider label { color: #cdd6f4 !important; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Título
# ---------------------------------------------------------------------------
st.title("🌀 Simulador Interactivo de Tornillo Transportador / Sinfín")
st.markdown(
    "<p style='text-align:center; color:#94a3b8; font-size:1.1rem;'>"
    "Análisis cinemático, caudal, torque, potencia y esfuerzo cortante en tiempo real"
    "</p>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar: parámetros de entrada
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Parámetros de entrada")

    rpm   = st.slider("Velocidad N (RPM)",       10,  600,  60, 5)
    pitch = st.slider("Paso p (m/vuelta)",       0.01, 0.30, 0.05, 0.005, format="%.3f")
    D     = st.slider("Diámetro exterior D (m)", 0.10, 0.80, 0.30, 0.01)
    d     = st.slider("Diámetro del eje d (m)",  0.02, 0.20, 0.05, 0.005, format="%.3f")
    eta   = st.slider("Eficiencia η",            0.30, 1.00, 0.85, 0.01)
    F     = st.slider("Fuerza resistiva F (N)",  10,  5000, 500, 10)
    R     = st.slider("Radio de aplicación R (m)", 0.05, 0.60, 0.15, 0.01)
    t_max = st.slider("Tiempo simulación (s)",   2.0, 20.0, 6.0, 0.5)

    st.markdown("---")
    st.caption("💡 Mueve los sliders y observa los resultados en tiempo real.")

# ---------------------------------------------------------------------------
# Cálculos (fórmulas exactas del documento)
# ---------------------------------------------------------------------------
omega = 2 * np.pi * rpm / 60
A = np.pi / 4 * (D**2 - d**2)
Q = A * pitch * rpm / 60
Q_real = eta * Q
T = F * R
P = T * omega
P_hp = P / 745.7
tau = 16 * T * 1000 / (np.pi * d**3)   # Pa
tau_MPa = tau / 1e6

# ---------------------------------------------------------------------------
# Tarjetas de resultados principales
# ---------------------------------------------------------------------------
st.markdown("## 📊 Resultados instantáneos")

cols = st.columns(4)
cols[0].metric("Velocidad angular ω", f"{omega:.2f} rad/s")
cols[1].metric("Caudal teórico Q",    f"{Q:.6f} m³/s")
cols[2].metric("Caudal real Q_real",  f"{Q_real:.6f} m³/s")
cols[3].metric("Área útil A",         f"{A:.4f} m²")

cols = st.columns(4)
cols[0].metric("Torque T",             f"{T:.2f} N·m")
cols[1].metric("Potencia P",           f"{P:.2f} W")
cols[2].metric("Potencia en HP",       f"{P_hp:.3f} HP")
cols[3].metric("Esfuerzo cortante τ",  f"{tau_MPa:.3f} MPa")

# ---------------------------------------------------------------------------
# Gráfica 1: Cinemática temporal (x(t) y Q(t))
# ---------------------------------------------------------------------------
st.markdown("## 📈 Evolución temporal")

t = np.linspace(0, t_max, 400)
theta = omega * t
n_rev = theta / (2 * np.pi)
x = n_rev * pitch
Q_t = np.full_like(t, Q)

fig1 = make_subplots(
    rows=1, cols=2,
    subplot_titles=("Desplazamiento axial x(t)", "Caudal teórico Q(t)"))

fig1.add_trace(
    go.Scatter(x=t, y=x, mode="lines",
               line=dict(color="#89b4fa", width=3),
               name="x(t)"),
    row=1, col=1)
fig1.update_xaxes(title_text="Tiempo [s]", row=1, col=1)
fig1.update_yaxes(title_text="x [m]", row=1, col=1)

fig1.add_trace(
    go.Scatter(x=t, y=Q_t, mode="lines",
               line=dict(color="#a6e3a1", width=3),
               name="Q(t)"),
    row=1, col=2)
fig1.update_xaxes(title_text="Tiempo [s]", row=1, col=2)
fig1.update_yaxes(title_text="Q [m³/s]", row=1, col=2)

fig1.update_layout(
    template="plotly_dark",
    height=400,
    showlegend=False,
    paper_bgcolor="#0e1117",
    plot_bgcolor="#1e2530",
    font=dict(color="#cdd6f4"))
st.plotly_chart(fig1, use_container_width=True)

# ---------------------------------------------------------------------------
# Gráfica 2: Barrido paramétrico (RPM vs P, T, Q)
# ---------------------------------------------------------------------------
st.markdown("## 🔬 Barrido paramétrico: efecto de las RPM")

rpms = np.linspace(10, 600, 200)
omegas = 2 * np.pi * rpms / 60
Ps = T * omegas
Qs = A * pitch * rpms / 60
Ts = np.full_like(rpms, T)

fig2 = make_subplots(specs=[[{"secondary_y": True}]])
fig2.add_trace(
    go.Scatter(x=rpms, y=Ps, mode="lines",
               line=dict(color="#f9e2af", width=3),
               name="Potencia [W]"),
    secondary_y=False)
fig2.add_trace(
    go.Scatter(x=rpms, y=Qs, mode="lines",
               line=dict(color="#a6e3a1", width=3),
               name="Caudal [m³/s]"),
    secondary_y=True)
fig2.add_trace(
    go.Scatter(x=rpms, y=Ts, mode="lines",
               line=dict(color="#f38ba8", width=3, dash="dash"),
               name="Torque [N·m]"),
    secondary_y=False)
fig2.add_vline(x=rpm, line_dash="dot", line_color="#cba6f7",
               annotation_text=f"RPM actual = {rpm}",
               annotation_position="top")

fig2.update_xaxes(title_text="RPM")
fig2.update_yaxes(title_text="Potencia [W] / Torque [N·m]", secondary_y=False)
fig2.update_yaxes(title_text="Caudal [m³/s]", secondary_y=True)
fig2.update_layout(
    template="plotly_dark",
    height=450,
    paper_bgcolor="#0e1117",
    plot_bgcolor="#1e2530",
    font=dict(color="#cdd6f4"),
    legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------------------------
# Gráfica 3: Animación de la manivela (usando frames de Plotly)
# ---------------------------------------------------------------------------
st.markdown("## 🎞️ Cinemática de la manivela (animación)")

n_frames = 60
thetas = np.linspace(0, 2 * np.pi, n_frames)

fig3 = go.Figure()

# Círculo guía
fig3.add_shape(type="circle", x0=-0.5, y0=-0.5, x1=0.5, y1=0.5,
               line=dict(color="#45475a", width=2, dash="dash"))

# Centro
fig3.add_trace(go.Scatter(x=[0], y=[0], mode="markers",
                          marker=dict(size=12, color="#cba6f7"),
                          name="Centro"))

# Frame inicial
fig3.add_trace(go.Scatter(x=[0, 0.5], y=[0, 0], mode="lines+markers",
                          line=dict(color="#f38ba8", width=4),
                          marker=dict(size=10, color="#f38ba8"),
                          name="Manivela"))

frames = []
for th in thetas:
    frames.append(go.Frame(
        data=[go.Scatter(x=[0, 0.5 * np.cos(th)],
                         y=[0, 0.5 * np.sin(th)],
                         mode="lines+markers",
                         line=dict(color="#f38ba8", width=4),
                         marker=dict(size=10, color="#f38ba8"))],
        name=str(th)))

fig3.frames = frames

fig3.update_layout(
    template="plotly_dark",
    height=450,
    paper_bgcolor="#0e1117",
    plot_bgcolor="#1e2530",
    font=dict(color="#cdd6f4"),
    xaxis=dict(range=[-0.7, 0.7], scaleanchor="y", showgrid=False, zeroline=False),
    yaxis=dict(range=[-0.7, 0.7], showgrid=False, zeroline=False),
    updatemenus=[dict(
        type="buttons",
        showactive=False,
        buttons=[
            dict(label="▶ Play",
                 method="animate",
                 args=[None, dict(frame=dict(duration=50, redraw=True),
                                  fromcurrent=True)]),
            dict(label="⏸ Pausa",
                 method="animate",
                 args=[[None], dict(frame=dict(duration=0, redraw=False),
                                    mode="immediate")]),
        ])],
    title=f"Manivela girando a ω = {omega:.2f} rad/s")
st.plotly_chart(fig3, use_container_width=True)

# ---------------------------------------------------------------------------
# Tabla de resultados + descarga CSV
# ---------------------------------------------------------------------------
st.markdown("## 📋 Tabla de resultados")

import pandas as pd
df = pd.DataFrame({
    "Parámetro": ["RPM", "Paso", "D ext", "d eje", "Eficiencia",
                  "Fuerza", "Radio",
                  "ω", "Área útil", "Q teórico", "Q real",
                  "Torque", "Potencia W", "Potencia HP", "Esfuerzo cortante"],
    "Valor": [rpm, pitch, D, d, eta, F, R,
              f"{omega:.4f}", f"{A:.6f}", f"{Q:.8f}", f"{Q_real:.8f}",
              f"{T:.4f}", f"{P:.4f}", f"{P_hp:.6f}", f"{tau_MPa:.4f}"],
    "Unidad": ["rpm", "m/vuelta", "m", "m", "-", "N", "m",
               "rad/s", "m²", "m³/s", "m³/s",
               "N·m", "W", "HP", "MPa"]
})
st.dataframe(df, use_container_width=True, hide_index=True)

st.download_button(
    "💾 Descargar resultados en CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="resultados_tornillo.csv",
    mime="text/csv")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption("🌀 Simulador desarrollado con Streamlit + Plotly + NumPy  |  "
           "Fórmulas según documento técnico")