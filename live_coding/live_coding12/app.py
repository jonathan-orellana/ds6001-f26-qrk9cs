import numpy as np
import pandas as pd
import requests
import json
import plotly.express as px
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc

vacounties = pd.read_csv('vacounties.csv')
vacounties['income_over_costofliving'] = vacounties['Average Annual Pay']/vacounties['Cost of living']
vacounties = vacounties.apply(lambda x: x.round(2) if x.dtype == 'float64' else x)
vacounties['city'] = vacounties['FIPS'] > 51500
vacounties['city'] = vacounties['city'].replace({True: 'Cities', False: 'Counties'})
url = 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json'
r = requests.get(url)
geojson = r.json()

external_stylesheets = [dbc.themes.BOOTSTRAP]

# Initialize the dashboard
app = dash.Dash(__name__, external_stylesheets=external_stylesheets)

# Put stuff on it
app.layout = html.Div(
    [
        html.H1('Virginia County and City Data Dashboard'),
        dcc.Tabs(
            [
                dcc.Tab(label = 'Information about one city/county', children = [
                    dcc.Dropdown(id = 'location',
                                 options = sorted(vacounties['Jurisdiction']),
                                 value = 'Goochland County'),
                    dcc.Graph(id='location_map')
                ]),
                dcc.Tab(label = 'Geographic Data', children = [
                    dcc.Dropdown(id='features',
                                 options = vacounties.drop(['FIPS', 'Jurisdiction'], axis=1).columns,
                                 value = 'Total Population'),
                    dcc.Graph(id='feature_map')
                ]),
                dcc.Tab(label = 'Cities vs. Counties', children = [
                    dcc.Dropdown(id='features_box',
                                 options = vacounties.drop(['FIPS', 'Jurisdiction'], axis=1).columns,
                                 value = 'Total Population'),
                    dcc.Graph(id='city_box')
                ]),
                dcc.Tab(label = 'Scatterplots', children = [
                    html.P('Select a variable for the x-axis'),
                    dcc.Dropdown(id='features_x',
                                 options = vacounties.drop(['FIPS', 'Jurisdiction'], axis=1).columns,
                                 value = 'Total Population'),
                    html.P('Select a variable for the y-axis'),
                    dcc.Dropdown(id='features_y',
                                 options = vacounties.drop(['FIPS', 'Jurisdiction'], axis=1).columns,
                                 value = 'Cost of living'),
                    dcc.Graph(id='scatterplot')
                ])
            ]
        )
    ]
)

# Callbacks
@app.callback([Output(component_id='location_map', component_property='figure')],
              [Input(component_id='location', component_property='value')])
def map_place(loc):
    vacounties['location'] = vacounties['Jurisdiction'] == loc
    fig = px.choropleth(vacounties,
                        geojson = geojson,
                        scope = 'usa',
                        locations = 'FIPS',
                        color = 'location',
                        hover_name = 'Jurisdiction',
                        color_continuous_scale = 'reds')
    fig.update_geos(fitbounds='locations')
    fig.update_layout(showlegend=False)
    return [fig]


@app.callback([Output(component_id='feature_map', component_property='figure')],
              [Input(component_id='features', component_property='value')])
def feature_map(col):
    fig = px.choropleth(vacounties,
                        geojson = geojson,
                        scope = 'usa',
                        locations = 'FIPS',
                        color = col,
                        hover_name = 'Jurisdiction',
                        color_continuous_scale = 'reds',
                        hover_data = ['Average Annual Pay', 'Cost of living'])
    fig.update_geos(fitbounds = 'locations')
    return [fig]


@app.callback([Output(component_id='city_box', component_property='figure')],
              [Input(component_id='features_box', component_property='value')])
def boxplot(col):
    fig = px.box(vacounties,
                 x = col,
                 y = 'city',
                 color = 'city',
                 hover_name = 'Jurisdiction')
    fig.update_layout(showlegend=False)
    fig.update_yaxes(title = '')
    return [fig]


@app.callback([Output(component_id='scatterplot', component_property='figure')],
              [Input(component_id='features_x', component_property='value'),
               Input(component_id='features_y', component_property='value')])
def scatterplot(col1, col2):
    fig = px.scatter(vacounties,
                     x = col1,
                     y = col2,
                     color = 'city',
                     size = 'Total Population',
                     hover_name = 'Jurisdiction',
                     trendline = 'ols')
    return [fig]


# Run it
if __name__=='__main__':
    app.run(debug=True, port=8050, host='0.0.0.0')
