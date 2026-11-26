import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
import numpy as np
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BORDERGUARD 360",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# INDUSTRIAL DASHBOARD DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #050b14;
    color: #e2e8f0;
}

[data-testid="stSidebar"] {
    background: #0a1424;
    border-right: 1px solid #164e63;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #101e30, #07101c);
    border: 1px solid #164e63;
    border-radius: 12px;
    padding: 18px;
}

h1, h2, h3 {
    color: #38bdf8 !important;
}

.block-container {
    padding-top: 2rem;
}

.control-header {
    background: linear-gradient(90deg, #07111f, #102b40);
    border: 1px solid #0891b2;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 20px;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 5px;
    color: #22d3ee;
}

.subtitle {
    color: #94a3b8;
    letter-spacing: 3px;
    font-size: 13px;
}
</style>

<div class="control-header">
    <div class="main-title">BORDERGUARD 360</div>
    <div class="subtitle">
        INTEGRATED BORDER & MARITIME DIGITAL TWIN
        | SIMULATION MODE
    </div>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIMULATION CONTROLS
# --------------------------------------------------

st.sidebar.title("CONTROL TERMINAL")

scenario = st.sidebar.selectbox(
    "Operating scenario",
    [
        "Custom Simulation",
        "Normal Operation",
        "Bridge Overloading",
        "Excessive Vibration",
        "Coastal Flooding",
        "Combined Emergency"
    ]
)

presets = {
    "Normal Operation": (20, 0.1, 1.0, 1.0),
    "Bridge Overloading": (95, 0.2, 2.0, 1.0),
    "Excessive Vibration": (30, 1.8, 8.0, 1.0),
    "Coastal Flooding": (25, 0.2, 1.0, 7.0),
    "Combined Emergency": (95, 1.8, 12.0, 7.0)
}

if scenario == "Custom Simulation":

    load = st.sidebar.slider(
        "Bridge axial load (kN)", 0, 100, 20
    )

    vibration = st.sidebar.slider(
        "Vibration (g)", 0.0, 2.0, 0.1, 0.1
    )

    tilt = st.sidebar.slider(
        "Structural inclination (°)", 0.0, 20.0, 1.0
    )

    water = st.sidebar.slider(
        "Coastal water depth (m)", 0.0, 8.0, 1.0
    )

else:
    load, vibration, tilt, water = presets[scenario]

solar = st.sidebar.slider(
    "Solar generation (W)", 0, 200, 120
)

battery = st.sidebar.slider(
    "Battery charge (%)", 0, 100, 85
)

animate = st.sidebar.toggle(
    "Animate energy and data flow", value=True
)

# --------------------------------------------------
# MECHANICAL ENGINEERING CALCULATIONS
# --------------------------------------------------

force = load * 1000
area = 0.001
youngs_modulus = 200e9
member_length = 10
density = 1025
gravity = 9.81

stress = force / area / 1e6
strain = (force / area) / youngs_modulus
deformation = (
    force * member_length /
    (area * youngs_modulus)
) * 1000

pressure = density * gravity * water / 1000

# Illustrative demonstration thresholds only

bridge_risk = max(
    stress / 80,
    vibration / 1.2,
    tilt / 10
)

marine_risk = water / 5

health = max(
    0,
    100 - 40 * max(bridge_risk, marine_risk)
)

def condition_color(risk):

    if risk >= 1:
        return "#ff334f"

    elif risk >= 0.6:
        return "#ffb020"

    return "#00e5a0"

bridge_color = condition_color(bridge_risk)
marine_color = condition_color(marine_risk)

# --------------------------------------------------
# INSTRUMENT GAUGES
# --------------------------------------------------

def gauge(title, value, maximum, unit, color):

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={
            "suffix": unit,
            "font": {"color": color, "size": 30}
        },
        title={
            "text": title,
            "font": {"size": 15, "color": "#94a3b8"}
        },
        gauge={
            "axis": {
                "range": [0, maximum],
                "tickcolor": "#64748b"
            },
            "bar": {"color": color},
            "bgcolor": "#101e30",
            "borderwidth": 1,
            "bordercolor": "#164e63"
        }
    ))

    fig.update_layout(
        height=210,
        paper_bgcolor="#091321",
        font_color="white",
        margin=dict(l=25, r=25, t=45, b=20)
    )

    return fig

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.plotly_chart(
        gauge("AXIAL STRESS", stress, 100,
              " MPa", bridge_color),
        use_container_width=True
    )

