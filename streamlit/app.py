'''TRUVERION Face Liveness Detection — single-image SDK playground.'''
from __future__ import annotations

import base64
import hashlib
import html
import io
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
import streamlit as st
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.liveness import LivenessError, analyze, initialize, sdk_info

st.set_page_config(page_title="TRUVERION | Liveness Playground", page_icon=str(ROOT / "assets" / "truverion-icon.png"), layout="wide", initial_sidebar_state="collapsed")
st.markdown(r'''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400..800&display=swap');

:root{
  --brand-green:#34B197;
  --accent:#187561;
  --accent-dark:#105B4B;
  --accent-rgb:24 117 97;
  --ink:#0B1110;
  --ink-soft:#203D36;
  --muted:#4E675F;
  --surface:#F7FBF9;
  --mint:#E9F7F2;
  --line:#D2E4DD;
}
html,body,.stApp{font-family:var(--website-font)!important;color:var(--ink)!important}
.stApp{background:#fff!important}
header[data-testid="stHeader"]{background:transparent}
header[data-testid="stHeader"] [data-testid="stToolbar"],header[data-testid="stHeader"] [data-testid="stDecoration"],header[data-testid="stHeader"] [data-testid="stStatusWidget"],.stDeployButton,footer{display:none!important}
[data-testid="stMainBlockContainer"]{max-width:1250px!important;padding:26px 38px 55px!important}
[data-testid="stVerticalBlock"]{gap:.75rem}
.brand{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:22px;margin-bottom:12px}
.brand-logo{display:block;width:230px;max-width:100%;height:auto}
.brand-pill{background:var(--surface);color:var(--accent);border:1px solid var(--mint);border-radius:30px;padding:10px 14px;font-size:10px;font-weight:800;letter-spacing:.6px}
.eyebrow{font-size:10px;letter-spacing:2px;font-weight:800;color:var(--accent);margin-top:15px;margin-bottom:12px}
.hero-title{font:800 clamp(31px,3.1vw,42px)/1.15 var(--website-font);letter-spacing:-1.2px;margin:0 0 14px;color:var(--ink)}
.hero-desc{font-size:13px;color:var(--muted);line-height:1.8;max-width:680px;margin-bottom:22px}
.status-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:6px 0 25px}
.status-grid.needs-setup{margin-bottom:0}
.st-key-sdk_setup_help{padding-top:16px}
.status-box{min-width:0;min-height:70px;box-sizing:border-box;border:1px solid var(--line);border-radius:12px;background:#fff;padding:14px 16px;box-shadow:0 4px 13px rgb(var(--accent-rgb) / 0.063)}
.status-box.active{background:#e7f6ee;border-color:#c5ecd7}.status-box.inactive{background:var(--mint);border-color:var(--line)}
.status-label{font-size:9px;letter-spacing:1.5px;font-weight:800;color:var(--muted);margin-bottom:7px}
.status-value{font:800 14px var(--website-font);color:var(--ink-soft);overflow-wrap:anywhere}
.status-box.active .status-value{color:#108450}.status-box.inactive .status-value{color:var(--muted)}
@media(max-width:700px){.status-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}

.step-label{font-size:10px;font-weight:800;letter-spacing:1.8px;color:var(--muted);margin:0 0 12px}
.panel-title{display:flex;align-items:center;gap:10px;font:800 16px var(--website-font);color:var(--ink-soft);margin-bottom:5px}
.panel-icon{display:inline-grid;place-items:center;height:29px;width:29px;border-radius:9px;color:var(--accent);background:var(--surface);font-size:14px}
.panel-description{font-size:12px;color:var(--muted);margin-bottom:10px}
/* Native containers form the actual cards, avoiding fake HTML wrappers around Streamlit widgets. */
[data-testid="stVerticalBlockBorderWrapper"]{border:1px solid var(--line)!important;background:#fff!important;border-radius:14px!important;box-shadow:0 7px 22px rgb(var(--accent-rgb) / .035)!important}
[data-testid="stVerticalBlockBorderWrapper"]>div{padding:19px!important}
/* Upload button retains the actual Streamlit file input: no overlay and no masking of input. */
[data-testid="stFileUploader"]>label{display:none!important}
[data-testid="stFileUploader"]{height:45px!important;overflow:hidden!important;min-height:45px!important}
[data-testid="stFileUploaderDropzone"]{height:45px!important;min-height:45px!important;padding:0!important;border:1px solid var(--line)!important;background:#fff!important;border-radius:9px!important;overflow:hidden!important}
[data-testid="stFileUploaderDropzone"]>div{height:100%!important;display:flex!important;align-items:center!important;justify-content:center!important;width:100%!important}
[data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
[data-testid="stFileUploaderDropzone"] button{display:block!important;height:43px!important;min-height:43px!important;width:100%!important;margin:0!important;border:0!important;border-radius:8px!important;background:#fff!important;color:var(--ink-soft)!important;font:700 0px 'DM Sans',sans-serif!important;box-shadow:none!important}
[data-testid="stFileUploaderDropzone"] button::after{content:"↥  Upload Image";font:700 12px 'DM Sans',sans-serif;color:var(--ink-soft);pointer-events:none!important}[data-testid="stFileUploaderDropzone"] button *{display:none!important}
[data-testid="stFileUploaderDropzone"] button:hover{background:var(--surface)!important}

[data-testid="stFileUploaderFile"],[data-testid="stFileUploader"] ul{display:none!important}
/* Matching Camera button; native popover opens functional Streamlit camera_input. */
[data-testid="stPopoverButton"] button{width:100%!important;min-height:45px!important;border:1px solid var(--accent)!important;background:var(--accent)!important;border-radius:9px!important;color:white!important;font-size:12px!important;font-weight:700!important;box-shadow:0 4px 12px rgb(var(--accent-rgb) / 0.125)!important}
[data-testid="stPopoverButton"] button:hover{background:var(--accent-dark)!important}
[data-testid="stPopover"] [data-testid="stCameraInput"]{min-width:270px}
/* All gallery tiles are real Streamlit buttons; no navigation, no href, no page-top scroll. */
[class*="st-key-face_sample_"] button{height:96px!important;min-height:96px!important;border-radius:10px!important;border:1px solid var(--line)!important;background-color:var(--surface)!important;background-position:center!important;background-repeat:no-repeat!important;background-size:cover!important;width:100%!important;box-shadow:none!important;font-size:0!important;color:transparent!important;padding:0!important}
[class*="st-key-face_sample_"] button p{font-size:0!important;color:transparent!important}
[class*="st-key-face_sample_"] button:hover{border:2px solid var(--brand-green)!important}
/* Selected thumbnails are styled via per-key CSS, never Streamlit's solid primary fill. */
[class*="st-key-face_sample_"] button:focus-visible{outline:2px solid var(--accent)!important;outline-offset:2px!important}
.sample-caption{font-size:10px;color:var(--muted);text-align:center;font-weight:800;letter-spacing:.7px;margin-top:4px;margin-bottom:2px}
[data-testid="stButton"] button[kind="primary"]{background:var(--accent)!important;color:white!important;border:1px solid var(--accent)!important;font-weight:800!important;border-radius:10px!important;min-height:45px!important}
[data-testid="stButton"] button[kind="primary"]:hover{background:var(--accent-dark)!important}
[data-testid="stSlider"]{margin-top:2px;margin-bottom:4px}
.selected-frame{height:264px;display:flex;align-items:center;justify-content:center;padding:8px;background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-bottom:2px}
.selected-frame img{height:100%;max-width:100%;object-fit:contain;border-radius:7px;display:block}
.selected-empty{font-size:12px;color:var(--muted);text-align:center}
.preview-tag{font-size:12px;letter-spacing:1.9px;color:var(--muted);font-weight:800;margin:2px 0 12px}.face-detect-frame{box-sizing:border-box;height:390px;margin-bottom:22px;display:flex;align-items:center;justify-content:center;padding:12px;background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow:hidden}.face-detect-frame img{width:100%;height:100%;object-fit:contain;border-radius:9px;display:block}.score-block{margin-bottom:18px}.metric-grid-4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:16px}.metric-grid-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:8px}.metric-card{background:linear-gradient(180deg,var(--surface) 0%,var(--surface) 100%);border:1px solid var(--line);border-radius:12px;padding:9px 13px 10px;box-shadow:0 3px 10px rgb(var(--accent-rgb) / .04)}.metric-card .label{font-size:11px;color:var(--muted);font-weight:700;margin-bottom:5px}.metric-card .value{font:800 18px/1.2 var(--website-font);color:var(--ink-soft)}.result-right-section{padding-top:2px}
.result-status{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:13px}
.result-head{font:800 16px var(--website-font)}.result-pill{font-size:15px!important;letter-spacing:.25px;font-weight:800!important;border-radius:25px;padding:9px 17px;background:#e5f7ee;color:#118554}
.result-pill.spoof{background:#fff0ee;color:#ca5147}.result-pill.other{background:var(--surface);color:var(--muted)}
.score-num{font:800 38px var(--website-font);letter-spacing:-1.2px;color:var(--ink-soft);margin:0}
.score-hint{font-size:11px;color:var(--muted);margin:4px 0 10px}
.ready{min-height:118px;box-sizing:border-box;background:var(--surface);border:1px dashed var(--line);display:flex;align-items:center;justify-content:center;text-align:center;border-radius:11px;color:var(--muted);font-size:12px;line-height:1.65;padding:28px;margin:12px 0 4px;width:100%}
.details-heading{font:800 15px var(--website-font);color:var(--ink-soft);margin:8px 0 12px}
[data-testid="stMetric"]{background:var(--surface)!important;border:1px solid var(--line)!important;border-radius:10px!important;padding:10px 11px!important}
[data-testid="stMetricLabel"]{font-size:11px!important;color:var(--muted)!important}
[data-testid="stMetricValue"]{font-size:20px!important;color:var(--ink-soft)!important}
[data-testid="stExpander"]{border:1px solid var(--line)!important;background:#fff!important;border-radius:10px!important}
.divider-label{font-size:10px;letter-spacing:1.6px;font-weight:800;color:var(--muted);margin-top:18px;margin-bottom:12px}
.footer{margin:34px 0 0;padding-top:18px;border-top:1px solid var(--line);font-size:10px;color:var(--muted);letter-spacing:.8px;display:flex;justify-content:space-between}
@media(max-width:850px){[data-testid="stMainBlockContainer"]{padding:14px 12px 35px!important}.brand-pill{display:none}.hero-title{font-size:32px}[data-testid="stVerticalBlockBorderWrapper"]>div{padding:12px!important}[class*="st-key-face_sample_"] button{height:66px!important;min-height:66px!important}.selected-frame{height:230px}}

/* Exact desktop Y-alignment: both complete top card surfaces have one fixed height.
   Target the keyed card itself as well as Streamlit's inner bordered wrapper,
   because Streamlit has changed the position of the key class across releases. */
.st-key-sources_panel, .st-key-selected_panel,
.st-key-sources_panel [data-testid="stVerticalBlockBorderWrapper"],
.st-key-selected_panel [data-testid="stVerticalBlockBorderWrapper"]{
 height:520px!important;min-height:520px!important;box-sizing:border-box!important;
}
.st-key-sources_panel [data-testid="stVerticalBlockBorderWrapper"],
.st-key-selected_panel [data-testid="stVerticalBlockBorderWrapper"]{align-self:stretch!important}

/* Protect the detected image from touching or crossing its parent card outline. */
.st-key-results_panel [data-testid="stVerticalBlockBorderWrapper"]{box-sizing:border-box;overflow:visible}
.st-key-results_panel .face-detect-frame{max-width:100%}
@media(max-width:850px){
 .st-key-sources_panel, .st-key-selected_panel,
 .st-key-sources_panel [data-testid="stVerticalBlockBorderWrapper"],
 .st-key-selected_panel [data-testid="stVerticalBlockBorderWrapper"]{height:auto!important;min-height:0!important}
 .face-detect-frame{height:340px}
 .metric-grid-4{gap:7px}
 .metric-grid-3{gap:7px}
 .metric-card{padding:10px 7px}
}
/* Button styles ported from uploaded 1.py, scoped to this project's controls. */
.st-key-source_option_upload,.st-key-source_option_camera{
 position:relative!important;display:block!important;width:100%!important;
 height:46px!important;min-height:46px!important;max-height:46px!important;
 padding:0!important;margin:0!important;overflow:hidden!important;
 border-radius:11px!important;background:transparent!important;isolation:isolate!important;
}
.st-key-source_option_upload > div,.st-key-source_option_camera > div{height:46px!important;min-height:46px!important;margin:0!important;padding:0!important;overflow:hidden!important}
.st-key-source_option_upload [data-testid="stFileUploader"],
.st-key-source_option_upload [data-testid="stFileUploader"] section,
.st-key-source_option_upload [data-testid="stFileUploaderDropzone"]{
 position:relative!important;display:block!important;width:100%!important;
 height:46px!important;min-height:46px!important;max-height:46px!important;
 margin:0!important;padding:0!important;overflow:hidden!important;
 border:0!important;background:transparent!important;box-shadow:none!important;
}
/* Keep Streamlit's native browse button as the functional click target. */
.st-key-source_option_upload [data-testid="stFileUploaderDropzone"] button{
 position:absolute!important;inset:0!important;z-index:2!important;
 display:block!important;width:100%!important;height:46px!important;min-height:46px!important;
 margin:0!important;padding:0!important;opacity:0!important;cursor:pointer!important;
 border:0!important;background:transparent!important;box-shadow:none!important;
}
.st-key-source_option_upload::before{
 content:"";position:absolute;inset:0;z-index:20;display:block;pointer-events:none;
 border-radius:11px;border:1px solid var(--line);box-sizing:border-box;background-color:#fff;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%231D6656' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 16V4'/%3E%3Cpath d='m7 9 5-5 5 5'/%3E%3Cpath d='M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2'/%3E%3C/svg%3E");
 background-repeat:no-repeat;background-size:15px 15px;background-position:calc(50% - 54px) center;
}
.st-key-source_option_upload::after{
 content:"Upload Image";position:absolute;left:calc(50% - 32px);top:50%;transform:translateY(-50%);
 z-index:21;pointer-events:none;color:var(--ink-soft);font-size:13px;font-weight:500;white-space:nowrap;line-height:1;
}
.st-key-source_option_upload [data-testid="stFileUploaderFile"],
.st-key-source_option_upload [data-testid="stFileUploaderFileName"],
.st-key-source_option_upload [data-testid="stFileUploaderDropzoneInstructions"],
.st-key-source_option_upload [data-testid="stFileUploader"] ul,
.st-key-source_option_upload [data-testid="stFileUploader"] small{display:none!important}
.st-key-source_option_camera button{
 display:flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;
 width:100%!important;height:46px!important;min-height:46px!important;max-height:46px!important;
 margin:0!important;border:0!important;border-radius:11px!important;
 background:var(--accent)!important;color:#fff!important;font-size:13px!important;font-weight:500!important;
 white-space:nowrap!important;box-shadow:0 4px 10px rgb(var(--accent-rgb) / .12)!important;
}
.st-key-source_option_camera button:hover{background:var(--accent-dark)!important;color:#fff!important}
/* More room below the dashed empty-state outline than above it. */
.st-key-results_panel .ready{min-height:110px!important;margin:10px 0 26px!important}
.st-key-results_panel [data-testid="stVerticalBlockBorderWrapper"]>div{padding-bottom:24px!important}

/* Visual tokens drawn from the Truverion website. */
:root {
  --website-mint: #e3efeb;
  --website-teal: #32b194;
  --website-lime: #e1fe3a;
  --website-font: "DM Sans", "Segoe UI", Arial, sans-serif;
  --ink: #080a09;
  --ink-soft: #222826;
  --muted: #52525c;
  --accent: #12705d;
  --accent-dark: #0b5647;
  --brand-green: var(--website-teal);
  --accent-rgb: 18 112 93;
  --surface: #f5faf8;
  --mint: #edf6f2;
  --line: #cbdcd5;
  --line-soft: #dce8e3;
}

html body .stApp,
html body [data-testid="stAppViewContainer"],
html body [data-testid="stMain"] {
  background: var(--website-mint) !important;
  font-family: var(--website-font) !important;
  color: var(--ink);
}
.stApp :is(.stMarkdown, button, label, input, textarea) {
  font-family: var(--website-font);
}


.stApp .demo-brandbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 4px 0 24px;
  border-bottom: 1px solid var(--line);
}
.stApp .demo-brand-logo { display: block; width: 230px; max-width: 100%; height: auto; }
.stApp .demo-brand-badge {
  padding: 8px 13px;
  border: 1px solid var(--line-soft);
  border-radius: 99px;
  background: var(--mint);
  color: var(--accent);
  font: 700 11px/1.4 var(--website-font);
  letter-spacing: .5px;
}

.truverion-hero {
  padding: clamp(26px, 4.5vw, 56px) 0 clamp(18px, 3vw, 30px);
}
.truverion-eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font: 500 11px/1.4 var(--website-font);
  text-transform: uppercase;
}
.truverion-eyebrow::before {
  content: "";
  width: 11px;
  height: 11px;
  flex: 0 0 11px;
  background:
    linear-gradient(var(--website-teal), var(--website-teal)) right top / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) right bottom / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) left bottom / 5px 5px no-repeat;
}
.stApp .truverion-hero h1 {
  margin: 9px 0 12px;
  padding: 0;
  color: var(--ink);
  font: 400 clamp(34px, 5.3vw, 66px)/1.02 var(--website-font);
  letter-spacing: -.055em;
  text-wrap: balance;
}
.stApp .truverion-hero p {
  margin: 0;
  max-width: 60ch;
  color: var(--muted);
  font: 400 clamp(15px, 1.6vw, 17px)/1.45 var(--website-font);
}


.stApp .truverion-hero h1 { font-weight: 650; letter-spacing: -.045em; }
.stApp :is(.status-label, .statlabel, .step-label, .section-kicker,
           .divider-label, .details-heading, .sample-caption) {
  font: 650 12px/1.4 var(--website-font) !important;
  letter-spacing: .04em !important;
  color: var(--muted) !important;
  overflow-wrap: anywhere;
}
.stApp :is(.panel-title, .document-card-title) {
  font: 650 18px/1.25 var(--website-font);
}
.stApp :is(.panel-description, .details-copy) { font-size: 13px; line-height: 1.45; }
.stApp :is(.panel-icon, .panel-title-icon) {
  background: var(--mint);
  color: var(--accent);
}

.stApp :is(.st-key-source_option_camera) button[kind="primary"] {
  height: 46px !important;
  min-height: 46px !important;
  border-radius: 12px !important;
  box-shadow: none !important;
}
.stApp :is(.st-key-source_option_camera) button p,
.stApp :is(.st-key-source_option_upload)::after {
  font: 500 14px/1.2 var(--website-font) !important;
}
.stApp :is(.st-key-source_option_upload)::before {
  border-radius: 12px !important;
  background-position: calc(50% - 56px) center !important;
}
.stApp :is(.st-key-source_option_upload)::after { left: calc(50% - 34px) !important; }
.stApp .stButton button[kind="primary"]:not(:is(.st-key-source_option_camera) button):not([class*="_sample_"] button) {
  border-radius: 999px !important;
}
</style>''', unsafe_allow_html=True)


