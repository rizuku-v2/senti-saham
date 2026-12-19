"""References page: design inspirations, dataset attribution, file downloads."""

import streamlit as st

from lib_i18n import t
from lib_model import BASE_DIR

FILES = [
    ("ref_dl_data", [
        ("IDSMSA.csv", "text/csv"),
        ("data_fresh.csv", "text/csv"),
        ("data_scale.csv", "text/csv"),
        ("LABEL_GUIDE.md", "text/markdown"),
    ]),
    ("ref_dl_model", [
        ("model_sentimen.joblib", "application/octet-stream"),
    ]),
    ("ref_dl_metrics", [
        ("hasil_cv_baseline.csv", "text/csv"),
        ("hasil_tuning.csv", "text/csv"),
        ("hasil_test.csv", "text/csv"),
        ("hasil_fresh_compare.csv", "text/csv"),
        ("hasil_scale_compare.csv", "text/csv"),
    ]),
    ("ref_dl_report", [
        ("Laporan_ML_ProyekAkhir.pdf", "application/pdf"),
        ("Presentasi_ML_ProyekAkhir.pptx",
         "application/vnd.openxmlformats-officedocument.presentationml.presentation"),
        ("Makalah_UNINDRA_RizkiFadhilah.pdf", "application/pdf"),
        ("Makalah_UNINDRA_RizkiFadhilah.docx",
         "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    ]),
]

st.header(t("ref_header"), icon=":material/menu_book:")
st.caption(t("ref_caption"))

with st.container(border=True):
    st.subheader(t("ref_design"), icon=":material/palette:")
    st.markdown(t("ref_design_body"))

with st.container(border=True):
    st.subheader(t("ref_data"), icon=":material/database:")
    st.markdown(t("ref_data_body"))

with st.container(border=True):
    st.subheader(t("ref_bg"), icon=":material/history_edu:")
    st.markdown(t("ref_bg_body"))

with st.container(border=True):
    st.subheader(t("ref_links"), icon=":material/link:")
    st.markdown(t("ref_links_body"))

with st.container(border=True):
    st.subheader(t("ref_dl"), icon=":material/download:")
    st.caption(t("ref_dl_cap"))
    for group_key, files in FILES:
        st.write(t(group_key))
        cols = st.columns(2)
        for i, (fname, mime) in enumerate(files):
            path = BASE_DIR / fname
            if not path.exists():
                cols[i % 2].caption(f"{fname} (missing)")
                continue
            cols[i % 2].download_button(
                f"{fname} ({path.stat().st_size / 1024:.0f} KB)",
                path.read_bytes(),
                file_name=fname,
                mime=mime,
                icon=":material/download:",
                key=f"dl_{fname}",
                width="stretch",
            )
