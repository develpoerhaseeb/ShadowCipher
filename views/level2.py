import pandas as pd
import plotly.express as px
import streamlit as st
from detector import ChiSquareDetector, LSBPlaneAnalyzer
from models import ImageFile
from reports import ReportManager

def detect():
    st.subheader("Chhupa paigham pakro")
    up = st.file_uploader("Shak wali tasveer", ["png", "bmp"])
    if not up: return
    px_ = ImageFile(up).pixels
    plane = LSBPlaneAnalyzer()
    score = ChiSquareDetector().score(px_)
    a, b = st.columns(2)
    a.metric("Shak ka score", f"{score:.0f} / 100")
    b.metric("LSB balance", f"{plane.score(px_):.0f}%")
    st.caption("Ye andaza hai, saboot nahi. Chi-square random jaisa data (file, encrypted paigham) pakarta hai; chhota ya sada text paigham bach sakta hai.")
    a.image(px_, caption="Tasveer")
    b.image(plane.plane(px_), caption="LSB layer")

def reports():
    st.subheader("History")
    rows = ReportManager().rows()
    if not rows:
        st.info("Abhi koi record nahi. Hide screen se shuru karo.")
        return
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True)
    st.plotly_chart(px.histogram(df, x="action", color="status", color_discrete_sequence=["#ffc857", "#e5625e"]))

PAGES = {"Detect": detect, "Reports": reports}