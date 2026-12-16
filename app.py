import base64, importlib
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="ShadowCipher", page_icon="assets/logo.png", layout="centered",
                   initial_sidebar_state="collapsed")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;800&family=Manrope:wght@400;700&display=swap');
.stApp{font-family:Manrope,sans-serif;background:radial-gradient(circle at 50% -10%,#17335c,#070d18 60%)}
h1,h2,h3{font-family:Sora,sans-serif!important}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"],[data-testid="collapsedControl"]{display:none}
.hero{text-align:center;padding:8px 0 22px}
.hero img{width:200px;border-radius:24px;box-shadow:0 0 60px #1f8fff55}
.hero h1{font-size:clamp(2.2rem,8vw,3.4rem);margin:8px 0 0;
 background:linear-gradient(90deg,#fff,#27c4ff,#a855f7);-webkit-background-clip:text;color:transparent}
.stButton>button,.stDownloadButton>button,[data-testid="stPopover"] button{border-radius:12px;font-weight:700;border:1px solid #2b4f7d}
.stButton>button:hover{border-color:#27c4ff;box-shadow:0 0 18px #27c4ff55}
[data-testid="stFileUploaderDropzone"]{border:1.5px dashed #3b6ea8;border-radius:16px}
[data-testid="stMetric"]{background:#10213a;border-radius:14px;padding:12px 16px}
</style>""", unsafe_allow_html=True)

pages = {}
for name in ["level1", "level2", "level3", "game"]:
    try:
        pages.update(importlib.import_module(f"views.{name}").PAGES)
    except ModuleNotFoundError as e:
        if e.name != f"views.{name}": raise

def go(page): st.session_state.page = page

page = st.session_state.get("page", "Home")
# label mein page ka naam hai, is liye select karne ke baad menu band ho jata hai
with st.popover(f"\uff1d  {page}"):
    for item in ["Home", *pages]:
        st.button(item, key=f"nav_{item}", on_click=go, args=(item,), use_container_width=True,
                  type="primary" if item == page else "secondary")

if page == "Home":
    logo = base64.b64encode(Path("assets/logo.png").read_bytes()).decode()
    st.markdown(f'<div class="hero"><img src="data:image/png;base64,{logo}" alt="ShadowCipher logo">'
                '<h1>ShadowCipher</h1><p>Tasveer ke andar raaz chhupao, nikalo aur pakro.</p></div>',
                unsafe_allow_html=True)
    cols = st.columns(2)
    for i, item in enumerate(pages):
        cols[i % 2].button(item, key=f"home_{item}", on_click=go, args=(item,), use_container_width=True)
    st.caption("Sirf apni ya dummy tasveeron par use karein.")
else:
    pages[page]()