def sample_path(n:int) -> Path:
    return ROOT / 'examples' / f'{n}.jpg'


def encode_image(data:bytes, bound:tuple[int,int]=(900,850)) -> str:
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert('RGB')
    im.thumbnail(bound)
    out=io.BytesIO()
    im.save(out,'JPEG',quality=87)
    return base64.b64encode(out.getvalue()).decode('ascii')


def annotate(data:bytes,rect:dict) -> bytes:
    im=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_COLOR)
    if im is None: return data
    x,y,w,h=(int(rect[k]) for k in ('x','y','w','h'))
    cv2.rectangle(im,(x,y),(x+w,y+h),(34,105,222),3)
    ok,buf=cv2.imencode('.jpg',im)
    return buf.tobytes() if ok else data


def metric_grid(items, columns:int) -> str:
    """Render compact, responsive SDK measurement cards."""
    grid_class = 'metric-grid-4' if columns == 4 else 'metric-grid-3'
    cards = ''.join(
        '<div class="metric-card">'
        f'<div class="label">{html.escape(str(label))}</div>'
        f'<div class="value">{html.escape(str(value))}</div>'
        '</div>'
        for label, value in items
    )
    return f'<div class="{grid_class}">{cards}</div>'


def pick_sample(n:int) -> None:
    st.session_state.source='sample'
    st.session_state.sample=n
    st.session_state.result=None
    st.session_state.result_image=None