with c2:
    st.plotly_chart(
        gauge("VIBRATION", vibration, 2,
              " g", bridge_color),
        use_container_width=True
    )

with c3:
    st.plotly_chart(
        gauge("WATER DEPTH", water, 8,
              " m", marine_color),
        use_container_width=True
    )

with c4:
    st.plotly_chart(
        gauge("DEMO HEALTH INDEX", health, 100,
              "%", condition_color(1 - health / 100)),
        use_container_width=True
    )

# --------------------------------------------------
# 3D BRIDGE DIGITAL TWIN
# --------------------------------------------------

def bridge_model():

    fig = go.Figure()

    length = 10
    width = 3
    height = 2.5
    sections = 8

    positions = np.linspace(0, length, sections + 1)

    # Exaggerated illustrative displacement
    def displacement(x):
        return (
            deformation / 10 *
            np.sin(np.pi * x / length)
        )

    def beam(p1, p2, color, thickness=6):

        fig.add_trace(go.Scatter3d(
            x=[p1[0], p2[0]],
            y=[p1[1], p2[1]],
            z=[p1[2], p2[2]],
            mode="lines",
            line=dict(color=color, width=thickness),
            hoverinfo="skip",
            showlegend=False
        ))

    # Truss members

    for y in [0, width]:

        for i in range(sections):

            x1 = positions[i]
            x2 = positions[i + 1]

            z1 = 3 - displacement(x1)
            z2 = 3 - displacement(x2)

            beam(
                (x1, y, z1),
                (x2, y, z2),
                bridge_color
            )

            beam(
                (x1, y, z1 + height),
                (x2, y, z2 + height),
                bridge_color
            )

            beam(
                (x1, y, z1),
                (x1, y, z1 + height),
                bridge_color
            )

            beam(
                (x1, y, z1),
                (x2, y, z2 + height),
                bridge_color
            )

            beam(
                (x1, y, z1 + height),
                (x2, y, z2),
                bridge_color,
                3
            )

        beam(
            (length, y, 3),
            (length, y, 3 + height),
            bridge_color
        )

    # Cross members

    for x in positions:

        z = 3 - displacement(x)

        beam((x, 0, z), (x, width, z), "#64748b")

        beam(
            (x, 0, z + height),
            (x, width, z + height),
            bridge_color
        )

    # Bridge deck

    X, Y = np.meshgrid(
        np.linspace(0, length, 40),
        np.linspace(0, width, 10)
    )

    Z = 3 - displacement(X)

    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z,
        colorscale=[[0, "#334155"], [1, "#64748b"]],
        showscale=False,
        opacity=0.85,
        hoverinfo="skip"
    ))

    # Bridge support columns

    for x in [0, length]:

        for y in [0, width]:

            beam(
                (x, y, 0),
                (x, y, 3),
                "#64748b",
                15
            )

    # Virtual sensor nodes

    fig.add_trace(go.Scatter3d(
        x=[2, 5, 8],
        y=[1.5, 1.5, 1.5],
        z=[3.3, 3.3, 3.3],
        mode="markers+text",
        marker=dict(
            size=7,
            color="#22d3ee",
            line=dict(color="white", width=1)
        ),
        text=["LOAD", "VIBRATION", "TILT"],
        textposition="top center",
        textfont=dict(color="#67e8f9", size=10),
        showlegend=False
    ))

    fig.update_layout(
        height=440,
        paper_bgcolor="#091321",
        font_color="white",
        margin=dict(l=0, r=0, t=20, b=0),
        scene=dict(
            bgcolor="#091321",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode="data",
            camera=dict(
                eye=dict(x=1.6, y=2.0, z=1.2)
            )
        )
    )

    return fig

