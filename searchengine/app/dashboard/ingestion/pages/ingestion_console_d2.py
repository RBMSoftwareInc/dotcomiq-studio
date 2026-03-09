import json
import time
from typing import Optional

import graphviz
import pandas as pd
import streamlit as st
import requests


# Utility function for API calls
def call_api(endpoint, method="GET", data=None):
    base_url = "http://localhost:5001/"
    url = base_url + endpoint
    try:
        if method == "POST":
            response = requests.post(url, json=data)
        else:
            response = requests.get(url, params=data)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"API call failed: {e}")
        return None


def render_ingestion_page():
    # Inject custom CSS and JavaScript for the Cybernetic Flow Forge design
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Orbitron', sans-serif;
            background: url('https://www.transparenttextures.com/patterns/stardust.png'), #0a0f1a;
            color: #00ffea;
            overflow: hidden;
        }
        .cybernetic-container {
            position: relative;
            height: 100vh;
            padding: 20px;
            background: linear-gradient(145deg, rgba(10, 15, 26, 0.9), rgba(20, 30, 50, 0.7));
            border: 1px solid #ff00ff;
            border-radius: 15px;
            box-shadow: 0 0 20px rgba(255, 0, 255, 0.3);
        }
        .flow-canvas {
            height: 400px;
            background: transparent;
            border: 2px solid #00ffea;
            border-radius: 10px;
            box-shadow: inset 0 0 10px rgba(0, 255, 234, 0.5);
        }
        .holographic-panel {
            background: rgba(0, 0, 0, 0.8);
            border: 2px solid #ff00ff;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 0 15px rgba(255, 0, 255, 0.5);
            animation: hologram-flicker 3s infinite;
        }
        @keyframes hologram-flicker {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.95; }
        }
        .metric-gauge {
            display: inline-block;
            padding: 10px;
            margin: 5px;
            background: rgba(0, 255, 234, 0.1);
            border: 1px solid #00ffea;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0, 255, 234, 0.3);
            transition: transform 0.3s ease;
        }
        .metric-gauge:hover {
            transform: scale(1.05);
        }
        .timeline-container {
            background: rgba(0, 0, 0, 0.7);
            padding: 10px;
            border: 1px solid #00ffea;
            border-radius: 5px;
            margin-top: 10px;
            height: 100px;
            overflow-y: auto;
        }
        .timeline-event {
            color: #ff00ff;
            font-size: 12px;
            margin: 5px 0;
        }
        .pulse-loader {
            width: 15px;
            height: 15px;
            background-color: #ff00ff;
            border-radius: 50%;
            display: inline-block;
            animation: pulse 1.5s infinite ease-in-out;
            margin-left: 5px;
        }
        @keyframes pulse {
            0% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.5); opacity: 0.5; }
            100% { transform: scale(1); opacity: 1; }
        }
        .stButton > button {
            background: linear-gradient(45deg, #ff00ff, #00ffea);
            color: #0a0f1a;
            border: none;
            border-radius: 5px;
            padding: 10px 20px;
            font-weight: bold;
            transition: all 0.3s ease;
            box-shadow: 0 0 10px rgba(255, 0, 255, 0.5);
        }
        .stButton > button:hover {
            transform: scale(1.05);
            box-shadow: 0 0 15px rgba(0, 255, 234, 0.7);
        }
        </style>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.0/standalone/umd/vis-network.min.js"></script>
        <script>
        function initializeFlowCanvas() {
            const nodes = new vis.DataSet([
                { id: 'source', label: 'Source', color: { background: '#ff00ff', border: '#00ffea' }, shape: 'hexagon', font: { color: '#0a0f1a' } },
                { id: 'transform', label: 'Transformation', color: { background: '#00ffea', border: '#ff00ff' }, shape: 'hexagon', font: { color: '#0a0f1a' } },
                { id: 'validate', label: 'Validation', color: { background: '#00ffea', border: '#ff00ff' }, shape: 'hexagon', font: { color: '#0a0f1a' } },
                { id: 'index', label: 'Indexing', color: { background: '#ff00ff', border: '#00ffea' }, shape: 'hexagon', font: { color: '#0a0f1a' } }
            ]);
            const edges = new vis.DataSet([
                { from: 'source', to: 'transform', color: '#00ffea', width: 3, smooth: { type: 'dynamic' }, physics: true },
                { from: 'transform', to: 'validate', color: '#00ffea', width: 3, smooth: { type: 'dynamic' }, physics: true },
                { from: 'validate', to: 'index', color: '#00ffea', width: 3, smooth: { type: 'dynamic' }, physics: true }
            ]);
            const container = document.getElementById('flow-canvas');
            const data = { nodes: nodes, edges: edges };
            const options = {
                nodes: { shadow: true, borderWidth: 2 },
                edges: { arrows: { to: { enabled: true, scaleFactor: 1 } }, shadow: true },
                physics: { enabled: true },
                interaction: { dragNodes: true, dragView: true, zoomView: true },
                layout: { hierarchical: { enabled: false } }
            };
            const network = new vis.Network(container, data, options);

            // Animate data flow
            setInterval(() => {
                edges.forEach(edge => {
                    edge.update({ dashes: [5, 5] });
                });
            }, 500);

            // Play sound on node click
            network.on('click', function(params) {
                if (params.nodes.length > 0) {
                    const audio = new Audio('https://www.soundjay.com/buttons/beep-01a.mp3');
                    audio.play();
                    const nodeId = params.nodes[0];
                    Streamlit.setComponentValue(nodeId);
                }
            });

            return network;
        }

        function animateMetrics() {
            const gauges = document.querySelectorAll('.metric-gauge');
            gauges.forEach(gauge => {
                setInterval(() => {
                    const valueSpan = gauge.querySelector('.metric-value');
                    let currentValue = parseInt(valueSpan.innerText) || 0;
                    currentValue += Math.floor(Math.random() * 10);
                    valueSpan.innerText = currentValue;
                }, 2000);
            });
        }

        // Initialize on page load
        document.addEventListener('DOMContentLoaded', function() {
            initializeFlowCanvas();
            animateMetrics();
        });
        </script>
    """, unsafe_allow_html=True)

    # Initialize session state
    if "ingestion_state" not in st.session_state:
        st.session_state.ingestion_state = {
            "logs": [],
            "status": "Idle",
            "preview_data": None,
            "schema": None,
            "metrics": {
                "record_count": 0,
                "elapsed_time": 0,
                "throughput": 0,
                "error_rate": 0,
                "latency": 0
            },
            "timeline": []
        }
    if "selected_node" not in st.session_state:
        st.session_state.selected_node = None

    # Main container
    st.markdown('<div class="cybernetic-container">', unsafe_allow_html=True)
    st.header("Cybernetic Flow Forge", help="Orchestrate your data pipelines with a futuristic interface.")

    # Layout: Canvas, Config Panel, Metrics, Status
    canvas_col, config_col = st.columns([3, 1])

    with canvas_col:
        st.subheader("Flow Forge Canvas")
        # Vis.js canvas for 3D-like visualization
        st.markdown('<div id="flow-canvas" class="flow-canvas"></div>', unsafe_allow_html=True)

        # Capture node selection from JavaScript
        selected_node_id = st.session_state.get('selected_node_id', None)
        if selected_node_id:
            st.session_state.selected_node = (
                {"id": selected_node_id, "data": {"label": selected_node_id.capitalize()}}
                if selected_node_id
                else None
            )

        # Metrics HUD
        st.subheader("Metrics HUD")
        metrics = st.session_state.ingestion_state["metrics"]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
                <div class="metric-gauge">
                    <strong>Records Processed:</strong><br>
                    <span class="metric-value">{metrics['record_count']}</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
                <div class="metric-gauge">
                    <strong>Throughput (rec/s):</strong><br>
                    <span class="metric-value">{metrics['throughput']}</span>
                </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
                <div class="metric-gauge">
                    <strong>Elapsed Time (s):</strong><br>
                    <span class="metric-value">{metrics['elapsed_time']}</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
                <div class="metric-gauge">
                    <strong>Error Rate (%):</strong><br>
                    <span class="metric-value">{metrics['error_rate']}</span>
                </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
                <div class="metric-gauge">
                    <strong>Latency (ms):</strong><br>
                    <span class="metric-value">{metrics['latency']}</span>
                </div>
            """, unsafe_allow_html=True)

    with config_col:
        st.subheader("Holographic Control Panel")
        st.markdown('<div class="holographic-panel">', unsafe_allow_html=True)
        with st.expander("Configure Selected Node", expanded=True):
            if st.session_state.selected_node:
                node = st.session_state.selected_node
                st.write(f"Configuring: {node['data']['label']}")
                if node["id"] == "source":
                    source_type = st.selectbox("Source Type", [
                        "REST API (JSON/XML)",
                        "SOAP/WSDL (Legacy)",
                        "Cloud File (AWS S3, GCS, Azure)",
                        "Flat File (CSV/JSON/XML/TSV)",
                        "Database (Postgres, MySQL, MongoDB)",
                        "Stream (Kafka, RabbitMQ)",
                        "PIM / External System"
                    ])
                    if source_type in ["REST API (JSON/XML)", "SOAP/WSDL (Legacy)"]:
                        endpoint_url = st.text_input("Endpoint URL", placeholder="https://api.example.com/data")
                        auth_method = st.selectbox("Authentication Method",
                                                   ["None", "API Key", "Basic Auth", "OAuth 2.0"])
                        headers = st.text_area("Headers (JSON)", placeholder='{"Authorization": "Bearer ..."}')
                    elif source_type == "Cloud File (AWS S3, GCS, Azure)":
                        cloud_provider = st.selectbox("Cloud Provider",
                                                      ["AWS S3", "Google Cloud Storage", "Azure Blob"])
                        file_path = st.text_input("File Path or Bucket URI",
                                                  placeholder="s3://mybucket/catalog/products.json")
                        access_key = st.text_input("Access Key", type="password")
                        secret_key = st.text_input("Secret Key", type="password")
                    elif source_type == "Flat File (CSV/JSON/XML/TSV)":
                        uploaded_file = st.file_uploader("Upload your file", type=["csv", "json", "xml", "tsv"])
                        file_format = st.selectbox("File Format", ["CSV", "JSON", "XML", "TSV"])
                        delimiter = st.text_input("Delimiter", value="," if file_format == "CSV" else "")
                    elif source_type == "Database (Postgres, MySQL, MongoDB)":
                        db_type = st.selectbox("Database Type", ["PostgreSQL", "MySQL", "MongoDB"])
                        db_host = st.text_input("DB Host")
                        db_port = st.text_input("Port", value="5432" if db_type == "PostgreSQL" else "3306")
                        db_name = st.text_input("Database Name")
                        db_user = st.text_input("Username")
                        db_password = st.text_input("Password", type="password")
                        query_or_table = st.text_area("SQL Query or Table Name",
                                                      placeholder="SELECT * FROM products")
                    elif source_type == "Stream (Kafka, RabbitMQ)":
                        stream_type = st.selectbox("Stream Type", ["Kafka", "RabbitMQ"])
                        topic_or_queue = st.text_input("Topic / Queue Name")
                        broker_url = st.text_input("Broker URL", placeholder="kafka://localhost:9092")
                    elif source_type == "PIM / External System":
                        st.info(
                            "Please contact your PIM provider for data export format. SearchIQ accepts standard JSON, XML, CSV.")
                        pim_system = st.text_input("System Name (e.g., Akeneo, Informatica)")
                        pim_method = st.selectbox("Integration Method", ["File Export", "API", "Database Access"])
                    sync_freq = st.selectbox("Sync Frequency", ["Real-time", "Hourly", "Daily", "Manual"])
                    if st.button("Save Configuration"):
                        config_data = {
                            "node_id": node["id"],
                            "source_type": source_type,
                            "sync_freq": sync_freq
                        }
                        result = call_api("api/v1/ingestion/config", method="POST", data=config_data)
                        if result:
                            st.success("Configuration saved successfully!")
                            st.session_state.ingestion_state["timeline"].append(
                                f"[{time.strftime('%H:%M:%S')}] Source Configured: {source_type}"
                            )
                elif node["id"] == "transform":
                    st.write("Transformation Settings")
                    field_mapping = st.text_area("Field Mapping (JSON)",
                                                 placeholder='{"source_field": "searchiq_field"}')
                    cleaning_rules = st.text_area("Cleaning Rules (JSON)", placeholder='{"field": "rule"}')
                    if st.button("Save Transformation"):
                        transform_data = {
                            "node_id": node["id"],
                            "field_mapping": json.loads(field_mapping) if field_mapping else {},
                            "cleaning_rules": json.loads(cleaning_rules) if cleaning_rules else {}
                        }
                        result = call_api("api/v1/ingestion/transform", method="POST", data=transform_data)
                        if result:
                            st.success("Transformation saved successfully!")
                            st.session_state.ingestion_state["timeline"].append(
                                f"[{time.strftime('%H:%M:%S')}] Transformation Configured"
                            )
                elif node["id"] == "validate":
                    st.write("Validation Settings")
                    schema_enforce = st.toggle("Enforce Schema", value=True)
                    type_checks = st.multiselect("Type Checks", ["String", "Number", "Date", "Boolean"])
                    if st.button("Save Validation"):
                        validate_data = {
                            "node_id": node["id"],
                            "schema_enforce": schema_enforce,
                            "type_checks": type_checks
                        }
                        result = call_api("api/v1/ingestion/validate", method="POST", data=validate_data)
                        if result:
                            st.success("Validation saved successfully!")
                            st.session_state.ingestion_state["timeline"].append(
                                f"[{time.strftime('%H:%M:%S')}] Validation Configured"
                            )
                elif node["id"] == "index":
                    st.write("Indexing Settings")
                    index_name = st.text_input("Index Name", value="searchiq_index")
                    batch_size = st.number_input("Batch Size", min_value=1, value=1000)
                    if st.button("Save Indexing"):
                        index_data = {
                            "node_id": node["id"],
                            "index_name": index_name,
                            "batch_size": batch_size
                        }
                        result = call_api("api/v1/ingestion/index", method="POST", data=index_data)
                        if result:
                            st.success("Indexing settings saved successfully!")
                            st.session_state.ingestion_state["timeline"].append(
                                f"[{time.strftime('%H:%M:%S')}] Indexing Configured: {index_name}"
                            )
        st.markdown('</div>', unsafe_allow_html=True)

    # Status & Validation Section
    st.subheader("System Status & Diagnostics")
    with st.container():
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            st.write("**Forge Status**")
            status = st.session_state.ingestion_state["status"]
            st.write(f"{status} {'<span class=pulse-loader></span>' if status == 'Running' else ''}",
                     unsafe_allow_html=True)
            if st.button("Initiate Data Flow"):
                start_time = time.time()
                st.session_state.ingestion_state["status"] = "Running"
                st.session_state.ingestion_state["timeline"].append(
                    f"[{time.strftime('%H:%M:%S')}] Data Flow Initiated"
                )
                result = call_api("api/v1/ingestion/start", method="POST")
                if result:
                    st.session_state.ingestion_state["logs"].append("Data flow started.")
                    for i in range(3):
                        time.sleep(1)
                        st.session_state.ingestion_state["logs"].append(f"Processing batch {i + 1}...")
                        st.session_state.ingestion_state["metrics"]["record_count"] += 1000
                        st.session_state.ingestion_state["metrics"]["throughput"] = 1000
                        st.session_state.ingestion_state["metrics"]["elapsed_time"] = int(time.time() - start_time)
                        st.session_state.ingestion_state["metrics"]["latency"] = 50 + i * 10
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] Batch {i + 1} Processed"
                        )
                    st.session_state.ingestion_state["status"] = "Completed"
                    st.session_state.ingestion_state["metrics"]["elapsed_time"] = int(time.time() - start_time)
                    st.session_state.ingestion_state["preview_data"] = pd.DataFrame({
                        "id": [1, 2, 3],
                        "name": ["Product A", "Product B", "Product C"]
                    })
                    st.session_state.ingestion_state["schema"] = {"id": "int", "name": "string"}
                    st.session_state.ingestion_state["timeline"].append(
                        f"[{time.strftime('%H:%M:%S')}] Data Flow Completed"
                    )
                    st.rerun()
            if st.button("Retry Data Flow"):
                st.session_state.ingestion_state["logs"].append("Retrying data flow...")
                st.session_state.ingestion_state["status"] = "Running"
                st.session_state.ingestion_state["timeline"].append(
                    f"[{time.strftime('%H:%M:%S')}] Retry Initiated"
                )
                st.rerun()
        with col2:
            st.write("**Data Preview**")
            if st.session_state.ingestion_state["preview_data"] is not None:
                st.dataframe(st.session_state.ingestion_state["preview_data"])
            else:
                st.write("No data preview available.")
        with col3:
            st.write("**Schema Analysis**")
            if st.session_state.ingestion_state["schema"] is not None:
                st.json(st.session_state.ingestion_state["schema"])
            else:
                st.write("No schema detected.")

        # Timeline and Logs
        st.write("**Flow Timeline**")
        st.markdown('<div class="timeline-container">', unsafe_allow_html=True)
        for event in reversed(st.session_state.ingestion_state["timeline"]):
            st.markdown(f'<div class="timeline-event">{event}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.write("**Error Diagnostics**")
        for log in st.session_state.ingestion_state["logs"]:
            st.write(log)

    st.markdown('</div>', unsafe_allow_html=True)


# Main app
if __name__ == "__main__":
    st.set_page_config(page_title="SearchIQ - Cybernetic Flow Forge", layout="wide")
    render_ingestion_page()