for key,val in {'source':'sample','sample':1,'result':None,'result_image':None,'upload_digest':None,'camera_digest':None,'upload_version':0,'uploaded_bytes':None,'captured_bytes':None}.items():
    if key not in st.session_state:st.session_state[key]=val

# Style image-bearing native buttons, using only local user-supplied examples.
css=[]
for n in range(1,11):
    p=sample_path(n)
    if p.is_file():
        try:
            css.append(f'[class*="st-key-face_sample_{n}"] button{{background-image:url("data:image/jpeg;base64,{encode_image(p.read_bytes(),(320,320))}")!important}}')
        except (OSError,ValueError): pass
if css:
    st.markdown('<style>'+''.join(css)+'</style>',unsafe_allow_html=True)

logo_svg = (ROOT / "assets" / "truverion-logo.svg").read_bytes()
logo_data = base64.b64encode(logo_svg).decode("ascii")
st.markdown(
    f'''<div class="demo-brandbar">
        <img class="demo-brand-logo" src="data:image/svg+xml;base64,{logo_data}" alt="Truverion">
        <span class="demo-brand-badge">DEVELOPER PLAYGROUND&nbsp; • &nbsp;FACE SDK</span>
    </div>
    <section class="truverion-hero" aria-labelledby="demo-title">
        <div class="truverion-eyebrow">Identity verification technology</div>
        <h1 id="demo-title">Face Liveness Detection</h1>
        <p>Check a face image for signs of a presentation attack and inspect the liveness score.</p>
    </section>''',
    unsafe_allow_html=True,
)

