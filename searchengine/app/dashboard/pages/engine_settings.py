import streamlit as st


def render_page():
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
                result = call_api_in("api/v1/settings/synonyms", method="POST", data={"synonyms": synonym_data})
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
                result = call_api_in("api/v1/settings/facets", method="POST", data=facet_data)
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
                result = call_api_in("api/v1/settings/ranking_model", method="POST", data=model_data)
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
                result = call_api_in("api/v1/settings/override", method="POST", data=override_data)
                if result:
                    st.success("Override added successfully!")
                else:
                    st.error("Failed to add override. Please try again.")


# Flask API base URL
from typing import Optional, Dict, Any

import requests

API_BASE_URL = "http://localhost:5001"


# Helper function to call Flask API
def call_api_in(endpoint: str, method: str = "GET", data: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    try:
        url = f"{API_BASE_URL}/{endpoint}"
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"API Error: {str(e)}")
        return None