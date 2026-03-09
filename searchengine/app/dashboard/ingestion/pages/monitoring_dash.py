import dash
from dash import Dash, html, dcc, callback, Output, Input, State
import plotly.graph_objects as go
import pandas as pd
import time
import random

# Initialize Dash app with external stylesheets
external_stylesheets = [
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap',
    'https://codepen.io/chriddyp/pen/bWLwgP.css',
]
app = Dash(__name__, external_stylesheets=external_stylesheets)

# In-memory state
app_state = {
    "nodes": [],
    "edges": [],
    "metrics": {},
    "logs": [],
    "status": "Idle",
    "progress": 0,
    "ai_suggestions": [],
    "selected_node": None,
}

# Layout
app.layout = html.Div([
    # Main Container
    html.Div(className='container', children=[
        html.H1("SearchIQ Data Ingestion Studio"),

        # Header Section
        html.Div([
            html.Div("Build and manage your data pipeline.", style={'width': '60%', 'display': 'inline-block'}),
            html.Button("Start Pipeline", id='start-pipeline', style={'width': '20%', 'marginRight': '10px'}),
            html.Span(id='status-display', style={'width': '20%'}),
        ], style={'marginBottom': '20px'}),

        # Canvas Section
        html.H4("Pipeline Builder"),
        html.Div([
            # Toolbox
            html.Div([
                html.Div("Toolbox", style={'fontWeight': 'bold', 'marginBottom': '10px'}),
                html.Button("📨 Kafka Source", id='add-kafka', className='toolbox-item'),
                html.Button("🌐 REST API Source", id='add-rest', className='toolbox-item'),
                html.Button("🔄 Field Mapping", id='add-mapping', className='toolbox-item'),
                html.Button("✅ Schema Validator", id='add-validator', className='toolbox-item'),
                html.Button("🔎 Elasticsearch Indexer", id='add-indexer', className='toolbox-item'),
                html.Hr(),
                html.Label("Connect Nodes"),
                dcc.Dropdown(id='source-node', placeholder="Select Source", style={'marginBottom': '10px'}),
                dcc.Dropdown(id='target-node', placeholder="Select Target", style={'marginBottom': '10px'}),
                html.Button("Connect", id='connect-nodes'),
            ], className='toolbox', style={'display': 'inline-block', 'verticalAlign': 'top'}),

            # Canvas (Static Visual Representation)
            html.Div([
                dcc.Graph(id='pipeline-canvas', style={'height': '400px'}),
            ], className='canvas', style={'display': 'inline-block', 'marginLeft': '10px'}),

            # Details Panel
            html.Div([
                dcc.Tabs(id='details-tabs', children=[
                    dcc.Tab(label='Configuration', children=[
                        html.Div(id='config-form'),
                    ]),
                    dcc.Tab(label='Preview', children=[
                        html.Div(id='data-preview'),
                    ]),
                    dcc.Tab(label='Logs', children=[
                        html.Div(id='node-logs', style={'whiteSpace': 'pre-wrap'}),
                    ]),
                ], className='tabs'),
            ], className='details-panel', style={'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '10px'}),
        ], style={'display': 'flex', 'marginBottom': '20px'}),

        # Monitoring Section
        html.H4("Monitoring"),
        html.Div(id='progress-container', style={'marginBottom': '20px'}),
        html.Div(id='graphs-container', style={'display': 'flex', 'flexWrap': 'wrap'}),
        html.Div(id='ai-insights-container', style={'marginTop': '20px'}),

        # Timeline & Diagnostics
        html.H4("Timeline & Diagnostics"),
        html.Div(id='timeline-table', style={'marginBottom': '20px'}),
        html.Div(id='error-diagnostics'),

        # Hidden Store for State
        dcc.Store(id='app-state', data=app_state),

        # Interval for Real-Time Updates
        dcc.Interval(id='interval-component', interval=1000, n_intervals=0),
    ]),
])

# Callbacks
@callback(
    Output('app-state', 'data'),
    [Input('add-kafka', 'n_clicks'),
     Input('add-rest', 'n_clicks'),
     Input('add-mapping', 'n_clicks'),
     Input('add-validator', 'n_clicks'),
     Input('add-indexer', 'n_clicks')],
    State('app-state', 'data')
)
def add_node(kafka_clicks, rest_clicks, mapping_clicks, validator_clicks, indexer_clicks, state):
    ctx = dash.callback_context
    if not ctx.triggered:
        return state

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    node_type = {
        'add-kafka': 'kafka-source',
        'add-rest': 'rest-api-source',
        'add-mapping': 'field-mapping',
        'add-validator': 'schema-validator',
        'add-indexer': 'elasticsearch-indexer',
    }.get(button_id)

    if node_type:
        node_id = f"node-{len(state['nodes']) + 1}"
        node = {
            "id": node_id,
            "type": node_type,
            "label": node_type.replace("-", " ").title(),
            "config": {},
            "status": "Idle",
        }
        state["nodes"].append(node)
        state["metrics"][node_id] = {
            "record_count": 0,
            "throughput": 0,
            "elapsed_time": 0,
            "error_rate": 0,
            "time_series": [],
        }
        state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Added {node['label']}")
    return state

@callback(
    [Output('source-node', 'options'),
     Output('target-node', 'options')],
    Input('app-state', 'data')
)
def update_node_dropdowns(state):
    options = [{'label': node['label'], 'value': node['id']} for node in state['nodes']]
    return options, options

@callback(
    Output('app-state', 'data', allow_duplicate=True),
    Input('connect-nodes', 'n_clicks'),
    [State('source-node', 'value'),
     State('target-node', 'value'),
     State('app-state', 'data')],
    prevent_initial_call=True
)
def connect_nodes(n_clicks, source_id, target_id, state):
    if source_id and target_id and source_id != target_id:
        state["edges"].append({"source": source_id, "target": target_id})
        state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Connected {source_id} to {target_id}")
    return state

@callback(
    Output('pipeline-canvas', 'figure'),
    Input('app-state', 'data'),
    Input('interval-component', 'n_intervals')
)
def update_canvas(state, n):
    nodes = state["nodes"]
    edges = state["edges"]

    # Create node positions (simple linear layout for now)
    node_x = []
    node_y = []
    for i, node in enumerate(nodes):
        node_x.append(i * 150 + 50)
        node_y.append(200)

    # Create edge traces
    edge_x = []
    edge_y = []
    for edge in edges:
        source_idx = next(i for i, node in enumerate(nodes) if node["id"] == edge["source"])
        target_idx = next(i for i, node in enumerate(nodes) if node["id"] == edge["target"])
        edge_x.extend([node_x[source_idx], node_x[target_idx], None])
        edge_y.extend([node_y[source_idx], node_y[target_idx], None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1.5, color='#94a3b8'),
        mode='lines',
        hoverinfo='none',
    )

    # Create node traces
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(size=40, color='#ffffff', line=dict(width=1, color='#e2e8f0')),
        text=[node["label"] for node in nodes],
        textposition='middle center',
        hoverinfo='text',
        customdata=[node["id"] for node in nodes],
    )

    fig = go.Figure(data=[edge_trace, node_trace],
                    layout=go.Layout(
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=0, l=0, r=0, t=0),
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        height=400,
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                    ))
    return fig

