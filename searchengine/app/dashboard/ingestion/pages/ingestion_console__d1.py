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
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Santoshi&display=swap');

        html, body, [class*="css"] {
            font-family: 'Santoshi', sans-serif;
            background-color: #1c2526;
            color: #d9d9d9;
        }
        .config-drawer {
            background-color: rgba(42, 47, 49, 0.9);
            padding: 20px;
            border-left: 2px solid #ff4d4f;
            height: 100%;
            box-shadow: 0 0 15px rgba(255, 77, 79, 0.3);
        }
        .status-section {
            background-color: rgba(42, 47, 49, 0.9);
            padding: 15px;
            border-top: 2px solid #595959;
            margin-top: 10px;
            box-shadow: 0 0 10px rgba(89, 89, 89, 0.2);
        }
        .pulse-loader {
            width: 20px;
            height: 20px;
            background-color: #ff4d4f;
            border-radius: 50%;
            display: inline-block;
            animation: pulse 1.5s infinite ease-in-out;
        }
        @keyframes pulse {
            0% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.5); opacity: 0.5; }
            100% { transform: scale(1); opacity: 1; }
        }
        .graphviz-container {
            background: url('https://www.transparenttextures.com/patterns/stardust.png'), #1c2526;
            padding: 20px;
            border: 1px solid #595959;
            border-radius: 10px;
        }
        </style>
    """, unsafe_allow_html=True)

    if "ingestion_state" not in st.session_state:
        st.session_state.ingestion_state = {"logs": [], "status": "Idle", "preview_data": None, "schema": None}
    if "selected_node" not in st.session_state:
        st.session_state.selected_node = None

    def create_flow_diagram(selected_node_id: Optional[str] = None) -> graphviz.Digraph:
        dot = graphviz.Digraph(format='svg', graph_attr={'bgcolor': 'transparent', 'rankdir': 'LR'})
        nodes = [
            {"id": "source", "label": "Source", "color": "#ff4d4f"},
            {"id": "transform", "label": "Transformation", "color": "#595959"},
            {"id": "validate", "label": "Validation", "color": "#595959"},
            {"id": "index", "label": "Indexing", "color": "#ff4d4f"}
        ]

        for node in nodes:
            node_id = node["id"]
            label = node["label"]
            color = node["color"]
            style = f"filled, setlinewidth(4)" if node_id == selected_node_id else "filled"
            dot.node(
                node_id,
                label,
                shape="circle",
                style=style,
                fillcolor=color,
                fontcolor="white",
                fontsize="12",
                color="white" if node_id == selected_node_id else color
            )

        edges = [
            ("source", "transform"),
            ("transform", "validate"),
            ("validate", "index")
        ]
        for src, dst in edges:
            dot.edge(src, dst, color="#ff4d4f", penwidth="2")

        return dot

    st.header("Data Ingestion Console")
    st.write("Configure and monitor your data ingestion pipelines for SearchIQ with a futuristic interface.")

    canvas_col, config_col = st.columns([3, 1])

    with canvas_col:
        st.subheader("Data Flow Canvas")
        node_selection = st.selectbox(
            "Select a node to configure",
            ["None", "Source", "Transformation", "Validation", "Indexing"],
            index=0
        )
        selected_node_id = None if node_selection == "None" else node_selection.lower()
        st.session_state.selected_node = (
            {"id": selected_node_id, "data": {"label": node_selection}}
            if selected_node_id
            else None
        )

        dot = create_flow_diagram(selected_node_id)
        with st.container():
            st.markdown('<div class="graphviz-container">', unsafe_allow_html=True)
            st.graphviz_chart(dot)
            st.markdown('</div>', unsafe_allow_html=True)

    with config_col:
        st.subheader("Config Panel")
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

    st.subheader("Status & Validation")
    with st.container():
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            st.write("**Ingestion Status**")
            status = st.session_state.ingestion_state["status"]
            st.write(f"{status} {'<span class=pulse-loader></span>' if status == 'Running' else ''}",
                     unsafe_allow_html=True)
            if st.button("Start Ingestion"):
                st.session_state.ingestion_state["status"] = "Running"
                result = call_api("api/v1/ingestion/start", method="POST")
                if result:
                    st.session_state.ingestion_state["logs"].append("Ingestion started.")
                    for i in range(3):
                        time.sleep(1)
                        st.session_state.ingestion_state["logs"].append(f"Processing batch {i + 1}...")
                    st.session_state.ingestion_state["status"] = "Completed"
                    st.session_state.ingestion_state["preview_data"] = pd.DataFrame({
                        "id": [1, 2, 3],
                        "name": ["Product A", "Product B", "Product C"]
                    })
                    st.session_state.ingestion_state["schema"] = {"id": "int", "name": "string"}
                    st.rerun()
            if st.button("Retry Ingestion"):
                st.session_state.ingestion_state["logs"].append("Retrying ingestion...")
                st.session_state.ingestion_state["status"] = "Running"
                st.rerun()
        with col2:
            st.write("**Data Preview**")
            if st.session_state.ingestion_state["preview_data"] is not None:
                st.dataframe(st.session_state.ingestion_state["preview_data"])
            else:
                st.write("No data preview available.")
        with col3:
            st.write("**Schema Guesser**")
            if st.session_state.ingestion_state["schema"] is not None:
                st.json(st.session_state.ingestion_state["schema"])
            else:
                st.write("No schema detected.")
        st.write("**Error Console**")
        for log in st.session_state.ingestion_state["logs"]:
            st.write(log)


# Main app
if __name__ == "__main__":
    st.set_page_config(page_title="SearchIQ - Data Ingestion Console", layout="wide")
    render_ingestion_page()
