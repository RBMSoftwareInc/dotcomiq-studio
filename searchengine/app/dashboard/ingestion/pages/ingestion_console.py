import json
import time
from typing import Optional, Dict, List

import pandas as pd
import streamlit as st
import requests
import numpy as np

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
    # Inject custom CSS and JavaScript for the Precision Data Flow Studio design
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            background: #f5f7fa;
            color: #1e293b;
        }
        .studio-container {
            padding: 24px;
            background: #ffffff;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
            margin: 16px 0;
        }
        .canvas-section {
            display: flex;
            flex-direction: row;
            margin-bottom: 24px;
            background: #fafafa;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            padding: 12px;
        }
        .toolbox {
            width: 60px;
            background: #ffffff;
            padding: 12px;
            border-right: 1px solid #e2e8f0;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 12px;
        }
        .toolbox-item {
            width: 36px;
            height: 36px;
            background: #f1f5f9;
            border-radius: 6px;
            display: flex;
            justify-content: center;
            align-items: center;
            cursor: grab;
            transition: background 0.2s ease, transform 0.1s ease;
        }
        .toolbox-item:hover {
            background: #e2e8f0;
            transform: scale(1.1);
        }
        .toolbox-label {
            font-size: 11px;
            color: #64748b;
            text-align: center;
            margin-top: 4px;
            display: none;
            position: absolute;
            background: #1e293b;
            color: #ffffff;
            padding: 4px 8px;
            border-radius: 4px;
            z-index: 10;
        }
        .toolbox-item:hover .toolbox-label {
            display: block;
        }
        .canvas-container {
            flex-grow: 1;
            background: #ffffff;
            border-radius: 8px;
            border: 1px dashed #e2e8f0;
            height: 400px;
            position: relative;
            margin-left: 12px;
        }
        .pipeline-table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 24px;
        }
        .pipeline-table th, .pipeline-table td {
            padding: 12px;
            border: 1px solid #e2e8f0;
            text-align: left;
            font-size: 13px;
        }
        .pipeline-table th {
            background: #1e293b;
            color: #ffffff;
            font-weight: 600;
        }
        .pipeline-table td {
            background: #ffffff;
            color: #1e293b;
        }
        .config-section {
            padding: 16px;
            background: #f9fafb;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            margin-top: 12px;
        }
        .ai-panel {
            padding: 16px;
            background: #f9fafb;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            margin-top: 24px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        }
        .ai-suggestion {
            font-size: 13px;
            color: #1e293b;
            margin-bottom: 12px;
        }
        .timeline-table-container {
            background: #f9fafb;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            margin-top: 24px;
            height: 150px;
            overflow-y: auto;
        }
        .timeline-table {
            width: 100%;
            border-collapse: collapse;
        }
        .timeline-table th, .timeline-table td {
            padding: 8px;
            border: 1px solid #e2e8f0;
            font-size: 12px;
            text-align: left;
        }
        .timeline-table th {
            background: #1e293b;
            color: #ffffff;
            font-weight: 600;
        }
        .timeline-table td {
            background: #ffffff;
            color: #1e293b;
        }
        .status-indicator {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 6px;
        }
        .status-success {
            background-color: #22c55e;
        }
        .status-failure {
            background-color: #ef4444;
        }
        .status-running {
            background-color: #facc15;
        }
        .throughput-gauge {
            padding: 12px;
            background: #f9fafb;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            text-align: center;
        }
        .stButton > button {
            background: #1e293b;
            color: #ffffff;
            padding: 8px 16px;
            border: none;
            border-radius: 6px;
            font-weight: 500;
            transition: background 0.2s ease, transform 0.1s ease;
        }
        .stButton > button:hover {
            background: #334155;
            transform: translateY(-1px);
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .fade-in {
            animation: fadeIn 0.3s ease-out;
        }
        </style>
        <script src="https://d3js.org/d3.v7.min.js"></script>
        <script>
        let nodes = [];
        let links = [];
        let isDraggingLink = false;
        let linkSource = null;

        function initializeCanvas() {
            const width = 900;
            const height = 400;
            const svg = d3.select("#pipeline-canvas")
                .append("svg")
                .attr("width", width)
                .attr("height", height)
                .style("background", "transparent");

            // Define arrow markers
            svg.append("defs").selectAll("marker")
                .data(["arrow"])
                .enter().append("marker")
                .attr("id", "arrow")
                .attr("viewBox", "0 -5 10 10")
                .attr("refX", 15)
                .attr("refY", 0)
                .attr("markerWidth", 6)
                .attr("markerHeight", 6)
                .attr("orient", "auto")
                .append("path")
                .attr("d", "M0,-5L10,0L0,5")
                .attr("fill", "#94a3b8");

            let link = svg.selectAll(".link");
            let node = svg.selectAll(".node");

            function updateCanvas() {
                link = link.data(links, d => `${d.source.id}-${d.target.id}`);
                link.exit().remove();
                link = link.enter().append("line")
                    .attr("class", "link")
                    .attr("stroke", "#94a3b8")
                    .attr("stroke-width", 1.5)
                    .attr("marker-end", "url(#arrow)")
                    .merge(link);

                node = node.data(nodes, d => d.id);
                node.exit().remove();
                const nodeEnter = node.enter().append("g")
                    .attr("class", "node")
                    .call(d3.drag()
                        .on("start", dragstarted)
                        .on("drag", dragged)
                        .on("end", dragended));

                nodeEnter.append("rect")
                    .attr("width", 100)
                    .attr("height", 60)
                    .attr("rx", 6)
                    .attr("fill", "#ffffff")
                    .attr("stroke", "#e2e8f0")
                    .attr("stroke-width", 1);

                nodeEnter.append("text")
                    .attr("x", 50)
                    .attr("y", 20)
                    .attr("text-anchor", "middle")
                    .attr("fill", "#1e293b")
                    .attr("font-size", "11px")
                    .text(d => d.label);

                nodeEnter.append("text")
                    .attr("x", 50)
                    .attr("y", 40)
                    .attr("text-anchor", "middle")
                    .attr("fill", "#64748b")
                    .attr("font-size", "10px")
                    .text(d => `Records: ${d.metrics?.record_count || 0}`);

                nodeEnter.append("circle")
                    .attr("cx", 90)
                    .attr("cy", 50)
                    .attr("r", 5)
                    .attr("fill", d => {
                        const status = d.status || "Idle";
                        return status === "Running" ? "#facc15" :
                               status === "Completed" ? "#22c55e" :
                               status === "Failed" ? "#ef4444" : "#ef4444";
                    });

                node = nodeEnter.merge(node);

                node.on("click", function(event, d) {
                    d3.selectAll(".node rect").attr("stroke", "#e2e8f0").attr("stroke-width", 1);
                    d3.select(this).select("rect").attr("stroke", "#1e293b").attr("stroke-width", 2);
                    Streamlit.setComponentValue({ nodeId: d.id, action: "configure" });
                });

                node.on("mousedown", function(event, d) {
                    if (event.button === 2) { // Right-click to start linking
                        event.preventDefault();
                        isDraggingLink = true;
                        linkSource = d;
                        svg.append("line")
                            .attr("class", "temp-link")
                            .attr("stroke", "#94a3b8")
                            .attr("stroke-width", 1.5)
                            .attr("x1", d.x + 50)
                            .attr("y1", d.y + 30)
                            .attr("x2", d.x + 50)
                            .attr("y2", d.y + 30);
                    }
                });

                svg.on("mousemove", function(event) {
                    if (isDraggingLink) {
                        const [x, y] = d3.pointer(event);
                        svg.select(".temp-link")
                            .attr("x2", x)
                            .attr("y2", y);
                    }
                });

                node.on("mouseup", function(event, d) {
                    if (isDraggingLink && linkSource && linkSource.id !== d.id) {
                        links.push({ source: linkSource, target: d });
                        Streamlit.setComponentValue({ action: "connect_nodes", sourceId: linkSource.id, targetId: d.id });
                        updateCanvas();
                    }
                    isDraggingLink = false;
                    linkSource = null;
                    svg.select(".temp-link").remove();
                });

                svg.on("mouseup", function() {
                    isDraggingLink = false;
                    linkSource = null;
                    svg.select(".temp-link").remove();
                });

                link.attr("x1", d => d.source.x + 100)
                    .attr("y1", d => d.source.y + 30)
                    .attr("x2", d => d.target.x)
                    .attr("y2", d => d.target.y + 30);

                node.attr("transform", d => `translate(${d.x},${d.y})`);
            }

            function dragstarted(event, d) {
                d3.select(this).raise().select("rect").attr("stroke", "#1e293b");
            }

            function dragged(event, d) {
                d.x = Math.max(0, Math.min(width - 100, event.x));
                d.y = Math.max(0, Math.min(height - 60, event.y));
                updateCanvas();
            }

            function dragended(event, d) {
                d3.select(this).select("rect").attr("stroke", d.id === Streamlit.getComponentValue()?.nodeId ? "#1e293b" : "#e2e8f0");
            }

            // Toolbox drag-and-drop
            d3.selectAll(".toolbox-item").call(d3.drag()
                .on("start", function(event) {
                    const type = d3.select(this).attr("data-type");
                    const id = `node-${nodes.length + 1}`;
                    const newNode = {
                        id: id,
                        label: type.replace("-", " ").split(" ").map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(" "),
                        type: type,
                        x: event.x - 80,  // Adjust for toolbox offset
                        y: event.y - 20,
                        metrics: { record_count: 0, throughput: 0, elapsed_time: 0, error_rate: 0 },
                        status: "Idle"
                    };
                    nodes.push(newNode);
                    Streamlit.setComponentValue({ action: "add_node", node: newNode });
                    updateCanvas();
                })
            );

            return { updateCanvas };
        }

        document.addEventListener('DOMContentLoaded', function() {
            initializeCanvas();
        });
        </script>
    """, unsafe_allow_html=True)

    # Initialize session state
    if "ingestion_state" not in st.session_state:
        st.session_state.ingestion_state = {
            "logs": [],
            "status": [],
            "preview_data": {},
            "schema": {},
            "metrics": {},
            "timeline": [],
            "ai_suggestions": [],
            "pipeline": {"nodes": [], "edges": []}
        }
    if "selected_node" not in st.session_state:
        st.session_state.selected_node = None
    if "user_action" not in st.session_state:
        st.session_state.user_action = None

    # Handle canvas actions
    user_action = st.session_state.get('user_action', None)
    if user_action:
        action = user_action.get("action")
        if action == "add_node":
            node = user_action.get("node")
            st.session_state.ingestion_state["pipeline"]["nodes"].append(node)
            st.session_state.ingestion_state["metrics"][node["id"]] = node["metrics"]
        elif action == "connect_nodes":
            source_id = user_action.get("sourceId")
            target_id = user_action.get("targetId")
            st.session_state.ingestion_state["pipeline"]["edges"].append({"source": source_id, "target": target_id})
        elif action == "configure":
            node_id = user_action.get("nodeId")
            st.session_state.selected_node = next(
                (n for n in st.session_state.ingestion_state["pipeline"]["nodes"] if n["id"] == node_id), None
            )
        st.session_state.user_action = None

    # Main container
    st.markdown('<div class="studio-container fade-in">', unsafe_allow_html=True)
    st.header("Precision Data Flow Studio", help="Design and manage your data pipeline with precision and clarity.")

    # Interactive Canvas with Toolbox
    st.subheader("Pipeline Studio")
    with st.container():
        st.markdown('<div class="canvas-section">', unsafe_allow_html=True)
        # Toolbox
        st.markdown('<div class="toolbox">', unsafe_allow_html=True)
        toolbox_items = [
            ("kafka-source", "Kafka Source", "📨"),
            ("rest-api-source", "REST API Source", "🌐"),
            ("file-upload", "File Upload", "📂"),
            ("field-mapping", "Field Mapping", "🔄"),
            ("data-cleaning", "Data Cleaning", "🧹"),
            ("aggregation", "Aggregation", "📊"),
            ("schema-validator", "Schema Validator", "✅"),
            ("type-checker", "Type Checker", "🔍"),
            ("elasticsearch-indexer", "Elasticsearch Indexer", "🔎"),
            ("database-loader", "Database Loader", "💾")
        ]
        for item_id, item_label, item_icon in toolbox_items:
            st.markdown(f'''
                <div class="toolbox-item" data-type="{item_id}">
                    <span>{item_icon}</span>
                    <div class="toolbox-label">{item_label}</div>
                </div>
            ''', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Canvas
        st.markdown('<div class="canvas-container"><div id="pipeline-canvas"></div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Pipeline Phases Table (Dynamic)
    nodes = st.session_state.ingestion_state["pipeline"]["nodes"]
    edges = st.session_state.ingestion_state["pipeline"]["edges"]
    metrics = st.session_state.ingestion_state["metrics"]

    if nodes:
        st.subheader("Pipeline Phases")
        st.markdown('<table class="pipeline-table">', unsafe_allow_html=True)
        st.markdown('<tr><th>Phase</th><th>Records Processed</th><th>Elapsed Time (s)</th><th>Throughput (rec/s)</th><th>Status</th></tr>', unsafe_allow_html=True)
        for node in nodes:
            node_id = node["id"]
            phase_metrics = metrics.get(node_id, {"record_count": 0, "elapsed_time": 0, "throughput": 0, "error_rate": 0})
            status = node.get("status", "Idle")
            status_class = {
                "Running": "status-running",
                "Completed": "status-success",
                "Failed": "status-failure",
                "Idle": "status-failure"
            }.get(status, "status-failure")
            with st.expander(f"{node['label']} Details"):
                st.markdown(f"""
                    <tr>
                        <td>{node['label']}</td>
                        <td>{phase_metrics['record_count']}</td>
                        <td>{phase_metrics['elapsed_time']}</td>
                        <td>{phase_metrics['throughput']}</td>
                        <td><span class="status-indicator {status_class}"></span>{status}</td>
                    </tr>
                """, unsafe_allow_html=True)

                # Metrics Chart
                if "time_series" in phase_metrics and phase_metrics["time_series"]:
                    chart_data = pd.DataFrame(
                        phase_metrics["time_series"],
                        columns=["Time", "Records", "ErrorRate"]
                    )
                    chart_data["Error Rate (%)"] = chart_data["ErrorRate"]
                    st.line_chart(
                        chart_data.set_index("Time")[["Records", "Error Rate (%)"]],
                        color=["#1e293b", "#ef4444"]
                    )

                # Configuration Section
                st.markdown('<div class="config-section fade-in">', unsafe_allow_html=True)
                node_type = node["type"]
                if node_type in ["kafka-source"]:
                    topic = st.text_input("Kafka Topic", value="my-topic", key=f"{node_id}-topic")
                    broker = st.text_input("Broker URL", value="localhost:9092", key=f"{node_id}-broker")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: Topic={topic}"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["rest-api-source"]:
                    endpoint_url = st.text_input("Endpoint URL", placeholder="https://api.example.com/data", key=f"{node_id}-url")
                    auth_method = st.selectbox("Authentication Method", ["None", "API Key", "Basic Auth", "OAuth 2.0"], key=f"{node_id}-auth")
                    headers = st.text_area("Headers (JSON)", placeholder='{"Authorization": "Bearer ..."}', key=f"{node_id}-headers")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: URL={endpoint_url}"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["file-upload"]:
                    uploaded_file = st.file_uploader("Upload File", type=["csv", "json", "xml", "tsv"], key=f"{node_id}-file")
                    file_format = st.selectbox("File Format", ["CSV", "JSON", "XML", "TSV"], key=f"{node_id}-format")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: Format={file_format}"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["field-mapping"]:
                    field_mapping = st.text_area("Field Mapping (JSON)", placeholder='{"source_field": "target_field"}', key=f"{node_id}-mapping")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["data-cleaning"]:
                    cleaning_rules = st.text_area("Cleaning Rules (JSON)", placeholder='{"field": "rule"}', key=f"{node_id}-rules")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["aggregation"]:
                    agg_function = st.selectbox("Aggregation Function", ["Sum", "Count", "Avg", "Max", "Min"], key=f"{node_id}-agg")
                    group_by = st.text_input("Group By Field", key=f"{node_id}-group")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: {agg_function}"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["schema-validator"]:
                    schema_enforce = st.toggle("Enforce Schema", value=True, key=f"{node_id}-schema")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["type-checker"]:
                    type_checks = st.multiselect("Type Checks", ["String", "Number", "Date", "Boolean"], key=f"{node_id}-types")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["elasticsearch-indexer"]:
                    index_name = st.text_input("Index Name", value="my_index", key=f"{node_id}-index")
                    batch_size = st.number_input("Batch Size", min_value=1, value=1000, key=f"{node_id}-batch")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: Index={index_name}"
                        )
                        st.success("Configuration saved!")
                elif node_type in ["database-loader"]:
                    db_type = st.selectbox("Database Type", ["PostgreSQL", "MySQL", "MongoDB"], key=f"{node_id}-db")
                    db_host = st.text_input("DB Host", key=f"{node_id}-host")
                    db_name = st.text_input("Database Name", key=f"{node_id}-dbname")
                    if st.button("Save Configuration", key=f"{node_id}-save"):
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] {node['label']} Configured: DB={db_type}"
                        )
                        st.success("Configuration saved!")
                st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</table>', unsafe_allow_html=True)

    # Enhanced Graphs Section
    if nodes:
        st.subheader("Pipeline Analytics")
        record_counts = [metrics.get(node["id"], {"record_count": 0})["record_count"] for node in nodes]
        bar_data = pd.DataFrame({"Phase": [n["label"] for n in nodes], "Records": record_counts})
        st.bar_chart(bar_data.set_index("Phase"), color="#1e293b")

        st.write("**Throughput Overview (Records/Second)**")
        cols = st.columns(min(len(nodes), 4))
        for idx, node in enumerate(nodes[:4]):
            with cols[idx]:
                st.markdown(f'<div class="throughput-gauge fade-in">', unsafe_allow_html=True)
                st.metric(
                    label=node["label"],
                    value=f"{metrics.get(node['id'], {'throughput': 0})['throughput']}",
                    delta=None
                )
                st.markdown('</div>', unsafe_allow_html=True)

    # AI Insights Panel
    st.subheader("AI Insights")
    st.markdown('<div class="ai-panel fade-in">', unsafe_allow_html=True)
    suggestions = st.session_state.ingestion_state["ai_suggestions"]
    for suggestion in suggestions[-5:]:
        st.markdown(f'<div class="ai-suggestion">{suggestion}</div>', unsafe_allow_html=True)
    if not suggestions:
        st.write("No insights available yet. Start the pipeline to generate AI recommendations.")
    st.markdown('</div>', unsafe_allow_html=True)

    # Status & Diagnostics Section
    st.subheader("Pipeline Status & Diagnostics")
    with st.container():
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            st.write("**Pipeline Status**")
            overall_status = st.session_state.ingestion_state["status"][-1]["overall"] if st.session_state.ingestion_state["status"] else "Idle"
            status_class = {
                "Running": "status-running",
                "Completed": "status-success",
                "Failed": "status-failure",
                "Idle": "status-failure"
            }.get(overall_status, "status-failure")
            st.markdown(f"""
                <span class="status-indicator {status_class}"></span>
                {overall_status}
            """, unsafe_allow_html=True)
            if st.button("Initiate Data Flow"):
                if not nodes:
                    st.error("Please add at least one node to the pipeline.")
                else:
                    start_time = time.time()
                    status_update = {"overall": "Running"}
                    for node in nodes:
                        status_update[node["id"]] = "Running"
                        node["status"] = "Running"
                    st.session_state.ingestion_state["status"].append(status_update)
                    st.session_state.ingestion_state["timeline"].append(
                        f"[{time.strftime('%H:%M:%S')}] Data Flow Initiated"
                    )
                    result = call_api("api/v1/ingestion/start", method="POST")
                    if result:
                        st.session_state.ingestion_state["logs"].append("Data flow started.")
                        total_records = len(nodes) * 1000
                        processed_records = 0
                        for node in nodes:
                            node_id = node["id"]
                            phase_start = time.time()
                            time.sleep(1)
                            st.session_state.ingestion_state["logs"].append(f"Processing {node['label']}...")
                            records_per_phase = 1000
                            processed_records += records_per_phase
                            error_rate = np.random.uniform(0, 5)
                            st.session_state.ingestion_state["metrics"][node_id]["record_count"] += records_per_phase
                            st.session_state.ingestion_state["metrics"][node_id]["throughput"] = records_per_phase
                            phase_duration = int(time.time() - phase_start)
                            st.session_state.ingestion_state["metrics"][node_id]["elapsed_time"] = phase_duration
                            st.session_state.ingestion_state["metrics"][node_id]["error_rate"] = error_rate
                            if "time_series" not in st.session_state.ingestion_state["metrics"][node_id]:
                                st.session_state.ingestion_state["metrics"][node_id]["time_series"] = []
                            st.session_state.ingestion_state["metrics"][node_id]["time_series"].append({
                                "Time": time.strftime('%H:%M:%S'),
                                "Records": st.session_state.ingestion_state["metrics"][node_id]["record_count"],
                                "ErrorRate": error_rate
                            })
                            st.session_state.ingestion_state["timeline"].append(
                                f"[{time.strftime('%H:%M:%S')}] {node['label']} Processed (Duration: {phase_duration}s)"
                            )
                            status_update[node_id] = "Completed"
                            node["status"] = "Completed"
                            st.session_state.ingestion_state["status"][-1] = status_update

                            # AI Suggestions
                            if error_rate > 3:
                                st.session_state.ingestion_state["ai_suggestions"].append(
                                    f"⚠️ High error rate ({error_rate:.1f}%) in {node['label']}. Check data quality or configuration."
                                )
                            remaining_records = total_records - processed_records
                            if remaining_records > 0:
                                avg_throughput = sum([metrics[n["id"]]["throughput"] for n in nodes[:nodes.index(node)+1]]) / (nodes.index(node) + 1)
                                estimated_time = remaining_records / avg_throughput if avg_throughput > 0 else 0
                                st.session_state.ingestion_state["ai_suggestions"].append(
                                    f"⏳ Estimated completion time: {estimated_time:.1f} seconds for {remaining_records} remaining records."
                                )

                        status_update["overall"] = "Completed"
                        st.session_state.ingestion_state["status"][-1] = status_update
                        total_duration = int(time.time() - start_time)
                        st.session_state.ingestion_state["timeline"].append(
                            f"[{time.strftime('%H:%M:%S')}] Data Flow Completed (Total Duration: {total_duration}s)"
                        )
                        st.session_state.ingestion_state["ai_suggestions"].append(
                            f"✅ Pipeline completed in {total_duration}s."
                        )
                        st.rerun()
            if st.button("Retry Data Flow"):
                st.session_state.ingestion_state["logs"].append("Retrying data flow...")
                status_update = {"overall": "Running"}
                for node in nodes:
                    status_update[node["id"]] = "Running"
                    node["status"] = "Running"
                st.session_state.ingestion_state["status"].append(status_update)
                st.session_state.ingestion_state["timeline"].append(
                    f"[{time.strftime('%H:%M:%S')}] Retry Initiated"
                )
                st.rerun()
        with col2:
            st.write("**Data Preview**")
            if st.session_state.ingestion_state["preview_data"]:
                for node in nodes:
                    node_id = node["id"]
                    if node_id in st.session_state.ingestion_state["preview_data"]:
                        st.write(f"{node['label']} Preview:")
                        st.dataframe(st.session_state.ingestion_state["preview_data"][node_id])
            else:
                st.write("No data preview available.")
        with col3:
            st.write("**Schema Analysis**")
            if st.session_state.ingestion_state["schema"]:
                for node in nodes:
                    node_id = node["id"]
                    if node_id in st.session_state.ingestion_state["schema"]:
                        st.write(f"{node['label']} Schema:")
                        st.json(st.session_state.ingestion_state["schema"][node_id])
            else:
                st.write("No schema detected.")

        # Timeline and Logs
        st.write("**Process Timeline**")
        st.markdown('<div class="timeline-table-container fade-in">', unsafe_allow_html=True)
        st.markdown('<table class="timeline-table">', unsafe_allow_html=True)
        st.markdown('<tr><th>Timestamp</th><th>Event</th></tr>', unsafe_allow_html=True)
        for event in reversed(st.session_state.ingestion_state["timeline"]):
            timestamp, message = event.split('] ', 1)
            timestamp = timestamp[1:]
            st.markdown(f'<tr><td>{timestamp}</td><td>{message}</td></tr>', unsafe_allow_html=True)
        st.markdown('</table>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.write("**Error Diagnostics**")
        for log in st.session_state.ingestion_state["logs"]:
            st.write(log)

    st.markdown('</div>', unsafe_allow_html=True)

# Main app
if __name__ == "__main__":
    st.set_page_config(page_title="SearchIQ - Precision Data Flow Studio", layout="wide")
    render_ingestion_page()