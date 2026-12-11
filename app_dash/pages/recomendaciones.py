"""Recomendaciones Club-Específico."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.presentation_labels import column_label
import dash
from urllib.parse import urlencode
import pandas as pd
from dash import html, dcc, callback, Input, Output
from dash import dash_table
from utils.carga_datos import cargar_final_preparado, league_emoji
from utils.similitud import ROLES_CONFIG, parse_age, parse_altura

dash.register_page(__name__, path='/recomendaciones', name='Recomendaciones')

df = cargar_final_preparado()
# Filtramos jugadores con minutos para evitar ruido
df = df[pd.to_numeric(df['Playing_Time_Min'], errors='coerce') > 500].copy()

# Aseguramos que existen las columnas para los filtros
if 'altura_cm' not in df.columns: df['altura_cm'] = pd.NA
if 'pie_habil' not in df.columns: df['pie_habil'] = pd.NA

def layout(**_query_parameters):
    return html.Div([
        html.H1('Recomendaciones de Fichaje', className='ss-title'),
        html.P('Genera una lista orientativa según rendimiento, edad, físico y valoración disponible. Una valoración desconocida no acredita encaje presupuestario.', className='ss-subtitle'),
        
        html.Div([
            html.Div([html.Label('Rol buscado', style={'fontWeight':'bold'}), dcc.Dropdown(id='rec-rol', options=[{'label': r, 'value': r} for r in ROLES_CONFIG.keys()], value='Central_Completo')], className='ss-filter'),
            html.Div([html.Label('Presupuesto Máx (M€)', style={'fontWeight':'bold'}), dcc.Slider(id='rec-valor', min=0, max=100, step=5, value=30, marks={0: '0', 30: '30M', 100: '100M'})], className='ss-filter ss-filter-wide'),
            html.Div([html.Label('Edad Máxima', style={'fontWeight':'bold'}), dcc.Slider(id='rec-age', min=16, max=35, step=1, value=24, marks={16: '16', 24: '24', 35: '35'})], className='ss-filter ss-filter-wide'),
            html.Div([html.Label('Altura Mínima (cm)', style={'fontWeight':'bold'}), dcc.Slider(id='rec-altura', min=160, max=200, step=5, value=170, marks={160: '160', 180: '180', 200: '200'})], className='ss-filter ss-filter-wide'),
            html.Div([html.Label('Pie Hábil', style={'fontWeight':'bold'}), dcc.Dropdown(id='rec-pie', options=[{'label': 'Cualquiera', 'value': 'All'}, {'label': 'Derecho', 'value': 'Right'}, {'label': 'Izquierdo', 'value': 'Left'}], value='All')], className='ss-filter'),
        ], className='ss-filters-row'),
        
        html.Details([html.Summary('¿Qué es el encaje heurístico?'),
            html.P('Regla orientativa de priorización, no predicción de éxito ni scoring V2. Se aplica después de los filtros de elegibilidad.'),
            html.Div([html.Div(label,style={'width':width,'background':color,'color':'white','padding':'8px','boxSizing':'border-box'}) for label,width,color in [('50%','50%','#193653'),('30%','30%','#806025'),('20%','20%','#35695f')]],style={'display':'flex','width':'100%'}),
            html.P('50% puntuación final + 30% afinidad con el rol + 20 puntos × factor de edad.'),
            html.P('Factor de edad = limitar (edad máxima seleccionada − edad del jugador) entre 0 y 10, dividido por 10. Se redondea el resultado a un decimal. Cambiar la edad máxima puede cambiar la puntuación.'),
            html.P('Permite ordenar candidatos con una regla transparente; los pesos no han sido calibrados como probabilidades de éxito.')],className='ss-card',open=True),
        dcc.Loading(html.Div(id='rec-content'))
    ])

@callback(
    Output('rec-content', 'children'),
    Input('rec-rol', 'value'), Input('rec-valor', 'value'), Input('rec-age', 'value'),
    Input('rec-altura', 'value'), Input('rec-pie', 'value')
)
def generar_recomendaciones(rol, valor_max, age_max, altura_min, pie):
    if not rol or valor_max is None or age_max is None or altura_min is None: return html.P("Selecciona un rol")
    
    df_fil = df[df['TopRole1'] == rol].copy()
    
    # Presentation eligibility: unknown or nonpositive valuations never certify budget fit.
    from utils.presentation_filters import budget_mask
    if 'valor_mercado_eur' not in df_fil:
        df_fil['valor_mercado_eur'] = pd.NA
    df_fil['valor_mercado_eur'] = pd.to_numeric(df_fil['valor_mercado_eur'], errors='coerce')
    df_fil = df_fil.loc[budget_mask(df_fil['valor_mercado_eur'], valor_max)].copy()
    df_fil['Age'] = df_fil['Age'].apply(parse_age)
    df_fil = df_fil[df_fil['Age'] <= age_max].copy()
    df_fil['altura_cm'] = df_fil['altura_cm'].apply(parse_altura)
    if altura_min > 160:
        df_fil = df_fil[df_fil['altura_cm'] >= altura_min]
    if pie and pie != 'All':
        df_fil = df_fil[df_fil['pie_habil'].astype('string').str.lower().eq(pie.lower()).fillna(False)]
    if df_fil.empty: return html.P("No hay registros con valoración conocida que cumplan estos criterios. Amplía los filtros.", style={'color': '#EF4444', 'marginTop':'2rem'})
    
    for col in ('Final_Score', 'TopRole1_Score'):
        df_fil[col] = pd.to_numeric(df_fil[col], errors='coerce')
    df_fil = df_fil.dropna(subset=['Final_Score', 'TopRole1_Score'])
    if df_fil.empty:
        return html.P('Sin candidatos con puntuaciones disponibles.')
    # Calcular Club Fit Score
    df_fil['Age_Factor'] = (age_max - df_fil['Age']).clip(0, 10) / 10
    df_fil['Club_Fit'] = ((df_fil['Final_Score'] * 0.5) + (df_fil['TopRole1_Score'] * 0.3) + (df_fil['Age_Factor'] * 20)).round(1)
    
    df_fil = df_fil.sort_values('Club_Fit', ascending=False).head(15)
    
    cols = ['Player', 'Age', 'Squad', 'Liga_Nombre', 'altura_cm', 'valor_mercado_eur', 'Final_Score', 'Club_Fit']
    # Formatear
    df_fil['valor_mercado_eur'] = df_fil['valor_mercado_eur'].apply(lambda x: f"{x/1_000_000:.1f} M€" if pd.notna(x) and x>0 else "—")
    df_fil['Liga_Nombre'] = df_fil['Liga_Nombre'].apply(league_emoji)
    df_fil['altura_cm'] = df_fil['altura_cm'].apply(lambda x: f"{x:.0f}" if pd.notna(x) else "—")
    
    return html.Div([
        html.P('Valor de mercado estimado, no precio de transferencia. Se excluyen valores desconocidos, no positivos o superiores al presupuesto. Altura 160 desactiva ese filtro.'),
        html.H3(f"{len(df_fil)} candidatos mostrados · {rol.replace('_', ' ')}", style={'marginTop': '1rem'}),
        html.Div([html.Div([html.Div(str(len(df_fil)), className='value'), html.Div('Candidatos mostrados', className='label')], className='ss-kpi'), html.Div([html.Div(f'{valor_max} M€', className='value'), html.Div('Presupuesto máximo', className='label')], className='ss-kpi'), html.Div([html.Div(str(df_fil.Club_Fit.max()), className='value'), html.Div('Mayor encaje heurístico', className='label')], className='ss-kpi')], className='ss-kpi-grid'),
        html.Div([html.Div([html.H3(str(row['Player'])), html.P(f"{row['Age']} años · {row['Squad']}"), html.Strong(str(row['valor_mercado_eur'])), html.P(f"Encaje heurístico: {row['Club_Fit']}"), dcc.Link('Consultar ficha', href='/ficha?'+urlencode({'player':row['Player']}), className='ss-module-link')], className='ss-card') for _,row in df_fil.head(3).iterrows()], className='ss-module-grid'),
        dash_table.DataTable(
            columns=[{'name': column_label(c), 'id': c} for c in cols],
            data=df_fil[cols].to_dict('records'),
            style_cell={'textAlign': 'left', 'padding': '10px', 'fontFamily': 'Inter, sans-serif'},
            style_header={'backgroundColor': 'var(--primary)', 'color': 'white', 'fontWeight': 'bold'},
            style_data={'backgroundColor': 'var(--bg-card)', 'color': 'var(--text-main)'},
            style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': 'var(--bg-main)'}]
        )
    ], className='ss-card')