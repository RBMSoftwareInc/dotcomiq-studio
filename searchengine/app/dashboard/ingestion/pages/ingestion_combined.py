import streamlit as st
import streamlit.components.v1 as components
from pipeline_manager import PipelineManager
import time
import threading

# Start Dash and Gradio servers in separate threads
def start_dash():
    from monitoring_dash import dash_app
    dash_app.run_server(port=8050, debug=False, use_reloader=False)

def start_gradio():
    from details_gradio import gradio_app
    gradio_app.launch(server_port=7860, share=False, show_api=False, quiet=True)

# Start servers
dash_thread = threading.Thread(target=start_dash, daemon=True)
gradio_thread = threading.Thread(target=start_gradio, daemon=True)
dash_thread.start()
gradio_thread.start()

# Wait for servers to start
time.sleep(2)

# Shared pipeline manager
pipeline_mgr = PipelineManager()

# Streamlit app
st.set_page_config(page_title="SearchIQ Data Ingestion Studio", layout="wide")

# Custom CSS for styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background: #f5f7fa;
        color: #1e293b;
    }
    .container {
        padding: 24px;
        background: #ffffff;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        margin: 16px 0;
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
        cursor: pointer;
        transition: background 0.2s ease, transform 0.1s ease;
    }
    .toolbox-item:hover {
        background: #e2e8f0;
        transform: scale(1.1);
    }
    .pipeline-builder {
        flex-grow: 1;
        padding: 16px;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        background: #fafafa;
    }
    .details-panel {
        width: 30%;
        padding: 16px;
        border-left: 1px solid #e2e8f0;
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
    </style>
""", unsafe_allow_html=True)

# Main container
st.markdown('<div class="container">', unsafe_allow_html=True)
st.header("SearchIQ Data Ingestion Studio")

# Header Section
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    st.write("Build and manage your data pipeline.")
with col2:
    if st.button("Start Pipeline"):
        try:
            pipeline_mgr.start_pipeline()
            st.rerun()
        except ValueError as e:
            st.error(str(e))
with col3:
    status = pipeline_mgr.get_state()["status"]
    status_class = {
        "Running": "status-running",
        "Completed": "status-success",
        "Failed": "status-failure",
        "Idle": "status-failure"
    }.get(status, "status-failure")
    st.markdown(f'<span class="status-indicator {status_class}"></span>{status}', unsafe_allow_html=True)

# Canvas Section (Simplified Form-Based Pipeline Builder)
st.subheader("Pipeline Builder")
with st.container():
    col1, col2, col3 = st.columns([1, 3, 2])
    with col1:
        st.markdown('<div class="toolbox">', unsafe_allow_html=True)
        toolbox_items = [
            ("kafka-source", "Kafka Source", "📨"),
            ("rest-api-source", "REST API Source", "🌐"),
            ("field-mapping", "Field Mapping", "🔄"),
            ("schema-validator", "Schema Validator", "✅"),
            ("elasticsearch-indexer", "Elasticsearch Indexer", "🔎"),
        ]
        for item_id, item_label, item_icon in toolbox_items:
            if st.button(item_icon, key=item_id):
                st.session_state["selected_tool"] = item_id
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="pipeline-builder">', unsafe_allow_html=True)
        selected_tool = st.session_state.get("selected_tool", None)
        if selected_tool:
            st.write(f"Adding: {selected_tool.replace('-', ' ').title()}")
            if selected_tool == "kafka-source":
                topic = st.text_input("Kafka Topic", value="my-topic")
                broker = st.text_input("Broker URL", value="localhost:9092")
                if st.button("Add to Pipeline"):
                    pipeline_mgr.add_node(selected_tool, {"topic": topic, "broker": broker})
                    st.rerun()
            # Add more component forms as needed
        nodes = pipeline_mgr.get_state()["nodes"]
        if nodes:
            st.write("Pipeline Nodes:")
            for node in nodes:
                st.write(f"- {node['label']} (ID: {node['id']}) - Status: {node['status']}")
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="details-panel">', unsafe_allow_html=True)
        # Embed Gradio Details Panel
        components.iframe("http://localhost:7860", height=400)
        st.markdown('</div>', unsafe_allow_html=True)

# Monitoring Section (Dash)
st.subheader("Monitoring")
# Embed Dash Monitoring Section
components.iframe("http://localhost:8050", height=400)

# Timeline & Diagnostics
st.subheader("Timeline & Diagnostics")
logs = pipeline_mgr.get_state()["logs"]
st.markdown('<table class="timeline-table">', unsafe_allow_html=True)
st.markdown('<tr><th>Timestamp</th><th>Event</th></tr>', unsafe_allow_html=True)
for log in reversed(logs):
    timestamp, message = log.split('] ', 1)
    timestamp = timestamp[1:]
    st.markdown(f'<tr><td>{timestamp}</td><td>{message}</td></tr>', unsafe_allow_html=True)
st.markdown('</table>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

if __name__ == '__main__':
    st.write("App is running...")