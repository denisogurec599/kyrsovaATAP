# Лістинг Б — Повний код системи оцінки стійкості мережі (app.py)
# Файл: app.py
# Запуск: streamlit run app.py

import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import pandas as pd
import numpy as np
import copy
import random

# ── 1. КОНФІГУРАЦІЯ СТОРІНКИ ─────────────────────────────────
st.set_page_config(
    page_title='Аналіз стійкості мережі',
    page_icon='🔗',
    layout='wide'
)

st.markdown("""
<style>
    .stApp { background: #f5f7fa; color: #1a202c; }
    .stSidebar { background: #ffffff; border-right: 1px solid #dde3f0; }
    /* Selectbox та number_input — білий фон, темний текст */
    .stSidebar [data-baseweb="select"] > div,
    .stSidebar [data-baseweb="select"] span,
    .stSidebar [data-baseweb="input"] input,
    .stSidebar [data-baseweb="base-input"] {
        background-color: #ffffff !important;
        color: #1a202c !important;
        border-color: #b0bec5 !important;
    }
    /* Випадаючий список */
    [data-baseweb="popover"] [role="option"],
    [data-baseweb="menu"] { background: #ffffff !important; color: #1a202c !important; }
    .stSidebar [data-testid="stWidgetLabel"] p,
    .stSidebar [data-testid="stWidgetLabel"] span,
    .stSidebar [data-testid="stMarkdownContainer"] p,
    .stSidebar h1, .stSidebar h2, .stSidebar h3,
    .stSidebar .stSlider [data-testid="stTickBarMin"],
    .stSidebar .stSlider [data-testid="stTickBarMax"] { color: #1a202c !important; }
    .stButton > button {
        background: #1565c0 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .stButton > button:hover { background: #0d47a1 !important; }
    .stDownloadButton > button {
        background: #ffffff !important;
        color: #1565c0 !important;
        border: 1.5px solid #1565c0 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    h1, h2, h3 { color: #1a202c !important; }
    [data-testid="stMetricValue"] { color: #1565c0 !important; font-weight: 800 !important; }
    [data-testid="stMetricLabel"] { color: #1a202c !important; font-weight: 600 !important; }
    [data-testid="stMetricDelta"] { font-weight: 600 !important; }
    [data-testid="stMetric"] { background: #ffffff; border: 1px solid #dde3f0; border-radius: 10px; padding: 1rem !important; }
</style>
""", unsafe_allow_html=True)

st.title('🔗 Система оцінки стійкості комп\'ютерних мереж')
st.markdown('<span style="color:#546e7a">Інтерактивне моделювання відмов вузлів та аналіз топологічних метрик</span>', unsafe_allow_html=True)

# ── 2. БІЧНА ПАНЕЛЬ (ПАРАМЕТРИ) ──────────────────────────────
st.sidebar.header('⚙️ Параметри мережі')

topology_type = st.sidebar.selectbox(
    'Тип топології',
    ['Erdos-Renyi (Random)', 'Barabasi-Albert (Scale-Free)']
)
n_nodes = st.sidebar.slider('Кількість вузлів (n)', 10, 100, 30)
seed = st.sidebar.number_input('Random Seed', 1, 9999, 42)

if 'Erdos' in topology_type:
    prob = st.sidebar.slider('Ймовірність ребра (p)', 0.05, 0.50, 0.15)
    G = nx.erdos_renyi_graph(n_nodes, prob, seed=seed)
else:
    m_edges = st.sidebar.slider('Ребер на новий вузол (m)', 1, 5, 2)
    G = nx.barabasi_albert_graph(n_nodes, m_edges, seed=seed)

st.sidebar.header('💣 Параметри симуляції')
remove_pct = st.sidebar.slider('Частка вузлів для видалення (%)', 5, 90, 50)

# ── 3. ВІДОБРАЖЕННЯ ТОПОЛОГІЇ ────────────────────────────────
st.subheader('📊 Топологія мережі та метрики центральності')
col1, col2 = st.columns([3, 2])

# Світла тема для Plotly
PLOTLY_LAYOUT = dict(
    paper_bgcolor='#ffffff',
    plot_bgcolor='#f8f9fc',
    font=dict(color='#1a202c', family='sans-serif'),
)

with col1:
    dc = nx.degree_centrality(G)
    bc = nx.betweenness_centrality(G)
    cc = nx.closeness_centrality(G)

    pos = nx.spring_layout(G, seed=seed, k=0.8)
    edge_x, edge_y = [], []
    for u, v in G.edges():
        edge_x += [pos[u][0], pos[v][0], None]
        edge_y += [pos[u][1], pos[v][1], None]

    node_colors = [bc[n] for n in G.nodes()]
    node_x = [pos[n][0] for n in G.nodes()]
    node_y = [pos[n][1] for n in G.nodes()]
    node_labels = [f'Node {n}<br>DC={dc[n]:.3f}<br>BC={bc[n]:.3f}' for n in G.nodes()]

    fig_graph = go.Figure()
    fig_graph.add_trace(go.Scatter(
        x=edge_x, y=edge_y, mode='lines',
        line=dict(width=0.8, color='#b0bec5'), hoverinfo='none'
    ))
    fig_graph.add_trace(go.Scatter(
        x=node_x, y=node_y, mode='markers+text',
        marker=dict(
            size=14, color=node_colors, colorscale='RdYlGn_r',
            showscale=True,
            colorbar=dict(title=dict(text='BC', font=dict(color='#546e7a')), tickfont=dict(color='#546e7a')),
            line=dict(width=1, color='#90a4ae'),
        ),
        text=[str(n) for n in G.nodes()],
        textfont=dict(color='#1a202c', size=9),
        hovertext=node_labels, hoverinfo='text', textposition='top center'
    ))
    fig_graph.update_layout(
        title=dict(text='Граф мережі (колір = Betweenness Centrality)', font=dict(color='#1565c0', size=14)),
        showlegend=False, height=500,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        **PLOTLY_LAYOUT
    )
    st.plotly_chart(fig_graph, use_container_width=True)

