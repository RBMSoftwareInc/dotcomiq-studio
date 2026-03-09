import streamlit as st


def render_page():
    st.header("Setup Wizard")
    st.write("Welcome to the Setup Wizard. Configure your search engine here.")


def render_setup_wizard():
    st.title("🚀 SearchIQ Setup Wizard")

    if "config" not in st.session_state:
        st.session_state.config = {}

    tabs = st.tabs([
        "🌐 Store Identity",
        "🧩 Data Ingestion",
        "🔍 Search Strategy",
        "🧠 Ranking Logic",
        "🧪 Experience Simulator",
        "📊 Analytics Suite",
        "✅ Finalize Setup"
    ])

    with tabs[0]:
        st.subheader("🪪 Store Identity")
        store_profile = {
            "business_name": st.text_input("Brand / Business Name"),
            "store_display_name": st.text_input("Display Name on UI", placeholder="e.g., MyStore USA"),
            "primary_domain": st.text_input("Primary Storefront URL", placeholder="e.g., https://brand.com"),
            "store_code": st.text_input("Internal Store Code", help="Used for tracking / multi-store setup"),
            "industry": st.selectbox("Industry", ["Fashion", "Electronics", "Grocery", "Books", "Home Decor", "Other"]),
            "locales_supported": st.multiselect("Languages Supported", ["en-US", "en-IN", "fr-FR", "ar-AE", "es-ES"]),
            "currency": st.selectbox("Primary Currency", ["USD", "INR", "EUR", "AED"]),
            "store_type": st.radio("Commerce Type", ["B2C", "B2B", "Multi-vendor Marketplace"]),
            "region": st.selectbox("Operating Region", ["North America", "Europe", "MENA", "APAC", "Global"])
        }
        st.session_state.config["store_profile"] = store_profile

    with tabs[1]:
        st.subheader("📥 Data Ingestion")
        ingestion_mode = st.selectbox("Ingestion Mode", [
            "Push to API Endpoint",
            "Pull from External Source",
            "Manual Upload"
        ])
        st.markdown("### 📡 Source Type")
        source_type = st.selectbox("Select Source Type", [
            "REST API (JSON/XML)",
            "SOAP/WSDL (Legacy)",
            "Cloud File (AWS S3, GCS, Azure)",
            "Flat File (CSV/JSON/XML/TSV)",
            "Database (Postgres, MySQL, MongoDB)",
            "Stream (Kafka, RabbitMQ)",
            "PIM / External System"
        ])
        st.markdown("### 🔐 Authentication & Connection Details")
        if source_type in ["REST API (JSON/XML)", "SOAP/WSDL (Legacy)"]:
            endpoint_url = st.text_input("Endpoint URL", placeholder="https://api.example.com/data")
            auth_method = st.selectbox("Authentication Method", ["None", "API Key", "Basic Auth", "OAuth 2.0"])
            headers = st.text_area("Headers (JSON)", placeholder='{"Authorization": "Bearer ..."}')
            st.session_state.config["data_connection"] = {
                "source_type": source_type,
                "endpoint_url": endpoint_url,
                "auth_method": auth_method,
                "headers": headers
            }
        elif source_type == "Cloud File (AWS S3, GCS, Azure)":
            cloud_provider = st.selectbox("Cloud Provider", ["AWS S3", "Google Cloud Storage", "Azure Blob"])
            file_path = st.text_input("File Path or Bucket URI", placeholder="s3://mybucket/catalog/products.json")
            access_key = st.text_input("Access Key", type="password")
            secret_key = st.text_input("Secret Key", type="password")
            st.session_state.config["data_connection"] = {
                "source_type": source_type,
                "provider": cloud_provider,
                "file_path": file_path,
                "access_key": access_key,
                "secret_key": secret_key
            }
        elif source_type == "Flat File (CSV/JSON/XML/TSV)":
            uploaded_file = st.file_uploader("Upload your file", type=["csv", "json", "xml", "tsv"])
            file_format = st.selectbox("File Format", ["CSV", "JSON", "XML", "TSV"])
            delimiter = "," if file_format == "CSV" else None
            st.session_state.config["data_connection"] = {
                "source_type": source_type,
                "file_format": file_format,
                "delimiter": delimiter,
                "filename": uploaded_file.name if uploaded_file else None
            }
        elif source_type == "Database (Postgres, MySQL, MongoDB)":
            db_type = st.selectbox("Database Type", ["PostgreSQL", "MySQL", "MongoDB"])
            db_host = st.text_input("DB Host")
            db_port = st.text_input("Port", value="5432" if db_type == "PostgreSQL" else "3306")
            db_name = st.text_input("Database Name")
            db_user = st.text_input("Username")
            db_password = st.text_input("Password", type="password")
            query_or_table = st.text_area("SQL Query or Table Name", placeholder="SELECT * FROM products")
            st.session_state.config["data_connection"] = {
                "source_type": source_type,
                "db_type": db_type,
                "db_host": db_host,
                "db_port": db_port,
                "db_name": db_name,
                "db_user": db_user,
                "query": query_or_table
            }
        elif source_type == "Stream (Kafka, RabbitMQ)":
            stream_type = st.selectbox("Stream Type", ["Kafka", "RabbitMQ"])
            topic_or_queue = st.text_input("Topic / Queue Name")
            broker_url = st.text_input("Broker URL", placeholder="kafka://localhost:9092")
            st.session_state.config["data_connection"] = {
                "source_type": source_type,
                "stream_type": stream_type,
                "topic": topic_or_queue,
                "broker_url": broker_url
            }
        elif source_type == "PIM / External System":
            st.info(
                "Please contact your PIM provider for data export format. SearchIQ accepts standard JSON, XML, CSV.")
            st.text_input("System Name (e.g., Akeneo, Informatica)")
            pim_method = st.selectbox("Integration Method", ["File Export", "API", "Database Access"])
        st.markdown("### 🧠 Schema Understanding")
        schema_auto_detect = st.toggle("Auto-detect schema", value=True)
        if not schema_auto_detect:
            st.text_area("Upload sample schema or JSON template for mapping")
        st.markdown("### 🔄 Sync Frequency")
        sync_type = st.selectbox("Frequency", ["Real-time", "Hourly", "Daily", "Manual"])
        st.session_state.config["data_ingestion"] = {
            "ingestion_mode": ingestion_mode,
            "source_type": source_type,
            "sync_type": sync_type,
            "auto_detect": schema_auto_detect
        }

    with tabs[2]:
        st.subheader("🔍 Search Strategy")
        enable_nlp = st.toggle("Enable NLP Search")
        enable_typeahead = st.toggle("Enable Typeahead Suggestions", value=True)
        default_sort = st.selectbox("Default Sort Order", ["Relevance", "Popularity", "Latest", "Price Low to High"])
        searchable_attributes = st.multiselect("Enable Search on Attributes", ["Material", "Brand", "Size", "Gender"])
        enabled_facets = st.multiselect("Available Facets", ["Category", "Brand", "Price", "Color", "Size"])
        st.session_state.config["search_behavior"] = {
            "enable_nlp": enable_nlp,
            "enable_typeahead": enable_typeahead,
            "default_sort": default_sort,
            "searchable_attributes": searchable_attributes,
            "facets": enabled_facets
        }

    with tabs[3]:
        st.subheader("🧠 Ranking Logic")
        model = st.selectbox("Select Ranking Model", ["BM25", "Vector", "Hybrid"])
        boost_fields = st.multiselect("Boost Fields", ["Sales Volume", "Tag Score", "New Arrival", "Rating"])
        personalization = st.toggle("Enable Personalization")
        manual_override = st.toggle("Allow Manual Result Override")
        st.session_state.config["ranking"] = {
            "model": model,
            "boost_fields": boost_fields,
            "personalization": personalization,
            "manual_override": manual_override
        }

    with tabs[4]:
        st.subheader("🧪 Experience Simulator")
        enable_simulator = st.toggle("Enable SearchIQ Simulator", value=True)
        test_segments = st.multiselect("User Segments to Simulate",
                                       ["All Users", "New Visitors", "Premium Members", "Returning Customers"])
        show_explanation = st.toggle("Enable Explanation Logs (for admin)")
        saved_test_queries = st.text_area("Save Sample Test Queries (comma separated)",
                                          placeholder="e.g., red dress, iphone 14, gaming laptop")
        st.session_state.config["simulator"] = {
            "enabled": enable_simulator,
            "segments": test_segments,
            "show_explanation": show_explanation,
            "test_queries": [q.strip() for q in saved_test_queries.split(",") if q.strip()]
        }

    with tabs[5]:
        st.subheader("📊 Analytics & Tracking Suite")
        enable_logging = st.toggle("Enable SearchIQ Logs")
        enable_conversion_tracking = st.toggle("Enable Conversion Tracking")
        analytics_provider = st.selectbox("External Analytics Integration", ["None", "Google Analytics 4", "Mixpanel"])
        provider_key = None
        if analytics_provider != "None":
            provider_key = st.text_input(f"{analytics_provider} Tracking ID")
        st.session_state.config["analytics"] = {
            "logs_enabled": enable_logging,
            "conversion_tracking": enable_conversion_tracking,
            "external_provider": analytics_provider,
            "provider_key": provider_key
        }

    with tabs[6]:
        st.subheader("✅ Finalize Setup")
        st.write("Here's a summary of your configuration:")
        st.json(st.session_state.config)
        if st.button("🚀 Save & Launch SearchIQ"):
            from app.dashboard.pages import call_api
            result = call_api("api/v1/console/setup", method="POST", data=st.session_state.config)
            if result:
                st.session_state.setup_completed = True
                st.session_state.selected_page = "Search Simulator"
                st.success("Setup completed successfully!")
                st.rerun()