@callback(
    Output('app-state', 'data', allow_duplicate=True),
    Input('pipeline-canvas', 'clickData'),
    State('app-state', 'data'),
    prevent_initial_call=True
)
def select_node(click_data, state):
    if click_data and 'points' in click_data and click_data['points']:
        node_id = click_data['points'][0]['customdata']
        state["selected_node"] = node_id
    return state

@callback(
    Output('config-form', 'children'),
    Input('app-state', 'data')
)
def update_config_form(state):
    selected_node = state["selected_node"]
    if not selected_node:
        return html.P("Select a node to configure.")

    node = next((n for n in state["nodes"] if n["id"] == selected_node), None)
    if not node:
        return html.P("Node not found.")

    if node["type"] == "kafka-source":
        return html.Div([
            dcc.Input(id='kafka-topic', placeholder='Kafka Topic', value=node["config"].get("topic", "my-topic")),
            dcc.Input(id='kafka-broker', placeholder='Broker URL', value=node["config"].get("broker", "localhost:9092")),
            html.Button("Save", id='save-config'),
            html.Div(id='config-status'),
        ])
    return html.P("Configuration not available for this node.")

@callback(
    Output('config-status', 'children'),
    Input('save-config', 'n_clicks'),
    [State('kafka-topic', 'value'),
     State('kafka-broker', 'value'),
     State('app-state', 'data')],
    prevent_initial_call=True
)
def save_config(n_clicks, topic, broker, state):
    selected_node = state["selected_node"]
    node = next((n for n in state["nodes"] if n["id"] == selected_node), None)
    if node and node["type"] == "kafka-source":
        node["config"] = {"topic": topic, "broker": broker}
        state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Configured {node['label']}: Topic={topic}")
    return "Configuration saved!"

@callback(
    Output('data-preview', 'children'),
    Input('app-state', 'data')
)
def update_data_preview(state):
    selected_node = state["selected_node"]
    if not selected_node:
        return html.P("Select a node to preview data.")

    # Simulated data preview
    data = [[1, "Alice", 30], [2, "Bob", 25]]
    df = pd.DataFrame(data, columns=["ID", "Name", "Age"])
    return html.Table([
        html.Thead(html.Tr([html.Th(col) for col in df.columns])),
        html.Tbody([html.Tr([html.Td(df.iloc[i][col]) for col in df.columns]) for i in range(len(df))])
    ])

@callback(
    Output('node-logs', 'children'),
    Input('app-state', 'data')
)
def update_node_logs(state):
    return "\n".join(state["logs"])

