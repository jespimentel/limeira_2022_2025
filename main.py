import streamlit as st
import pandas as pd
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium

# Configuração da página
st.set_page_config(page_title="Mapa de Ocorrências", layout="wide")
st.title("Mapa de Ocorrências")

# 1. Carregamento e Limpeza dos Dados
@st.cache_data
def carregar_dados():
    df = pd.read_excel('dados_limeira.xlsx')
    df = df[['CIDADE', 'NUM_BO', 'DATA_OCORRENCIA_BO','HORA_OCORRENCIA_BO','DESCR_TIPOLOCAL', 
             'LATITUDE', 'LONGITUDE', 'RUBRICA', 'NATUREZA_APURADA', 'ANO_ESTATISTICA']]
    df['CIDADE'] = df['CIDADE'].str.strip()

    # Conversão de Latitude e Longitude (de object para float)
    df['LATITUDE'] = pd.to_numeric(df['LATITUDE'].astype(str).str.replace(',', '.'), errors='coerce')
    df['LONGITUDE'] = pd.to_numeric(df['LONGITUDE'].astype(str).str.replace(',', '.'), errors='coerce')
    
    # Remoção dos NaNs 
    df = df.dropna(subset=['LATITUDE', 'LONGITUDE'])
    df = df[(df['LATITUDE'] != 0.0) & (df['LONGITUDE'] != 0.0)]
    
    # Forçar NUM_BO como texto
    df['NUM_BO'] = df['NUM_BO'].astype(str)
    
    return df

df = carregar_dados()

# 2. Configuração dos Filtros da Barra Lateral
st.sidebar.header("Filtros")

# Obtenção de valores únicos para os filtros
cidades = sorted(df['CIDADE'].dropna().unique())
anos = sorted(df['ANO_ESTATISTICA'].dropna().unique())
naturezas = sorted(df['NATUREZA_APURADA'].dropna().unique())

cidade_selecionada = st.sidebar.selectbox("Selecione a Cidade", cidades)
ano_selecionado = st.sidebar.selectbox("Selecione o Ano", anos)

# Seleção múltipla permitindo exibir todas por padrão
naturezas_selecionadas = st.sidebar.multiselect(
    "Selecione a(s) Natureza(s) Apurada(s)", 
    options=naturezas, 
    default=[]
)

# 3. Aplicação dos Filtros no DataFrame
df_filtrado = df[
    (df['CIDADE'] == cidade_selecionada) &
    (df['ANO_ESTATISTICA'] == ano_selecionado) &
    (df['NATUREZA_APURADA'].isin(naturezas_selecionadas))
]

# 4. Geração do Mapa Folium com Cluster e Tabela
if not df_filtrado.empty:
    # Forçando a conversão para float nativo do Python para evitar erros no Folium
    lat_media = float(df_filtrado['LATITUDE'].mean())
    lon_media = float(df_filtrado['LONGITUDE'].mean())
    
    mapa = folium.Map(location=[lat_media, lon_media], zoom_start=12)
    marker_cluster = MarkerCluster().add_to(mapa)
    
    # Iteração sobre os dados filtrados (geração de marcadores)
    for _, row in df_filtrado.iterrows():
        popup_html = f"""
        <b>Número do BO:</b> {row['NUM_BO']}<br>
        <b>Data:</b> {row['DATA_OCORRENCIA_BO']}<br>
        <b>Rubrica:</b> {row['RUBRICA']}
        """
        
        folium.Marker(
            location=[float(row['LATITUDE']), float(row['LONGITUDE'])],
            popup=folium.Popup(popup_html, max_width=200)
        ).add_to(marker_cluster)
        
    # Renderização do mapa no Streamlit
    st_folium(mapa, width=1000, height=600, returned_objects=[])
    
    # Exibição do DataFrame filtrado abaixo do mapa
    st.markdown("### Detalhes das Ocorrências")
    st.dataframe(df_filtrado, width='stretch', hide_index=True)
    
else:
    st.info("'Natureza Apurada' não selecinada ou sem dados para exibir.")