info = sdk_info()
models_present = (ROOT / 'engine' / 'bin').is_dir()
license_configured = bool(os.environ.get('FL_LICENSE_KEY', '').strip()) or (ROOT / 'license.txt').is_file()
setup_message = None
if not info['installed']:
    engine_label = 'SDK not detected'
    setup_message = 'Add the vendor engine/ folder and install its native dependencies.'
elif not models_present:
    engine_label = 'Model files missing'
    setup_message = 'Restore the SDK model files in engine/bin.'
elif not license_configured:
    engine_label = 'Activation required'
    setup_message = 'Set FL_LICENSE_KEY or add your authorized license.txt to the project root, then restart Streamlit.'
else:
    try:
        initialize()
    except (LivenessError, RuntimeError):
        engine_label = 'Activation failed'
        setup_message = 'Check that your license is valid for this machine and that the native SDK dependencies are installed. Restart Streamlit after making changes.'
    else:
        engine_label = 'Liveness engine active'

engine_style = 'inactive' if setup_message else 'active'
status_grid_class = 'status-grid needs-setup' if setup_message else 'status-grid'
st.markdown(
    f'<div class="{status_grid_class}">'
    f'<div class="status-box {engine_style}"><div class="status-label">ENGINE STATUS</div><div class="status-value">{engine_label}</div></div>'
    '<div class="status-box"><div class="status-label">DETECTION MODE</div><div class="status-value">Single image</div></div>'
    '<div class="status-box"><div class="status-label">DEFAULT THRESHOLD</div><div class="status-value">0.50</div></div>'
    '<div class="status-box"><div class="status-label">RUNTIME</div><div class="status-value">Local SDK</div></div>'
    '</div>',unsafe_allow_html=True
)