@callback(
    Output('app-state', 'data', allow_duplicate=True),
    Input('start-pipeline', 'n_clicks'),
    State('app-state', 'data'),
    prevent_initial_call=True
)
def start_pipeline(n_clicks, state):
    if not state["nodes"]:
        state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Error: No nodes in the pipeline.")
        return state

    start_time = time.time()
    state["status"] = "Running"
    state["progress"] = 0
    state["logs"].append(f"[{time.strftime('%H:%M:%S')}] Pipeline Started")

    total_records = len(state["nodes"]) * 1000
    processed_records = 0

    for node in state["nodes"]:
        node_id = node["id"]
        node["status"] = "Running"
        phase_start = time.time()

        # Simulate processing
        time.sleep(1)
        records_per_phase = 1000
        processed_records += records_per_phase
        error_rate = random.uniform(0, 5)

        # Update metrics
        state["metrics"][node_id]["record_count"] += records_per_phase
        state["metrics"][node_id]["throughput"] = records_per_phase
        phase_duration = int(time.time() - phase_start)
        state["metrics"][node_id]["elapsed_time"] = phase_duration
        state["metrics"][node_id]["error_rate"] = error_rate
        state["metrics"][node_id]["time_series"].append({
            "Time": time.strftime('%H:%M:%S'),
            "Records": state["metrics"][node_id]["record_count"],
            "ErrorRate": error_rate,
        })

        node["status"] = "Completed"
        state["logs"].append(
            f"[{time.strftime('%H:%M:%S')}] {node['label']} Processed (Duration: {phase_duration}s)"
        )

        # AI Suggestions
        if error_rate > 3:
            state["ai_suggestions"].append(
                f"⚠️ High error rate ({error_rate:.1f}%) in {node['label']}. Check data quality or configuration."
            )
        state["progress"] = (processed_records / total_records) * 100

    total_duration = int(time.time() - start_time)
    state["status"] = "Completed"
    state["logs"].append(
        f"[{time.strftime('%H:%M:%S')}] Pipeline Completed (Total Duration: {total_duration}s)"
    )
    state["ai_suggestions"].append(f"✅ Pipeline completed in {total_duration}s.")
    return state

@callback(
    Output('status-display', 'children'),
    Input('app-state', 'data')
)
def update_status(state):
    status = state["status"]
    status_class = {
        "Running": "status-running",
        "Completed": "status-success",
        "Failed": "status-failure",
        "Idle": "status-failure"
    }.get(status, "status-failure")
    return html.Span([
        html.Span(className=f'status-indicator {status_class}'),
        status
    ])

@callback(
    [Output('progress-container', 'children'),
     Output('graphs-container', 'children'),
     Output('ai-insights-container', 'children')],
    Input('interval-component', 'n_intervals'),
    State('app-state', 'data')
)
def update_monitoring(n, state):
    nodes = state["nodes"]
    progress = state["progress"]
    ai_suggestions = state["ai_suggestions"][-5:]

    # Progress Bar
    progress_bar = html.Div([
        html.Label(f"Overall Progress: {progress:.1f}%"),
        html.Progress(value=progress, max=100, style={'width': '100%'}),
        html.Div([
            html.Span(f"{node['label']}: {100 if node['status'] == 'Completed' else 0}%", style={'marginRight': '20px'})
            for node in nodes
        ], style={'marginTop': '10px'})
    ])

    # Graphs
    graphs = []
    for node in state["nodes"]:
        node_id = node["id"]
        df = pd.DataFrame(state["metrics"].get(node_id, {}).get("time_series", []))
        if not df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["Time"], y=df["Records"], mode='lines', name='Records', line=dict(color='#1e293b')))
            fig.add_trace(go.Scatter(x=df["Time"], y=df["ErrorRate"], mode='lines', name='Error Rate', line=dict(color='#ef4444')))
            fig.update_layout(title=f"{node['label']} Metrics", height=200, margin={'l': 20, 'r': 20, 't': 30, 'b': 20})
            graphs.append(dcc.Graph(figure=fig, style={'width': '30%', 'margin': '5px'}))

    # AI Insights
    insights = html.Div([
        html.H5("AI Insights"),
        *[html.P(suggestion, style={'fontSize': '13px'}) for suggestion in ai_suggestions]
    ])

    return progress_bar, graphs, insights

@callback(
    Output('timeline-table', 'children'),
    Input('app-state', 'data')
)
def update_timeline(state):
    logs = state["logs"]
    rows = [
        html.Tr([html.Td(log.split('] ')[0][1:]), html.Td(log.split('] ')[1])])
        for log in reversed(logs)
    ]
    return html.Table([
        html.Thead(html.Tr([html.Th("Timestamp"), html.Th("Event")])),
        html.Tbody(rows)
    ], className='timeline-table')

@callback(
    Output('error-diagnostics', 'children'),
    Input('app-state', 'data')
)
def update_errors(state):
    errors = [log for log in state["logs"] if "Error" in log]
    return html.Div([html.P(error) for error in errors]) if errors else html.P("No errors detected.")

if __name__ == '__main__':
    app.run(debug=True, port=8050)