with col2:
    metrics_df = pd.DataFrame({
        'Вузол': list(G.nodes()),
        'Degree Centrality': [round(dc[n], 4) for n in G.nodes()],
        'Betweenness': [round(bc[n], 4) for n in G.nodes()],
        'Closeness': [round(cc[n], 4) for n in G.nodes()]
    }).sort_values('Betweenness', ascending=False).head(10)

    styled = (
        metrics_df.style
        .background_gradient(subset=['Degree Centrality'], cmap='Blues',  vmin=0, vmax=1)
        .background_gradient(subset=['Betweenness'],       cmap='Reds',   vmin=0, vmax=1)
        .background_gradient(subset=['Closeness'],         cmap='Greens', vmin=0, vmax=1)
        .format({'Degree Centrality': '{:.4f}', 'Betweenness': '{:.4f}', 'Closeness': '{:.4f}'})
    )
    st.dataframe(styled, use_container_width=True)
    csv = metrics_df.to_csv(index=False).encode('utf-8')
    st.download_button('💾 Завантажити CSV', csv, 'metrics.csv', 'text/csv')

# ── 4. СИМУЛЯЦІЯ АТАК ────────────────────────────────────────
st.subheader('💥 Симуляція сценаріїв відмов')

def run_simulation(G_orig, a_type, frac, rng_seed):
    G_sim = copy.deepcopy(G_orig)
    n_total = len(G_sim.nodes())
    n_remove = int(n_total * frac / 100)
    lcc_vals = []
    steps = []
    for step in range(n_remove + 1):
        if len(G_sim.nodes()) == 0:
            lcc_vals.append(0.0); steps.append(step / n_total * 100); break
        lcc = len(max(nx.connected_components(G_sim), key=len)) / n_total * 100
        lcc_vals.append(round(lcc, 2))
        steps.append(round(step / n_total * 100, 1))
        if step < n_remove:
            if a_type == 'random':
                random.seed(rng_seed + step)
                node_to_remove = random.choice(list(G_sim.nodes()))
            elif a_type == 'degree':
                node_to_remove = max(dict(G_sim.degree()), key=lambda x: G_sim.degree(x))
            else:
                bc_live = nx.betweenness_centrality(G_sim)
                node_to_remove = max(bc_live, key=bc_live.get)
            G_sim.remove_node(node_to_remove)
    return steps, lcc_vals

if st.button('▶ Запустити симуляцію', type='primary'):
    with st.spinner('Виконується симуляція...'):
        steps_r, lcc_r = run_simulation(G, 'random', remove_pct, seed)
        steps_d, lcc_d = run_simulation(G, 'degree', remove_pct, seed)
        steps_b, lcc_b = run_simulation(G, 'betweenness', remove_pct, seed)

    fig_lcc = go.Figure()
    fig_lcc.add_trace(go.Scatter(
        x=steps_r, y=lcc_r, name='Випадкова',
        line=dict(color='#1565c0', dash='dot', width=2)
    ))
    fig_lcc.add_trace(go.Scatter(
        x=steps_d, y=lcc_d, name='Атака за DC',
        line=dict(color='#e65100', width=2)
    ))
    fig_lcc.add_trace(go.Scatter(
        x=steps_b, y=lcc_b, name='Атака за BC',
        line=dict(color='#c62828', width=2)
    ))
    fig_lcc.update_layout(
        title=dict(text='Динаміка LCC в процесі видалення вузлів', font=dict(color='#1565c0', size=14)),
        xaxis_title='Видалено вузлів (%)',
        yaxis_title='Розмір LCC (%)',
        xaxis=dict(gridcolor='#e8edf5', title_font=dict(color='#546e7a'), tickfont=dict(color='#546e7a')),
        yaxis=dict(range=[0, 105], gridcolor='#e8edf5', title_font=dict(color='#546e7a'), tickfont=dict(color='#546e7a')),
        legend=dict(bgcolor='#ffffff', bordercolor='#dde3f0', borderwidth=1, font=dict(color='#1a202c')),
        height=450,
        **PLOTLY_LAYOUT
    )
    st.plotly_chart(fig_lcc, use_container_width=True)

    col3, col4, col5 = st.columns(3)
    col3.metric('LCC (Random)',        f'{lcc_r[-1]:.1f}%', f'{lcc_r[-1]-100:.1f}%')
    col4.metric('LCC (Degree Attack)', f'{lcc_d[-1]:.1f}%', f'{lcc_d[-1]-100:.1f}%')
    col5.metric('LCC (BC Attack)',     f'{lcc_b[-1]:.1f}%', f'{lcc_b[-1]-100:.1f}%')