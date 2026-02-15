#!/usr/bin/env python3
"""
Streamlit GUI for the Scrambler tool.
Run with: streamlit run gui.py --server.port=8501 --server.address=0.0.0.0
"""

import io
import json
import streamlit as st
import pandas as pd
from scrambler import Scrambler, Unscrambler

st.set_page_config(page_title="Scrambler", page_icon="🔒", layout="centered")

st.title("🔒 Scrambler – Data Anonymizer")
st.caption("Scramble CSV/Excel for safe sharing or AI analysis, then unscramble results with mappings.")

tab_scramble, tab_unscramble = st.tabs(["Scramble", "Unscramble"])

with tab_scramble:
    st.subheader("Scramble data")
    st.markdown("Upload a file to anonymize. Use a **seed** and **Save mappings** if you want to unscramble later.")
    upload = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"], key="scramble_upload")
    if upload:
        try:
            if upload.name.endswith((".xlsx", ".xls")):
                df = pd.read_excel(upload)
            else:
                df = pd.read_csv(upload)
                if any(str(c).startswith("Unnamed:") for c in df.columns):
                    df.columns = df.iloc[0]
                    df = df.drop(df.index[0]).reset_index(drop=True)
            st.success(f"Loaded **{len(df)}** rows × **{len(df.columns)}** columns")
            with st.expander("Preview"):
                st.dataframe(df.head(10), use_container_width=True)
        except Exception as e:
            st.error(f"Could not read file: {e}")
            df = None
    else:
        df = None

    if df is not None:
        col1, col2, col3 = st.columns(3)
        with col1:
            seed = st.number_input("Seed (optional)", min_value=None, max_value=None, value=None, step=1, key="seed", placeholder="e.g. 42")
        with col2:
            store_mappings = st.checkbox("Save mappings (for unscrambling)", value=True, key="store_mappings")
        with col3:
            rules_file = st.file_uploader("Rules JSON (optional)", type=["json"], key="rules_upload")

        column_rules = None
        if rules_file:
            try:
                column_rules = json.load(rules_file)
                st.info(f"Loaded rules for: {list(column_rules.keys())}")
            except Exception as e:
                st.warning(f"Invalid rules JSON: {e}")

        if st.button("Scramble", type="primary"):
            if store_mappings and (seed is None):
                st.warning("Saving mappings requires a seed. Please set a seed.")
            else:
                with st.spinner("Scrambling…"):
                    try:
                        anonymizer = Scrambler(seed=int(seed) if seed is not None else None, store_mappings=store_mappings)
                        df_out = anonymizer.anonymize_dataframe(df, column_rules)
                        out_ext = "csv" if (upload.name or "").endswith(".csv") else "xlsx"
                        out_name = (upload.name or "data").rsplit(".", 1)[0] + f"_scrambled.{out_ext}"

                        buf = io.BytesIO()
                        if out_ext == "xlsx":
                            df_out.to_excel(buf, index=False)
                        else:
                            df_out.to_csv(buf, index=False)
                        buf.seek(0)
                        st.session_state["scrambled_data"] = buf.getvalue()
                        st.session_state["scrambled_name"] = out_name
                        st.session_state["scrambled_mime"] = "text/csv" if out_ext == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

                        if store_mappings and seed is not None:
                            st.session_state["scrambled_mappings"] = anonymizer.get_serializable_mappings()
                            st.session_state["mappings_name"] = (upload.name or "data").rsplit(".", 1)[0] + "_mappings.json"
                        else:
                            st.session_state.pop("scrambled_mappings", None)
                            st.session_state.pop("mappings_name", None)
                    except Exception as e:
                        st.error(str(e))

    if st.session_state.get("scrambled_data"):
        st.download_button("Download scrambled file", data=st.session_state["scrambled_data"], file_name=st.session_state.get("scrambled_name", "scrambled.csv"), mime=st.session_state.get("scrambled_mime", "text/csv"), key="dl_scrambled")
        if st.session_state.get("scrambled_mappings") is not None:
            mappings_bytes = json.dumps(st.session_state["scrambled_mappings"], indent=2).encode()
            st.download_button("Download mappings JSON", data=mappings_bytes, file_name=st.session_state.get("mappings_name", "mappings.json"), mime="application/json", key="dl_mappings")

with tab_unscramble:
    st.subheader("Unscramble data")
    st.markdown("Upload **scrambled data** and the **mappings JSON** from the original scramble step.")
    col_a, col_b = st.columns(2)
    with col_a:
        upload_scrambled = st.file_uploader("Scrambled CSV/Excel", type=["csv", "xlsx", "xls"], key="unscramble_data")
    with col_b:
        upload_mappings = st.file_uploader("Mappings JSON", type=["json"], key="unscramble_mappings")

    if upload_scrambled and upload_mappings:
        try:
            if upload_scrambled.name.endswith((".xlsx", ".xls")):
                df_scrambled = pd.read_excel(upload_scrambled)
            else:
                df_scrambled = pd.read_csv(upload_scrambled)
            mappings = json.load(upload_mappings)
            st.success(f"Loaded scrambled data: **{len(df_scrambled)}** rows × **{len(df_scrambled.columns)}** columns")
        except Exception as e:
            st.error(f"Could not load files: {e}")
            df_scrambled = None
            mappings = None
    else:
        df_scrambled = None
        mappings = None

    if df_scrambled is not None and mappings is not None:
        if st.button("Unscramble", type="primary", key="btn_unscramble"):
            with st.spinner("Unscrambling…"):
                try:
                    unscrambler = Unscrambler(mappings=mappings)
                    df_out = unscrambler.unscramble_dataframe(df_scrambled)
                    out_ext = "csv" if (upload_scrambled.name or "").endswith(".csv") else "xlsx"
                    out_name = (upload_scrambled.name or "data").rsplit(".", 1)[0] + f"_unscrambled.{out_ext}"
                    buf = io.BytesIO()
                    if out_ext == "xlsx":
                        df_out.to_excel(buf, index=False)
                    else:
                        df_out.to_csv(buf, index=False)
                    buf.seek(0)
                    st.session_state["unscrambled_data"] = buf.getvalue()
                    st.session_state["unscrambled_name"] = out_name
                    st.session_state["unscrambled_mime"] = "text/csv" if out_ext == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                except Exception as e:
                    st.error(str(e))

    if st.session_state.get("unscrambled_data"):
        st.download_button("Download unscrambled file", data=st.session_state["unscrambled_data"], file_name=st.session_state.get("unscrambled_name", "unscrambled.csv"), mime=st.session_state.get("unscrambled_mime", "text/csv"), key="dl_unscrambled")

st.divider()
st.markdown("**CLI:** `python main.py data.csv -s 42 -m` to scramble; `python main.py out.csv -u mappings.json` to unscramble.")
