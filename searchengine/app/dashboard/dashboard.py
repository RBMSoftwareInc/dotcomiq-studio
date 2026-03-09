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

# Page rendering functions
def render_setup_wizard():
    st.header("Setup Wizard")
    st.write("Welcome to the SearchIQ Setup Wizard. Please provide the required information to configure your search engine.")

    with st.form("setup_wizard_form"):
        st.subheader("Configuration Details")
        api_key = st.text_input("API Key", placeholder="Enter your API key")
        data_source = st.text_input("Data Source URL", placeholder="e.g., https://your-datasource.com")
        index_name = st.text_input("Index Name", placeholder="e.g., products")
        if st.form_submit_button("Complete Setup"):
            if api_key and data_source and index_name:
                config_data = {
                    "api_key": api_key,
                    "data_source": data_source,
                    "index_name": index_name
                }
                result = call_api("api/v1/setup", method="POST", data=config_data)
                if result:
                    st.success("Setup completed successfully!")
                    st.session_state.setup_completed = True
                    st.session_state.selected_page = "Engine Settings"
                    st.rerun()
                else:
                    st.error("Failed to save configuration. Please try again.")
            else:
                st.error("Please fill in all required fields.")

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

def render_search_simulator():
    st.header("Search Simulator")
    st.write("Simulate search queries here.")

def render_engine_settings():
    st.header("Engine Settings")
    st.write("Configure search engine settings to optimize performance.")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Boost / Bury Rules",
        "Synonym Mapping",
        "Facets & Filters Config",
        "Ranking Model Tuning",
        "Manual Results Override"
    ])

    with tab1:
        with st.form("boost_bury_form"):
            st.subheader("Boost / Bury Rules")
            keyword = st.text_input("Keyword", placeholder="e.g., running shoes")
            action = st.selectbox("Action", ["Boost", "Bury"])
            weight = st.slider("Weight", 0.0, 10.0, 1.0)
            if st.form_submit_button("Add Rule"):
                rule_data = {
                    "keyword": keyword,
                    "action": action,
                    "weight": weight
                }
                result = call_api("api/v1/settings/boost_bury", method="POST", data=rule_data)
                if result:
                    st.success("Rule added successfully!")
                else:
                    st.error("Failed to add rule. Please try again.")

    with tab2:
        with st.form("synonym_mapping_form"):
            st.subheader("Synonym Mapping")
            main_word = st.text_input("Main Word", placeholder="e.g., sneakers")
            synonyms = st.text_area("Synonyms (comma-separated)", placeholder="e.g., running shoes, trainers")
            if st.form_submit_button("Add Synonyms"):
                synonym_data = {
                    main_word: [s.strip() for s in synonyms.split(",") if s.strip()]
                }
                result = call_api("api/v1/settings/synonyms", method="POST", data={"synonyms": synonym_data})
                if result:
                    st.success("Synonyms added successfully!")
                else:
                    st.error("Failed to add synonyms. Please try again.")

    with tab3:
        with st.form("facets_filters_form"):
            st.subheader("Facets & Filters Config")
            facet_name = st.text_input("Facet Name", placeholder="e.g., Category")
            facet_values = st.text_area("Facet Values (comma-separated)", placeholder="e.g., Shoes, Apparel")
            filter_type = st.selectbox("Filter Type", ["Range", "Category", "Boolean"])
            if st.form_submit_button("Add Facet"):
                facet_data = {
                    "name": facet_name,
                    "values": [v.strip() for v in facet_values.split(",") if v.strip()],
                    "type": filter_type
                }
                result = call_api("api/v1/settings/facets", method="POST", data=facet_data)
                if result:
                    st.success("Facet added successfully!")
                else:
                    st.error("Failed to add facet. Please try again.")

    with tab4:
        with st.form("ranking_model_form"):
            st.subheader("Ranking Model Tuning")
            model_type = st.selectbox("Model Type", ["BM25", "Vector Search", "Hybrid"])
            weight_query = st.slider("Query Weight", 0.0, 1.0, 0.5)
            weight_metadata = st.slider("Metadata Weight", 0.0, 1.0, 0.5)
            if st.form_submit_button("Save Model"):
                model_data = {
                    "type": model_type,
                    "weights": {
                        "query": weight_query,
                        "metadata": weight_metadata
                    }
                }
                result = call_api("api/v1/settings/ranking_model", method="POST", data=model_data)
                if result:
                    st.success("Ranking model saved successfully!")
                else:
                    st.error("Failed to save ranking model. Please try again.")

    with tab5:
        with st.form("manual_override_form"):
            st.subheader("Manual Results Override")
            query = st.text_input("Query to Override", placeholder="e.g., running shoes")
            result_id = st.text_input("Result ID to Promote", placeholder="e.g., prod_123")
            position = st.number_input("Position", min_value=1, value=1)
            if st.form_submit_button("Add Override"):
                override_data = {
                    "query": query,
                    "result_id": result_id,
                    "position": position
                }
                result = call_api("api/v1/settings/override", method="POST", data=override_data)
                if result:
                    st.success("Override added successfully!")
                else:
                    st.error("Failed to add override. Please try again.")

