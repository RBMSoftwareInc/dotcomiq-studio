import streamlit as st
import json
import plotly.express as px

def render_page():
    st.header("Search Simulator")
    st.write("Simulate search queries here.")

def render_search_simulator():
    st.header("Search Simulator")
    st.write("Simulate search queries to analyze ranking behavior and explanations.")

    col1, col2 = st.columns([2, 1])
    with col1:
        with st.form("search_simulator_form"):
            st.subheader("Query Parameters")
            query = st.text_input("Search Query", placeholder="e.g., running shoes")
            segment = st.selectbox("User Segment", ["All Users", "Premium Users", "New Users"])
            ranking_model = st.selectbox("Ranking Model", ["BM25", "Vector Search", "Hybrid"])
            apply_facets = st.multiselect("Apply Facets", ["Category: Shoes", "Price: < $100", "Brand: Nike"])
            simulate_button = st.form_submit_button("Simulate")

    if simulate_button and query:
        sim_data = {
            "query": query,
            "segment": segment,
            "ranking_model": ranking_model,
            "facets": apply_facets
        }
        from app.dashboard.pages import call_api
        result = call_api("api/v1/search/simulate", method="POST", data=sim_data)
        if result:
            with col1:
                st.subheader("Ranked Results")
                for idx, item in enumerate(result.get("results", [])):
                    with st.expander(f"{idx + 1}. {item['title']} (Score: {item['score']})"):
                        st.write(f"**Explanation**: {item['explanation']}")
                        st.write(f"**Metadata**: {json.dumps(item.get('metadata', {}), indent=2)}")

            with col2:
                st.subheader("Score Distribution")
                scores = {item['title']: item['score'] for item in result.get("results", [])}
                fig = px.bar(x=list(scores.values()), y=list(scores.keys()), orientation='h',
                             labels={'x': 'Score', 'y': 'Result'})
                st.plotly_chart(fig, use_container_width=True)