# --------------------------------------------------
# 3D MARITIME DIGITAL TWIN
# --------------------------------------------------

def maritime_model():

    fig = go.Figure()

    x = np.linspace(0, 12, 45)
    y = np.linspace(0, 8, 35)

    X, Y = np.meshgrid(x, y)

    Z = water + 0.08 * np.sin(X * 2 + Y)

    # Water surface

    fig.add_trace(go.Surface(
        x=X,
        y=Y,
        z=Z,
        colorscale=[
            [0, "#082f49"],
            [0.5, "#0369a1"],
            [1, "#22d3ee"]
        ],
        showscale=False,
        opacity=0.7,
        hoverinfo="skip"
    ))

    # Jetty deck

    deck_x, deck_y = np.meshgrid(
        np.linspace(1, 10, 20),
        np.linspace(2, 4, 10)
    )

    fig.add_trace(go.Surface(
        x=deck_x,
        y=deck_y,
        z=np.full_like(deck_x, 5.0),
        colorscale=[
            [0, marine_color],
            [1, marine_color]
        ],
        showscale=False
    ))

    # Structural piles

    for px in [1, 4, 7, 10]:

        for py in [2, 4]:

            fig.add_trace(go.Scatter3d(
                x=[px, px],
                y=[py, py],
                z=[0, 5],
                mode="lines",
                line=dict(
                    color="#94a3b8",
                    width=12
                ),
                showlegend=False
            ))

    # Water monitoring node

    fig.add_trace(go.Scatter3d(
        x=[5],
        y=[3],
        z=[6],
        mode="markers+text",
        marker=dict(
            size=9,
            color=marine_color
        ),
        text=["WATER SENSOR"],
        textposition="top center",
        showlegend=False
    ))

    fig.update_layout(
        height=440,
        paper_bgcolor="#091321",
        font_color="white",
        margin=dict(l=0, r=0, t=20, b=0),
        scene=dict(
            bgcolor="#091321",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(
                range=[0, 9],
                visible=False
            ),
            aspectmode="data",
            camera=dict(
                eye=dict(x=1.6, y=1.8, z=1.4)
            )
        )
    )

    return fig

# --------------------------------------------------
# DIGITAL TWIN DISPLAY
# --------------------------------------------------

st.subheader("LIVE DIGITAL TWIN — SIMULATED")

left, right = st.columns(2)

with left:

    st.markdown("### BORDER BRIDGE")

    st.plotly_chart(
        bridge_model(),
        use_container_width=True
    )

    st.caption(
        "Illustrative deformation is exaggerated "
        "for visual demonstration."
    )

with right:

    st.markdown("### MARITIME JETTY")

    st.plotly_chart(
        maritime_model(),
        use_container_width=True
    )

    st.caption(
        "Simulated water surface and jetty condition."
    )

# --------------------------------------------------
# ANIMATED ENERGY AND DATA FLOW
# --------------------------------------------------

st.subheader("ENERGY & IoT DATA FLOW")

power_active = solar > 0 or battery > 0

energy_color = "#00e5a0" if power_active else "#475569"
data_color = "#22d3ee" if power_active else "#475569"

solar_color = "#00e5a0" if solar > 0 else "#475569"

animation_style = (
    "animation: flow 1.2s linear infinite;"
    if animate and power_active else ""
)

flow_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>

body {{
    margin: 0;
    background: #091321;
    font-family: Arial, sans-serif;
}}

.flow {{
    stroke-dasharray: 9 14;
    {animation_style}
}}