# Hardcoded configuration
config = {
    "app": {
        "title": "SearchIQ Dashboard",
        "theme": {
            "background_color": "#1c2526",
            "text_color": "#d9d9d9",
            "accent_color": "#ff4d4f"
        },
        "pages": [
            {"name": "Data Ingestion", "render_func": render_ingestion_page, "icon": "fas fa-database", "group": "Setup & Integration"},
            {"name": "Search Simulator", "render_func": render_search_simulator, "icon": "fas fa-flask", "group": "Debug & Playground"},
            {"name": "Engine Settings", "render_func": render_engine_settings, "icon": "fas fa-tools", "group": "Engine Controls"}
        ]
    },
    "sidebar_groups": [
        {"name": "Search Analytics", "items": [
            {"name": "Search Logs", "icon": "fas fa-search"},
            {"name": "Top Keywords", "icon": "fas fa-chart-line"},
            {"name": "NLP Analysis", "icon": "fas fa-brain"},
            {"name": "Search Heatmap", "icon": "fas fa-fire"},
            {"name": "Zero Results Queries", "icon": "fas fa-lightbulb"}
        ]},
        {"name": "Product Insights", "items": [
            {"name": "Click Logs", "icon": "fas fa-mouse-pointer"},
            {"name": "Cart Logs", "icon": "fas fa-shopping-cart"},
            {"name": "Top Performing Products", "icon": "fas fa-box"},
            {"name": "Search-to-Conversion Flow", "icon": "fas fa-exchange-alt"}
        ]},
        {"name": "Engine Controls", "items": [
            {"name": "Boost / Bury Rules", "icon": "fas fa-magic"},
            {"name": "Synonym Mapping", "icon": "fas fa-dna"},
            {"name": "Facets & Filters Config", "icon": "fas fa-sliders-h"},
            {"name": "Ranking Model Tuning", "icon": "fas fa-brain"},
            {"name": "Manual Results Override", "icon": "fas fa-tools"}
        ]},
        {"name": "User Segments", "items": [
            {"name": "Create Segment", "icon": "fas fa-user-plus"},
            {"name": "Simulate Segment Query", "icon": "fas fa-flask"},
            {"name": "Segment History & Usage", "icon": "fas fa-history"}
        ]},
        {"name": "Setup & Integration", "items": [
            {"name": "Data Ingestion", "icon": "fas fa-database"},
            {"name": "GA / Analytics Plug-in", "icon": "fas fa-plug"},
            {"name": "API Key Management", "icon": "fas fa-key"},
            {"name": "Data Source Settings", "icon": "fas fa-database"}
        ]},
        {"name": "Debug & Playground", "items": [
            {"name": "Search Simulator", "icon": "fas fa-flask"},
            {"name": "API Playground", "icon": "fas fa-tools"},
            {"name": "Embedding Visualizer", "icon": "fas fa-map"}
        ]},
        {"name": "System", "items": [
            {"name": "Audit Logs", "icon": "fas fa-file-alt"},
            {"name": "Team & Roles", "icon": "fas fa-users"},
            {"name": "System Status", "icon": "fas fa-bolt"},
            {"name": "Export / Backup", "icon": "fas fa-download"}
        ]}
    ]
}

# Extract app config
app_config = config["app"]
sidebar_groups = config["sidebar_groups"]
pages = {page["name"]: page for page in app_config["pages"]}

# Initialize session state
if "setup_completed" not in st.session_state:
    st.session_state.setup_completed = False
if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Engine Settings"

# Apply global styles and header
st.set_page_config(page_title=app_config["title"], layout="wide")

# Render footer
def render_footer():
    st.markdown(
        f"""
        <div style='text-align: center; padding: 20px 0; color: {app_config["theme"]["text_color"]}'>
            © 2025 RBM .comIQ Studio. All rights reserved.
        </div>
        """,
        unsafe_allow_html=True
    )

