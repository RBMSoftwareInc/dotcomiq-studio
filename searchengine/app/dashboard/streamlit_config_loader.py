import streamlit as st
import requests


@st.cache_data
def load_console_config(store_id: str):
    try:
        res = requests.get(f"http://localhost:5001/api/v1/console/setup/{store_id}")
        res.raise_for_status()
        return res.json()
    except Exception as e:
        st.warning(f"Could not load config: {e}")
        return {}


# Usage Example
store_id = "quantum_furniture_in"
config = load_console_config(store_id)
if config:
    st.session_state.config = config
    st.success("✅ SearchIQ setup config loaded.")