@keyframes flow {{
    to {{
        stroke-dashoffset: -46;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    .flow {{
        animation: none;
    }}
}}

.node {{
    fill: #101e30;
    stroke: #22d3ee;
    stroke-width: 1.5;
}}

text {{
    fill: #e2e8f0;
    font-family: Arial;
    font-size: 13px;
    text-anchor: middle;
}}

.value {{
    fill: #22d3ee;
    font-size: 18px;
    font-weight: bold;
}}

</style>
</head>

<body>

<svg viewBox="0 0 1000 340"
     width="100%"
     xmlns="http://www.w3.org/2000/svg">

<!-- Energy connections -->

<path d="M180 75 H280"
      stroke="{solar_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<path d="M440 75 H530"
      stroke="{energy_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<path d="M610 120 V160 H260 V200"
      stroke="{energy_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<path d="M610 120 V160 H510 V200"
      stroke="{energy_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<!-- Data connections -->

<path d="M260 290 V310 H680 V120"
      stroke="{data_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<path d="M510 290 V310"
      stroke="{data_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<path d="M690 75 H800"
      stroke="{data_color}"
      stroke-width="4"
      fill="none"
      class="flow"/>

<!-- Solar panel -->

<rect x="20" y="30" width="160" height="90"
      rx="12" class="node"/>

<text x="100" y="60">SOLAR ARRAY</text>
<text x="100" y="90" class="value">{solar} W</text>

<!-- Battery -->

<rect x="280" y="30" width="160" height="90"
      rx="12" class="node"/>

<text x="360" y="60">BATTERY</text>
<text x="360" y="90" class="value">{battery}%</text>

<!-- ESP32 -->

<rect x="530" y="30" width="160" height="90"
      rx="12" class="node"/>

<text x="610" y="60">ESP32</text>
<text x="610" y="90" class="value">IoT HUB</text>

<!-- Control centre -->

<rect x="800" y="30" width="180" height="90"
      rx="12" class="node"/>

<text x="890" y="60">CONTROL CENTRE</text>
<text x="890" y="90" class="value">
    {"ONLINE" if power_active else "OFFLINE"}
</text>

<!-- Bridge sensors -->

<rect x="160" y="200" width="200" height="90"
      rx="12"
      fill="#101e30"
      stroke="{bridge_color}"
      stroke-width="2"/>

<text x="260" y="230">BRIDGE SENSORS</text>
<text x="260" y="260" class="value">
    {stress:.1f} MPa
</text>

<!-- Maritime sensors -->

<rect x="410" y="200" width="200" height="90"
      rx="12"
      fill="#101e30"
      stroke="{marine_color}"
      stroke-width="2"/>

<text x="510" y="230">MARITIME SENSORS</text>
<text x="510" y="260" class="value">
    {water:.1f} m
</text>

<!-- Legend -->

<circle cx="790" cy="220" r="5" fill="#00e5a0"/>
<text x="880" y="225">ENERGY FLOW</text>

<circle cx="790" cy="250" r="5" fill="#22d3ee"/>
<text x="880" y="255">SENSOR DATA</text>

<text x="500" y="335" fill="#64748b">
    SIMULATED ENERGY AND DATA PATHS
</text>

</svg>
</body>
</html>
"""

components.html(flow_html, height=370)

# --------------------------------------------------
# MECHANICAL ANALYSIS
# --------------------------------------------------

st.subheader("MECHANICAL ENGINEERING ANALYSIS")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Axial Stress", f"{stress:.2f} MPa")
m2.metric("Elastic Strain", f"{strain * 1e6:.1f} µε")
m3.metric("Axial Elongation", f"{deformation:.3f} mm")
m4.metric("Hydrostatic Pressure", f"{pressure:.2f} kPa")

# --------------------------------------------------
# ENGINEERING GRAPHS
# --------------------------------------------------

def engineering_chart(x, y, title, xlabel, ylabel, color):

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="lines",
        line=dict(color=color, width=3),
        fill="tozeroy"
    ))

    fig.update_layout(
        title=title,
        height=300,
        paper_bgcolor="#091321",
        plot_bgcolor="#091321",
        font_color="#e2e8f0",
        xaxis_title=xlabel,
        yaxis_title=ylabel,
        margin=dict(l=45, r=20, t=50, b=40),
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b")
    )

    return fig

g1, g2 = st.columns(2)

with g1:

    loads = np.linspace(0, 100, 100)

    stresses = loads * 1000 / area / 1e6

    st.plotly_chart(
        engineering_chart(
            loads,
            stresses,
            "LOAD VS AXIAL STRESS",
            "Load (kN)",
            "Stress (MPa)",
            "#22d3ee"
        ),
        use_container_width=True
    )

with g2:

    depths = np.linspace(0, 8, 100)

    pressures = density * gravity * depths / 1000

    st.plotly_chart(
        engineering_chart(
            depths,
            pressures,
            "DEPTH VS HYDROSTATIC PRESSURE",
            "Depth (m)",
            "Pressure (kPa)",
            "#00e5a0"
        ),
        use_container_width=True
    )

g3, g4 = st.columns(2)

with g3:

    time = np.linspace(0, 5, 300)

    signal = vibration * np.sin(2 * np.pi * 3 * time)

    st.plotly_chart(
        engineering_chart(
            time,
            signal,
            "SIMULATED VIBRATION SIGNAL",
            "Time (s)",
            "Acceleration (g)",
            "#f59e0b"
        ),
        use_container_width=True
    )

with g4:

    elongation = (
        loads * 1000 * member_length /
        (area * youngs_modulus)
    ) * 1000

    st.plotly_chart(
        engineering_chart(
            loads,
            elongation,
            "LOAD VS AXIAL ELONGATION",
            "Load (kN)",
            "Elongation (mm)",
            "#a78bfa"
        ),
        use_container_width=True
    )

# --------------------------------------------------
# MAINTENANCE ALERT SYSTEM
# --------------------------------------------------

st.subheader("INTELLIGENT MAINTENANCE TERMINAL")

alerts = []

if stress >= 80:
    alerts.append(
        "Bridge load exceeds demonstration threshold."
    )

if vibration >= 1.2:
    alerts.append(
        "Abnormal vibration — inspection recommended."
    )

if tilt >= 10:
    alerts.append(
        "Abnormal structural inclination detected."
    )

if water >= 5:
    alerts.append(
        "Coastal flooding scenario activated."
    )

if battery < 20:
    alerts.append(
        "Low battery — power system inspection recommended."
    )

if not power_active:
    alerts.append(
        "Simulated IoT power supply unavailable."
    )

if alerts:

    for alert in alerts:
        st.error(alert)

else:
    st.success(
        "All simulated parameters are within "
        "the demonstration limits."
    )

# --------------------------------------------------
# DOWNLOADABLE REPORT
# --------------------------------------------------

report = pd.DataFrame([{
    "Scenario": scenario,
    "Load_kN": load,
    "Stress_MPa": stress,
    "Strain_microstrain": strain * 1e6,
    "Elongation_mm": deformation,
    "Vibration_g": vibration,
    "Tilt_deg": tilt,
    "Water_depth_m": water,
    "Pressure_kPa": pressure,
    "Solar_W": solar,
    "Battery_percent": battery,
    "Demo_health_index": health,
    "Alerts": "; ".join(alerts)
}])

st.download_button(
    "DOWNLOAD ENGINEERING REPORT",
    data=report.to_csv(index=False),
    file_name="BorderGuard360_Report.csv",
    mime="text/csv",
    use_container_width=True
)

with st.expander("Engineering assumptions and limitations"):

    st.write("""
    - Steel Young's modulus: 200 GPa.
    - Assumed axial member area: 0.001 square metres.
    - Assumed member length: 10 metres.
    - Seawater density: 1025 kg/m³.
    - The bridge calculations use an idealized axial member.
    - Displayed bridge deformation is illustrative, not FEA.
    - Energy flow is conceptual, not an electrical power balance.
    - Health index and alert thresholds are demonstration values.
    - All readings are simulated, not connected to physical sensors.
    """)

st.divider()

st.markdown("""
<div style="text-align:center; color:#64748b;
letter-spacing:3px; padding:15px;">
BORDERGUARD 360 | DIGITAL TWIN EDITION<br>
MONITOR • ANALYSE • PROTECT
</div>
""", unsafe_allow_html=True)