# Render sidebar (only shown after setup is completed)
def render_sidebar():
    st.sidebar.markdown(
        """
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
        <style>
        /* Sidebar container */
        .css-1lcbmhc {  /* Streamlit sidebar class */
            background-color: #1c2526;
            box-shadow: 2px 0 10px rgba(0, 0, 0, 0.5);
        }
        /* Expander (accordion) styling */
        .stExpander {
            border: none !important;
            background: transparent !important;
        }
        .stExpander > div[role="button"] {
            background-color: #2a2f31;
            color: #d9d9d9;
            font-weight: 600;
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 8px;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
        }
        .stExpander > div[role="button"]:hover {
            background-color: #ff4d4f;
            color: #ffffff;
            transform: translateX(5px);
        }
        .stExpander > div[role="button"] i {
            margin-right: 10px;
            font-size: 16px;
        }
        /* Menu button styling */
        .stButton > button {
            width: 100%;
            padding: 10px 20px;
            margin: 4px 0;
            font-size: 14px;
            border: none;
            border-radius: 6px;
            background-color: #2a2f31;
            color: #d9d9d9;
            text-align: left;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
        }
        .stButton > button:hover {
            background-color: #ff4d4f;
            color: #ffffff;
            transform: translateX(3px);
        }
        .stButton > button.active {
            background-color: #ff4d4f;
            color: #ffffff;
            font-weight: bold;
            box-shadow: 0 0 10px rgba(255, 77, 79, 0.5);
        }
        .stButton > button i {
            margin-right: 10px;
            font-size: 14px;
        }
        /* Remove Streamlit's default sidebar padding */
        .css-1lcbmhc > div {
            padding-top: 20px !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.sidebar.markdown(
        """
        <div style="text-align: center; padding: 10px 0;">
            <h2 style="color: #ff4d4f; font-size: 20px; margin: 0;">SearchIQ</h2>
            <p style="color: #d9d9d9; font-size: 12px; margin: 0;">AI-Driven Search Engine</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    for group in sidebar_groups:
        with st.sidebar.expander(group["name"], expanded=False):
            for item in group["items"]:
                button_key = f"menu_{item['name'].replace(' ', '_')}"
                is_active = st.session_state.selected_page == item["name"]
                button_label = f"<i class='{item['icon']}' style='margin-right: 10px; font-size: 14px;'></i> {item['name']}"
                if st.button(button_label, key=button_key, help=item["name"], use_container_width=True):
                    st.session_state.selected_page = item["name"]
                    st.rerun()
                if is_active:
                    st.markdown(
                        f"""
                        <script>
                        document.querySelector('button[title="{item['name']}"]').classList.add('active');
                        </script>
                        """,
                        unsafe_allow_html=True
                    )

# Temporary bypass for development: Allow access to any page
DEV_BYPASS = True

# Main app logic
if not st.session_state.setup_completed and not DEV_BYPASS:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Santoshi&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Santoshi', sans-serif;
            background-color: {app_config["theme"]["background_color"]};
            color: {app_config["theme"]["text_color"]};
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
    render_setup_wizard()
else:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Santoshi&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Santoshi', sans-serif;
            background-color: {app_config["theme"]["background_color"]};
            color: {app_config["theme"]["text_color"]};
        }}
        .stTabs [role="tab"] {{
            font-size: 16px;
            padding: 12px;
            margin-right: 6px;
            background-color: #595959;
            color: {app_config["theme"]["text_color"]};
            border-radius: 6px 6px 0 0;
            border: 1px solid #737373;
        }}
        .stTabs [role="tab"][aria-selected="true"] {{
            background-color: {app_config["theme"]["accent_color"]};
            color: #ffffff;
            font-weight: bold;
            border-bottom: 2px solid silver;
        }}
        .custom-header {{
            margin-top: 60px;
            background-color: {app_config["theme"]["background_color"]};
            box-shadow: 0 2px 5px rgba(0,0,0,0.3);
            z-index: 999;
            text-align: center;
            padding: 20px 0;
            width: 100%;
        }}
        </style>
        <div class="custom-header">
            <h1 style='margin: 0; font-size: 32px; color: {app_config["theme"]["accent_color"]}'>.comIQ Studio - SearchIQ</h1>
            <p style='margin: 5px 0 0; font-size: 16px; color: {app_config["theme"]["text_color"]}'>
                Search Orchestration & Optimization Engine — AI-driven search management workspace
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    render_sidebar()
    page = st.session_state.selected_page

    # Debug output
    st.write(f"**Debug:** Current selected page: {page}")
    st.write(f"**Debug:** Session state keys: {list(st.session_state.keys())}")

    if page in pages:
        st.write(f"**Debug:** Rendering page: {page}")
        pages[page]["render_func"]()
    else:
        st.header(f"{page} (Under Construction)")
        st.write(f"Coming soon: {page} page")
    render_footer()