from flask import Flask
from dash import Dash
try:
    from dash import dcc
    from dash import html
except ImportError:
    import dash_core_components as dcc
    import dash_html_components as html
import plotly.express as px
from utils.youtube_analytics import YouTubeAnalytics
from utils.logger import Logger

# Flask app setup
flask_app = Flask(__name__)

# Dash app setup
app = Dash(__name__, server=flask_app, url_base_pathname='/dashboard/')

app.layout = html.Div(children=[
    html.H1(children='Analytics Dashboard'),
html.Div(children='''
        Welcome to the ANDY-Agent Analytics Dashboard.
    '''),

    # Example plotly usage
    dcc.Graph(
        id='example-graph',
        figure=px.bar(x=['A', 'B', 'C'], y=[4, 1, 2], title='Channel Performance')
    ),

    # YouTube Analytics Container
    html.Div(id='youtube-analytics'),
])

if __name__ == '__main__':
    # Example usage
    logger = Logger('YouTubeAnalyticsLogger')
    yt_analytics = YouTubeAnalytics(logger)
    channel_stats = yt_analytics.get_channel_statistics()
    video_performance = yt_analytics.get_video_performance()
    audience_insights = yt_analytics.get_audience_insights()

    print('Channel Stats:', channel_stats)
    print('Video Performance:', video_performance)
    print('Audience Insights:', audience_insights)

    app.run_server(debug=True)