if setup_message:
    with st.container(key='sdk_setup_help'), st.expander('SDK setup status and troubleshooting', expanded=True):
        st.markdown(setup_message)

def store_uploaded_image(widget_key):
    """Use the 1.py upload callback: store bytes then rotate the uploader key."""
    selected=st.session_state.get(widget_key)
    if selected is None:
        return
    st.session_state.uploaded_bytes=selected.getvalue()
    st.session_state.source='upload'
    st.session_state.result=None
    st.session_state.result_image=None
    st.session_state.upload_version=int(st.session_state.get('upload_version',0))+1


@st.dialog('Take a photo',width='large')
def camera_capture_dialog():
    """Camera dialog adapted from 1.py; keep selected bytes after the dialog closes."""
    st.markdown('**Capture a face photo**')
    st.caption('Position your face in the frame, then take the photo.')
    captured=st.camera_input('Camera preview',key='source_camera_dialog',label_visibility='collapsed')
    use,cancel=st.columns(2)
    with use:
        if st.button('Use this photo',type='primary',width='stretch',disabled=captured is None,key='use_camera_photo'):
            st.session_state.captured_bytes=captured.getvalue()
            st.session_state.source='camera'
            st.session_state.result=None
            st.session_state.result_image=None
            st.rerun()
    with cancel:
        if st.button('Cancel',width='stretch',key='cancel_camera'):
            st.rerun()


@st.fragment
def workspace():
    # Style the selected tile inside the fragment so selection updates without a page jump.
    selected_css = ''.join(
        f'[class*="st-key-face_sample_{n}"] button{{border:3px solid var(--brand-green)!important;box-shadow:0 0 0 2px var(--mint)!important}}'
        if st.session_state.source == 'sample' and st.session_state.sample == n else
        f'[class*="st-key-face_sample_{n}"] button{{border:1px solid var(--line)!important;box-shadow:none!important}}'
        for n in range(1, 11)
    )
    st.markdown('<style>'+selected_css+'</style>', unsafe_allow_html=True)
    # A two-card workflow with the selected preview on the right; the detailed result lives below.
    left,right=st.columns([1.04,.96],gap='large')
    with left:
        st.markdown('<div class="step-label">01 &nbsp; / &nbsp; CHOOSE YOUR PHOTO</div>',unsafe_allow_html=True)
        with st.container(border=True,key="sources_panel"):
            st.markdown('<div class="panel-title"><span class="panel-icon">▣</span> Image sources</div><div class="panel-description">Pick a sample or provide your own image.</div>',unsafe_allow_html=True)
            ucol,ccol=st.columns(2,gap='small')
            upload_widget_key=f"source_upload_{st.session_state.upload_version}"
            with ucol:
                with st.container(key='source_option_upload'):
                    st.file_uploader(
                        'Upload image',type=['jpg','jpeg','png','bmp','webp'],
                        label_visibility='collapsed',key=upload_widget_key,
                        accept_multiple_files=False,on_change=store_uploaded_image,
                        args=(upload_widget_key,)
                    )
            with ccol:
                with st.container(key='source_option_camera'):
                    if st.button('Open Camera',icon=':material/photo_camera:',type='primary',width='stretch',key='source_open_camera'):
                        camera_capture_dialog()

            st.markdown('<div class="divider-label">SAMPLE PHOTOS &nbsp; · &nbsp; CLICK TO SELECT</div>',unsafe_allow_html=True)
            st.markdown('<div style="height:4px"></div>',unsafe_allow_html=True)
            for row_index, start in enumerate((1,6)):
                cols=st.columns(5,gap='small')
                for i,col in enumerate(cols):
                    n=start+i
                    with col:
                        selected=st.session_state.source=='sample' and st.session_state.sample==n
                        st.button('Sample '+str(n),key=f'face_sample_{n}',type='secondary',disabled=not sample_path(n).is_file(),help=None,on_click=pick_sample,args=(n,),width='stretch')
                        st.markdown(f'<div class="sample-caption">{n:02d}</div>',unsafe_allow_html=True)
                if row_index == 0:
                    st.markdown('<div style="height:12px"></div>',unsafe_allow_html=True)
            missing=[str(n) for n in range(1,11) if not sample_path(n).is_file()]
            if missing: st.caption('To show all samples, keep your existing 1.jpg–10.jpg images in the examples folder.')
            st.markdown('<div style="height:8px"></div>',unsafe_allow_html=True)

    raw=None
    if st.session_state.source=='upload': raw=st.session_state.uploaded_bytes
    elif st.session_state.source=='camera': raw=st.session_state.captured_bytes
    elif st.session_state.source=='sample' and sample_path(st.session_state.sample).is_file(): raw=sample_path(st.session_state.sample).read_bytes()
    with right:
        st.markdown('<div class="step-label">02 &nbsp; / &nbsp; PREVIEW &amp; RUN CHECK</div>',unsafe_allow_html=True)
        with st.container(border=True,key="selected_panel"):
            st.markdown('<div class="panel-title"><span class="panel-icon">◉</span> Selected image</div><div class="panel-description">Check your photo before analyzing it.</div>',unsafe_allow_html=True)
            if raw:
                try:st.markdown('<div class="selected-frame"><img alt="Selected photo" src="data:image/jpeg;base64,'+encode_image(raw)+'"></div>',unsafe_allow_html=True)
                except Exception:
                    raw=None;st.error('This image could not be opened. Please choose another JPG or PNG.')
            else:st.markdown('<div class="selected-frame"><div class="selected-empty">No image selected yet.<br>Choose a sample, upload, or take a photo.</div></div>',unsafe_allow_html=True)
            threshold=st.slider('Spoof threshold',0.0,1.0,0.50,0.01,help='Threshold passed to the SDK.')
            if st.button('→  Run liveness check',type='primary',width='stretch',disabled=not bool(raw)):
                st.session_state.result=None
                try:
                    with st.spinner('Checking liveness…'):
                        st.session_state.result=analyze(raw,threshold)
                        st.session_state.result_image=raw
                except Exception as error:
                    st.error('Could not complete liveness analysis: '+str(error))

    st.markdown('<div class="step-label" style="margin-top:27px">03 &nbsp; / &nbsp; DETECTION RESULTS</div>',unsafe_allow_html=True)
    with st.container(border=True,key="results_panel"):
        result=st.session_state.result
        if result is None:
            st.markdown('<div class="panel-title"><span class="panel-icon">✓</span> Analysis output</div>',unsafe_allow_html=True)
            st.markdown('<div class="ready">Choose an image and run a liveness check to see the result, detected face, and technical measurements.</div>',unsafe_allow_html=True)
        else:
            status=str(result.get('result','UNKNOWN')).upper()
            pill='result-pill' if status=='REAL' else ('result-pill spoof' if status=='SPOOF' else 'result-pill other')
            score=result.get('liveness_score');score_text=f'{score:.4f}' if isinstance(score,(int,float)) else '—'
            milliseconds=result.get('processing_time_ms',0)
            c1,c2=st.columns([.45,.55],gap='large')
            face=result.get('face_rect');angles=result.get('angles')
            with c1:
                st.markdown('<div class="preview-tag">DETECTED FACE</div>',unsafe_allow_html=True)
                if st.session_state.result_image and face:
                    st.markdown('<div class="face-detect-frame"><img alt="Detected face" src="data:image/jpeg;base64,'+encode_image(annotate(st.session_state.result_image,face))+'"></div>',unsafe_allow_html=True)
                else:
                    st.markdown('<div class="face-detect-frame"><div class="selected-empty">Detected face preview unavailable.</div></div>',unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="result-right-section">', unsafe_allow_html=True)
                st.markdown(f'<div class="score-block"><div class="result-status"><div class="result-head">Liveness decision</div><span class="{pill}">{html.escape(status)}</span></div><div class="score-num">{score_text}</div><div class="score-hint">Liveness score · Threshold {float(result.get("threshold",threshold)):.2f} · {float(milliseconds):.1f} ms</div></div>',unsafe_allow_html=True)
                if face:
                    st.markdown('<div class="details-heading">Face coordinates</div>',unsafe_allow_html=True)
                    st.markdown(metric_grid([
                        ('X', face['x']),
                        ('Y', face['y']),
                        ('Width', face['w']),
                        ('Height', face['h']),
                    ], 4), unsafe_allow_html=True)
                if angles:
                    st.markdown('<div class="details-heading">Head pose</div>',unsafe_allow_html=True)
                    st.markdown(metric_grid([
                        ('Yaw', f'{angles["yaw"]:.2f}°'),
                        ('Roll', f'{angles["roll"]:.2f}°'),
                        ('Pitch', f'{angles["pitch"]:.2f}°'),
                    ], 3), unsafe_allow_html=True)
                st.markdown('<div style="height:16px" aria-hidden="true"></div>',unsafe_allow_html=True)
                with st.expander('View technical SDK response / JSON'):
                    response={'status':'ok','data':result}
                    st.json(response)
                    st.download_button('Download JSON',json.dumps(response,indent=2),file_name='truverion-liveness-result.json',mime='application/json')
                st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)

workspace()
st.markdown('<div class="footer"><span>TRUVERION · FACE LIVENESS PLAYGROUND</span><span>Powered by your installed liveness SDK</span></div>',unsafe_allow_html=True)
