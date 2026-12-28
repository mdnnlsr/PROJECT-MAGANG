from pathlib import Path
import os, html
import pandas as pd
import streamlit as st
import plotly.express as px
import zipfile
import tempfile

TOPIC_SOURCES = {1: ['pdrb_usaha', 'pdrb_pengeluaran'], 2: ['padi', 'jagung'], 3: ['ihk_csv', 'inflasi', 'ihk_jun', 'ihk_jul', 'ihk_ags', 'ihk_sep', 'ihk_okt', 'pihps'], 4: ['inv1', 'inv2', 'inv3'], 5: ['ekspor', 'impor', 'brs_impor'], 6: ['kerja_feb', 'kerja_mei', 'kerja_ags']}

st.set_page_config(page_title='POTRET PEREKONOMIAN JATIM DILIHAT DARI 6 ASPEK | 2026', layout='wide', page_icon='📊', initial_sidebar_state='expanded')
@st.cache_resource
def extract_dashboard_data(bundle: str, modified: int) -> Path:
    root = Path(tempfile.mkdtemp(prefix='jatim_dashboard_'))
    with zipfile.ZipFile(bundle) as archive:
        for member in archive.infolist():
            target = (root / member.filename).resolve()
            if not target.is_relative_to(root.resolve()):
                raise ValueError('Path dataset tidak valid.')
        archive.extractall(root)
    return root

bundle_path=Path(__file__).resolve().with_name('dashboard_data.zip')
if not bundle_path.is_file():
    st.error('File dashboard_data.zip belum tersedia. Upload file ini bersama app.py.')
    st.stop()
ROOT=extract_dashboard_data(str(bundle_path),bundle_path.stat().st_mtime_ns)
TOPICS={1:'01 Pertumbuhan dan Struktur Ekonomi',2:'02 Pertanian dan Kapasitas Produksi Pangan',3:'03 Inflasi, Harga Pangan dan Konsumsi',4:'04 Realisasi dan Struktur Investasi',5:'05 Kinerja Perdagangan Luar Negeri',6:'06 Ketenagakerjaan dan Kesejahteraan'}
NAMES=['Overview','Pertumbuhan ekonomi','Produksi pangan','Inflasi & harga pangan','Investasi','Ekspor-impor','Ketenagakerjaan','Kesimpulan Akhir']
COLORS=['#00847C', '#2563EB', '#7C3AED', '#D62F50', '#168341', '#0369A1']
px.defaults.color_discrete_sequence=COLORS
# Topic-aware palettes: accent, dark banner, pale canvas, soft accent, chart series.
THEMES = {
    0: ('#087E8B', '#075D68', '#E9EFF7', '#DCEEF1', ['#087E8B','#1658D1','#7835CB','#D42351','#00834A','#006BAB']),
    1: ('#1658D1', '#1743AA', '#E9EFF7', '#DCE8FF', ['#1658D1','#00834A','#7835CB','#D42351','#087E8B','#006BAB']),
    2: ('#00834A', '#006538', '#E9EFF7', '#D8F4E4', ['#00834A','#1658D1','#087E8B','#7835CB','#D42351','#006BAB']),
    3: ('#087E8B', '#075D68', '#E9EFF7', '#D4EFF2', ['#087E8B','#1658D1','#006BAB','#7835CB','#00834A','#D42351']),
    4: ('#7835CB', '#5725A2', '#E9EFF7', '#EADFFF', ['#7835CB','#00834A','#1658D1','#D42351','#087E8B','#006BAB']),
    5: ('#006BAB', '#00558A', '#E9EFF7', '#D9EDFF', ['#006BAB','#D42351','#00834A','#7835CB','#087E8B','#1658D1']),
    6: ('#D42351', '#A71940', '#E9EFF7', '#FFE0E8', ['#D42351','#1658D1','#00834A','#7835CB','#087E8B','#006BAB']),
    7: ('#164E8C', '#103964', '#E9EFF7', '#D9E9FB', ['#1658D1','#00834A','#087E8B','#7835CB','#006BAB','#D42351']),
    8: ('#1658D1', '#1743AA', '#E9EFF7', '#DCE8FF', ['#1658D1','#00834A','#D42351','#7835CB','#087E8B','#006BAB']),
}
SOURCE_TOPIC = {k:i for i, keys in TOPIC_SOURCES.items() for k in keys}

def topic_for_keys(keys, fallback):
    topics = {SOURCE_TOPIC[k] for k in keys if k in SOURCE_TOPIC}
    return next(iter(topics)) if len(topics)==1 else fallback

def topic_theme_css(i):
    accent,dark,bg,soft,_ = THEMES[i]
    return f'''<style>
    :root {{ --topic-accent:{accent}; --topic-dark:{dark}; --topic-bg:{bg}; --topic-soft:{soft}; }}
    [data-testid="stAppViewContainer"],.stApp {{background:var(--topic-bg);}}
    [data-testid="stHeader"] {{background:var(--topic-bg);}}
    .hero {{background:linear-gradient(115deg,var(--topic-dark),var(--topic-accent));}}
    .hero h1,.hero .eyebrow,.hero .sub,.hero p {{color:#FFFFFF!important;}}
    .kpi {{border-top:3px solid var(--topic-accent);background:linear-gradient(180deg,var(--topic-soft) 0%,#fff 52%);}}
    .kpi-value {{color:var(--topic-dark);}}
    .chart-id,.chart-insight b,.story-label {{color:var(--topic-dark);}}
    .source a {{color:var(--topic-dark)!important;text-decoration:underline;}}
    .analysis-copy {{color:#193243;font-size:15px;line-height:1.65;}}
    .analysis-copy a {{color:#17458C!important;text-decoration:underline;text-underline-offset:2px;font-weight:600;}}
    .analysis-copy p {{margin:0 0 12px;}}
    .analysis-copy h4 {{color:#193243;margin:15px 0 5px;font-size:16px;}}
    .analysis-copy .check {{background:#fff;border:1px solid #D7E3EB;border-radius:8px;padding:12px;margin:12px 0;}}
    .graph-color-key {{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;font-size:13px;color:#193243;margin:8px 0;}}
    .graph-color-key span {{display:inline-flex;align-items:center;gap:6px;}}
    .graph-color-key i {{display:inline-block;width:13px;height:13px;border-radius:2px;flex:none;}}

    .source,.kpi-label,.kpi-note,.question,.section-sub {{color:#435664;font-size:12px;}}
    .source .missing {{color:#8D3454;}}
    .chart-insight {{font-size:13px;line-height:1.5;}}
    .hero {{background:#fff!important;border:1px solid #dce5ef;border-left:5px solid var(--topic-accent);border-radius:13px;padding:20px 24px!important;margin-bottom:12px!important;box-shadow:0 3px 10px #122d4209;}}
    .hero h1,.hero p,.hero .sub,.hero .eyebrow {{color:#193243!important;}}
    .hero .eyebrow {{color:var(--topic-dark)!important;}}
    .panel-title {{font-size:17px!important;line-height:1.4!important;}}
    .question {{font-size:12px!important;line-height:1.4;}}
    .kpi-value {{font-size:clamp(27px,2.7vw,41px)!important;}}
    .kpi {{min-height:128px!important;box-shadow:0 2px 8px #132f420a;}}
    .chart-insight {{border-top:1px solid #dce5ef;}}
    .signal {{min-height:140px!important;}}
    .hero h1 {{font-size:28px!important;margin:3px 0 5px!important;}}
    .hero p {{font-size:13px!important;margin:4px 0!important;}}
    .kpi {{min-height:115px!important;}}
    .kpi-note {{line-height:1.4;}}
    .signal {{background:#fff;border:1px solid #d7e3ec;border-top:4px solid var(--signal);border-radius:10px;padding:14px 16px;min-height:166px;}}
    .signal-label {{font-size:12px;font-weight:700;color:#42576b;}}
    .signal-value {{font-size:clamp(22px,2vw,32px);font-weight:750;color:var(--signal);margin:6px 0;}}
    .signal-detail {{font-size:12px;color:#253b4d;line-height:1.5;}}
    .signal-period {{font-size:11px;color:#526578;margin-top:6px;}}
    .analytic-note {{font-size:12px;color:#263d50;line-height:1.45;padding:8px 12px;background:var(--topic-soft);border-radius:6px;}}
    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {{background:#fff;border-radius:12px;}}

    [data-testid="stMain"] :is(button,a,input):focus-visible {{outline:3px solid var(--topic-dark);outline-offset:3px;}}
    .section {{color:var(--topic-dark);}}
    .insight {{background:var(--topic-soft);border-left:4px solid var(--topic-accent);color:#193243;}}
    .insight b {{color:var(--topic-dark);}}
    [data-testid="stMain"] button[kind="primary"], [data-testid="stMain"] button[data-testid="stBaseButton-primary"] {{background:var(--topic-accent);border-color:var(--topic-accent);color:white;}}
    [data-testid="stMain"] button[kind="primary"] p,[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p {{color:white;}}
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] .stamp {{border-color:var(--topic-accent);color:var(--topic-dark);}}
    </style>'''

MONTHS=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober']
CSS='''<style>
:root{--ink:#193243;--muted:#61717c;--teal:#087e79;--line:#dce5e8;--bg:#f0f4f5;--nav:#102f40;}
[data-testid="stAppViewContainer"],.stApp{background:#f0f4f5;color:#193243;}
[data-testid="stHeader"]{background:rgba(240,244,245,.95);}
.block-container{max-width:1700px;padding:2.4rem 2.2rem 2rem;}
/* Sidebar: fixed number and text columns. No grid on Markdown paragraphs. */
[data-testid="stSidebar"]{background:#132f42;color:#e7f0f6;}
[data-testid="stSidebar"][aria-expanded="true"]{width:285px!important;min-width:285px!important;max-width:285px!important;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{background:#132f42;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2{color:#e7f0f6!important;}
[data-testid="stSidebar"] [data-testid="stButton"]{width:100%!important;margin:0!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button{
    position:relative!important;display:flex!important;align-items:center!important;
    justify-content:flex-start!important;width:100%!important;min-width:0!important;
    min-height:46px!important;height:auto!important;padding:9px 10px 9px 54px!important;
    box-sizing:border-box!important;border:1px solid transparent!important;border-radius:8px!important;
    background:transparent;color:#eef5fa!important;text-align:left!important;
    box-shadow:none!important;white-space:normal!important;transition:background .15s ease;
}
/* Streamlit wraps Markdown labels in flex containers; force ALL wrappers to fill the text column. */
[data-testid="stSidebar"] [data-testid="stButton"] button>div,
[data-testid="stSidebar"] [data-testid="stButton"] button div,
[data-testid="stSidebar"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stButton"] button p{
    display:block!important;position:static!important;width:100%!important;max-width:none!important;
    min-width:0!important;flex:1 1 auto!important;align-self:stretch!important;
    justify-content:flex-start!important;text-align:left!important;margin:0!important;padding:0!important;
    font-size:14px!important;font-weight:400;line-height:1.3!important;color:#eef5fa!important;
    white-space:normal!important;overflow-wrap:normal!important;word-break:normal!important;
}
/* Absolute badge anchored to the BUTTON, not to the centered Markdown label. */
[data-testid="stSidebar"] [data-testid="stButton"] button code{
    position:absolute!important;left:10px!important;top:50%!important;transform:translateY(-50%)!important;
    display:flex!important;align-items:center!important;justify-content:center!important;
    width:32px!important;height:32px!important;box-sizing:border-box!important;
    padding:0!important;margin:0!important;border:0!important;border-radius:7px!important;
    background:#29485d!important;color:#d5e6ef!important;font-family:inherit!important;
    font-size:12px!important;font-weight:500;line-height:1!important;white-space:nowrap!important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:#233f52!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"]{background:#305468!important;border-color:transparent!important;box-shadow:none!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] p,
[data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] p{font-weight:700!important;color:#fff!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] code,
[data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] code{background:#40647a!important;color:#fff!important;font-weight:700!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button:focus-visible{outline:2px solid #9dd9df!important;outline-offset:-2px;}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg{color:#dce8ed!important;}
/* Compact sidebar: the native collapse control occupies no vertical layout space.
   Only that control is positioned; all logos, title and navigation remain in flow. */
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{
    position:relative!important;padding-top:0!important;margin-top:0!important;
    justify-content:flex-start!important;scroll-padding-top:10px;
}
[data-testid="stSidebar"] > div:first-child{padding-top:0!important;}
[data-testid="stSidebar"] [data-testid="stSidebarHeader"]{
    position:relative!important;inset:auto!important;
    flex:0 0 0px!important;min-height:0!important;height:0!important;
    padding:0!important;margin:0!important;box-sizing:border-box!important;
    overflow:visible!important;z-index:5!important;background:transparent!important;
}
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] [data-testid="stSidebarCollapseButton"]{
    position:absolute!important;top:8px!important;right:8px!important;
    margin:0!important;padding:0!important;width:auto!important;height:auto!important;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{
    padding:10px 18px 20px!important;margin:0!important;box-sizing:border-box!important;
}
[data-testid="stSidebar"] .block-container{padding-top:10px!important;}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] .block-container{padding-top:0!important;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:7px!important;}
/* The identity is one block; no negative margins, fixed heights or overlay positioning. */
[data-testid="stSidebar"] :is([data-testid="stElementContainer"],.element-container,[data-testid="stMarkdown"],[data-testid="stMarkdownContainer"]):has(.jei-brand){
    position:relative!important;flex-shrink:0!important;height:auto!important;min-height:0!important;
    overflow:visible!important;margin:0!important;transform:none!important;
}
.jei-brand,.jei-brand *{box-sizing:border-box;}
.jei-brand{display:flow-root!important;text-align:left;padding:0 0 14px!important;margin:0!important;width:100%;container-type:inline-size;position:relative!important;}
.jei-logo-row{display:flex;align-items:center;justify-content:flex-start;gap:10px;margin:0 0 13px;width:calc(100% - 28px);max-width:185px;}
.jei-logo-tile{display:flex;align-items:center;justify-content:center;width:55px;height:40px;flex:0 1 55px;min-width:0;padding:0;background:transparent;border:0;border-radius:0;}
.jei-logo-tile img{display:block;width:100%;height:100%;object-fit:contain;object-position:center;max-width:100%;max-height:100%;}
.jei-brand-title{font-family:inherit;font-weight:800;color:#fff;line-height:1.10;letter-spacing:0;margin:0 0 9px;text-align:left;}
.jei-brand-title span{display:block;white-space:normal;overflow-wrap:normal;word-break:normal;}.jei-brand-title .jei-title-main{font-size:19px;font-weight:800;line-height:1.24;letter-spacing:.1px;margin:4px 0 8px;}
.jei-brand-title .jei-title-first{font-size:29px;font-size:clamp(20px,12.7cqi,30px);letter-spacing:-.25px;}
.jei-brand-title .jei-title-second{font-size:18px;font-size:clamp(12px,7.6cqi,18px);letter-spacing:.1px;margin-top:3px;}
.jei-brand-sub{font-size:10px;color:#b7d0df;line-height:1.5;letter-spacing:1px;text-align:left;text-transform:uppercase;}
.jei-nav-heading{display:block!important;position:static!important;width:100%;font-size:10px;line-height:16px!important;color:#b7d0df;font-weight:700;letter-spacing:1.3px;text-align:left;margin:17px 0 0!important;padding:0!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button{min-height:44px!important;}
.navfoot{color:#b7d0df;font-size:11px;line-height:1.5;text-align:left;padding:10px 0 0;margin-top:10px;}
.navfoot b{color:#dceaf2;font-size:10px;font-weight:650;letter-spacing:.4px;}
.navfoot .foot-separator{height:1px;background:#345266;margin:9px 0 8px;}
@media(max-width:640px){[data-testid="stSidebar"][aria-expanded="true"]{max-width:85vw!important;min-width:0!important;}}
.topbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;font-size:11px;color:#61717c;letter-spacing:1px;font-weight:650;}.stamp{letter-spacing:0;font-weight:400;background:white;border:1px solid #dce5e8;border-radius:6px;padding:6px 10px;}
.hero{background:linear-gradient(110deg,#174457,#145d5c);border-radius:10px;padding:24px 28px 25px;position:relative;overflow:hidden;color:white;}
.hero:after{content:'';position:absolute;width:280px;height:280px;border:1px solid #ffffff26;border-radius:50%;top:-150px;right:-75px;pointer-events:none;}
.eyebrow{font-size:10px;letter-spacing:2px;color:#a5dbd5;font-weight:700;}.hero h1{font-size:29px;line-height:1.25;color:white;margin:8px 0 10px;padding:0;}.hero p{font-size:14px;color:#d5e9e7;margin:0 0 6px;}.hero .sub{font-size:12px;color:#b8d6d7;}
.kpi{background:#fff;border:1px solid #dce5e8;border-top:3px solid #087e79;border-radius:8px;padding:13px 15px;min-height:105px;}.kpi-label{font-size:11px;color:#61717c;}.kpi-value{font-size:clamp(19px,1.85vw,27px);font-weight:750;line-height:1.2;color:#193243;margin:7px 0;overflow-wrap:anywhere;}.kpi-note{font-size:11px;color:#61717c;}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stVerticalBlock"][style*="border"]{background:#fff;border-radius:9px;}
[data-testid="stVerticalBlockBorderWrapper"]>div{border-color:#dce5e8!important;border-radius:9px!important;}
.chart-id{font-size:10px;color:#087e79;letter-spacing:1.4px;font-weight:700;margin-bottom:5px;}.panel-title{font-size:17px;line-height:1.35;font-weight:700;margin-bottom:5px;}.question{font-size:12px;color:#61717c;margin:2px 0 6px;}
.source{font-size:11px;line-height:1.6;color:#61717c;border-top:1px solid #e7edef;padding-top:9px;overflow-wrap:anywhere;}.source a{color:#08746f!important;text-decoration:underline;}.source .missing{color:#8D3454;}.chart-insight{border-top:1px solid #dce5e8;padding:11px 0 2px;font-size:13px;line-height:1.5;color:#193243;}.chart-insight b{font-size:10px;letter-spacing:1.2px;color:#087e79;display:block;margin-bottom:4px;}
.insight{padding:13px 17px;background:white;border-left:3px solid #087e79;border-radius:5px;font-size:13px;color:#53636a;line-height:1.55;}.section{font-size:19px;font-weight:700;color:#193243;margin:16px 0 2px;}.section-sub{font-size:12px;color:#61717c;}.story-label{font-size:10px;letter-spacing:1px;color:#087e79;font-weight:700;}.story-title{font-size:16px;font-weight:700;color:#193243;margin:5px 0;}.story-copy{font-size:13px;color:#53636a;line-height:1.5;}.footer{font-size:11px;color:#61737e;border-top:1px solid #d3dfe2;padding:12px 0;}
@media(max-width:760px){.block-container{padding:2rem 1rem 1rem}.hero{padding:20px}.hero h1{font-size:23px}.kpi-value{font-size:22px}}

/* JEI: shared left edge for logo, title and menu; no absolute brand positioning. */
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding:10px 10px 20px!important;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] > div:not([data-testid="stSidebarHeader"]):not([data-testid="stSidebarUserContent"]){padding-left:0!important;padding-right:0!important;}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"],
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"]{padding:0!important;margin:0!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button{padding:8px 6px 8px 42px!important;min-height:43px!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button code{left:5px!important;width:29px!important;height:29px!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button p{font-size:13px!important;line-height:1.3!important;}
.jei-brand{padding:0 0 8px!important;text-align:left!important;}
.jei-logo-row{margin:0 0 12px!important;}
.jei-brand-title .jei-title-first{font-size:28px;font-size:clamp(20px,11.5cqi,29px);}
.jei-brand-title .jei-title-second{font-size:18px;font-size:clamp(12px,7.4cqi,18px);}
.jei-nav-heading{margin:12px 0 3px!important;}
[data-testid="stMain"] .block-container{max-width:none;padding-left:1.25rem;padding-right:1.25rem;}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"] [data-testid="stVerticalBlock"][style*="border"]{background:#fff;border-radius:10px;}
[data-testid="stMain"] iframe[title="streamlit.components.v1.html"]{border:0!important;width:100%!important;display:block;}

/* Readable native widgets in the main panel, even when Streamlit Cloud uses a dark browser theme. */
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stWidgetLabel"] span,
[data-testid="stMain"] [data-testid="stWidgetLabel"] label,
[data-testid="stMain"] label[data-testid="stWidgetLabel"]{
  color:#193243!important;font-weight:600!important;opacity:1!important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] label p,
[data-testid="stMain"] [data-testid="stMultiSelect"] label p,
[data-testid="stMain"] [data-testid="stSlider"] label p,
[data-testid="stMain"] [data-testid="stRadio"] label p,
[data-testid="stMain"] [data-testid="stCheckbox"] label p{
  color:#193243!important;opacity:1!important;
}
[data-testid="stMain"] [data-baseweb="select"] > div{
  background:#FFFFFF!important;color:#193243!important;
  border-color:#AABBC9!important;border-radius:9px!important;
}
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="input"],
[data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="input"]{
  background:#FFFFFF!important;color:#193243!important;
}
[data-testid="stMain"] [data-baseweb="select"] input,
[data-testid="stMain"] [data-baseweb="select"] [role="combobox"],
[data-testid="stMain"] [data-baseweb="select"] [role="combobox"] div{
  color:#193243!important;background:transparent!important;
}
[data-testid="stMain"] [data-baseweb="select"] > div svg{
  color:#435664!important;fill:currentColor!important;
}
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="tag"]{
  background:var(--topic-dark,#193243)!important;color:#FFFFFF!important;
}
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="tag"] *,
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="tag"] svg{
  color:#FFFFFF!important;fill:currentColor!important;
}
[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMin"],
[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMax"],
[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stThumbValue"],
[data-testid="stMain"] [data-testid="stSlider"] [role="slider"] + div,
[data-testid="stMain"] [data-testid="stRadio"] label span{
  color:#193243!important;
}
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{
  color:#435664!important;
}
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="menu"][role="listbox"],
[role="listbox"][data-baseweb="menu"]{
  background:#FFFFFF!important;color:#193243!important;
}
[data-baseweb="popover"] [role="option"],
[role="listbox"] [role="option"]{
  background:#FFFFFF!important;color:#193243!important;
}
[data-baseweb="popover"] [role="option"] *,
[role="listbox"] [role="option"] *{color:#193243!important;}
[role="listbox"] [role="option"]:hover,
[role="listbox"] [role="option"][aria-selected="true"]{background:#E4EDF4!important;color:#193243!important;}
[data-testid="stMain"] [data-baseweb="select"] > div:focus-within{
  border-color:var(--topic-accent,#087e79)!important;
  box-shadow:0 0 0 2px color-mix(in srgb,var(--topic-accent,#087e79) 24%,transparent)!important;
}

@media(max-width:760px){[data-testid="stMain"] .block-container{padding-left:1rem;padding-right:1rem;}}
</style>'''
st.markdown(CSS,unsafe_allow_html=True)
@st.cache_data
def read_file(path,modified): return pd.read_csv(path)
@st.cache_data
def investment_raw(files):
    out=[]
    for path,modified in files:
        d=pd.read_csv(path,sep=';',encoding='utf-8-sig',decimal=',')
        d=d[d.provinsi.astype(str).str.strip().str.casefold().eq('jawa timur')].copy()
        d['triwulan']=d.periode.str.extract(r'Triwulan\s*(\d+)')[0].astype(int)
        d['tahun']=d.periode.str.extract(r'(\d{4})')[0].astype(int)
        for c in ['investasi_rp_juta','investasi_us_ribu','tki']:
            if not pd.api.types.is_numeric_dtype(d[c]):d[c]=pd.to_numeric(d[c].astype(str).str.replace(',','.',regex=False),errors='raise')
        out.append(d[d.tahun.eq(2026)])
    result=pd.concat(out,ignore_index=True)
    if result.empty or set(result.triwulan)!={1,2,3}:raise ValueError('Periksa tiga periode LKPM 2026.')
    return result

def data(topic,name):
    p=ROOT/TOPICS[topic]/'clean data'/name
    if not p.is_file() and topic==4 and name=='investasi_detail_2026.csv':
        files=sorted((ROOT/TOPICS[4]/'raw data').glob('*.csv'))
        if len(files)==3:
            # Agregasi raw LKPM dengan periode dan cakupan asli.
            return investment_raw(tuple((str(f),f.stat().st_mtime) for f in files))
    if not p.is_file():
        st.warning(f'File belum tersedia: {p.name}. Jalankan notebook Topik {topic:02d} (Run All) terlebih dahulu.');st.stop()
    d=read_file(str(p),p.stat().st_mtime).copy()
    if topic==1 and name=='pdrb_lapangan_usaha_2026.csv':
        d['kode_sektor']=d.kategori.str.extract(r'^([A-Z](?:,[A-Z])*)\s+',expand=False)
        d['kategori']=d.kategori.str.replace(r'^[A-Z](?:,[A-Z])*\s+','',regex=True).str.strip()
    return d
def fmt(v,n=2):
    if pd.isna(v):return '—'
    return f'{v:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')
def esc(s):return html.escape(str(s))
def neraca_label(v):
    if pd.isna(v):return 'Data tidak tersedia'
    return 'Defisit' if v<0 else ('Surplus' if v>0 else 'Seimbang')
def arah_selisih(v,unit='juta USD'):
    if pd.isna(v):return 'data tidak tersedia'
    return ('naik sebesar ' if v>0 else 'turun sebesar ' if v<0 else 'tetap, selisih ')+fmt(abs(v))+' '+unit
QUESTIONS=[
    'Bagaimana kondisi ekonomi Jawa Timur dan apa tantangannya?',
    'Bagaimana perkembangan output, struktur produksi, dan permintaan domestik?',
    'Bagaimana kapasitas produksi pangan dan posisi Jawa Timur secara nasional?',
    'Bagaimana perubahan harga konsumen dan komoditas pangan?',
    'Ke mana modal mengalir, dan bagaimana konsentrasi investasinya?',
    'Bagaimana dinamika ekspor, impor, dan neraca perdagangan?',
    'Bagaimana kondisi penyerapan pekerja, struktur pekerjaan dan kesenjangan wilayah?',
    'Bagaimana enam dimensi ekonomi dapat dibaca bersama?']
TRANSITIONS=[
    'Mulai dari ukuran ekonomi dan sektor pembentuk nilai tambah.',
    'Pertanian adalah salah satu sektor pembentuk PDRB. Selanjutnya lihat kapasitas produksi pangan.',
    'Produksi memberi konteks pasokan. Berikutnya amati harga yang dihadapi konsumen.',
    'Stabilitas harga memberi konteks ekonomi domestik. Selanjutnya lihat realisasi penanaman modal.',
    'Setelah melihat modal, amati arus perdagangan luar negeri.',
    'Kinerja perdagangan perlu dibaca bersama penyerapan tenaga kerja.',
    'Gabungkan seluruh temuan secara deskriptif tanpa mengklaim hubungan sebab-akibat.']
PAGE_TITLES = ['Ringkasan Kondisi Ekonomi Provinsi Jawa Timur 2026',
 'Gambaran Ekonomi Jatim Dilihat dari PDRB',
 'Produksi Padi dan Jagung Jawa Timur',
 'Inflasi dan Harga Pangan Jawa Timur',
 'Investasi Jawa Timur',
 'Ekspor dan Impor Jawa Timur',
 'Ketenagakerjaan Jawa Timur',
 'Potret dan Keterkaitan Indikator Ekonomi Jawa Timur']
PAGE_DESCRIPTIONS = ['Ringkasan enam dimensi ekonomi dengan periode observasi yang berbeda.',
 'Nilai PDRB, pertumbuhan ekonomi, dan bagian setiap sektor serta pengeluaran.',
 'Jumlah produksi padi dan jagung, peringkat provinsi, serta bagian Jawa Timur dari produksi Indonesia.',
 'Perubahan harga barang dan jasa serta harga pangan setiap bulan.',
 'Jumlah investasi menurut waktu, daerah, jenis modal, dan sektor usaha.',
 'Nilai ekspor, impor, selisih keduanya, serta bagian migas dan nonmigas.',
 'Jumlah pekerja, pengangguran, partisipasi kerja, dan jenis pekerjaan.',
 'Kesimpulan dari enam aspek perekonomian berdasarkan periode data masing-masing.']
def header(title,period,tag):
    global chart_no,current_period
    chart_no=0;current_period=period
    title=PAGE_TITLES[NAMES.index(page)]
    st.markdown(f'<div class="topbar"><span>POTRET PEREKONOMIAN JATIM DILIHAT DARI 6 ASPEK</span><span class="stamp">2026 · Periode data berbeda</span></div><div class="hero"><div class="eyebrow">{esc(tag)} / DATA JAWA TIMUR</div><h1>{esc(title)}</h1><p>{esc(PAGE_DESCRIPTIONS[NAMES.index(page)])}</p><div class="sub">Provinsi Jawa Timur · {esc(period)} · Data 2026</div></div>',unsafe_allow_html=True)


# Research basis for the explanatory text only (not rendered in the dashboard):
# PDRB definitions and accounting: https://jatim.bps.go.id/id/statistics-table/2/NDc5IzI%3D/-seri-2010--pdrb-menurut-lapangan-usaha--17-sektor--triwulanan.html
# PDRB components: https://sirusa.web.bps.go.id/metadata/indikator/8c844c41-7cb6-90ba-3398-7493bea201f2
# Agricultural units: https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html
# Agronomy: https://repository.pertanian.go.id/server/api/core/bitstreams/b5ae8da8-c4db-4d4d-ae65-8fc7a59a9f30/content
# Inflation: https://www.bi.go.id/id/fungsi-utama/moneter/inflasi/Default.aspx
# Regional context: https://www.bi.go.id/id/publikasi/laporan/lpp/Pages/Laporan-Perekonomian-Provinsi-Jawa-Timur-November-2026.aspx
# Investment location factors: https://ppid.bkpm.go.id/storage/file/pdf/1763458677_dkuespgISP.pdf
# Trade: https://www.bps.go.id/id/statistics-table/2/MTc1MyMy/nilai-ekspor-migasnonmigas.html
# Labor: https://sirusa.web.bps.go.id/sirusa/indikator/79826ec5-2b2c-e08c-859b-c86fe24036ee
# Skills gap: https://www.worldbank.org/en/country/indonesia/publication/indonesia-growth-and-jobs-report-running-faster-for-longer-structural-transformation-productivity-and-good-jobs

TOPIC_GUIDE = {
1: {
 'defs': [
  ('Perekonomian daerah', 'Kegiatan produksi, distribusi dan konsumsi barang serta jasa di suatu wilayah.'),
  ('Produk Domestik Regional Bruto (PDRB; rupiah)', 'Jumlah nilai tambah barang dan jasa yang dihasilkan oleh seluruh kegiatan ekonomi di Jawa Timur dalam suatu periode.'),
  ('PDRB atas dasar harga berlaku (ADHB; rupiah)', 'PDRB yang dihitung memakai harga pada tahun bersangkutan; digunakan untuk melihat nilai ekonomi dan pangsa sektor.'),
  ('PDRB atas dasar harga konstan (ADHK; rupiah)', 'PDRB yang dihitung memakai harga tahun dasar 2010; digunakan untuk mengukur perubahan kegiatan ekonomi secara riil.'),
  ('Pertumbuhan antartriwulan (QtQ; %)', 'Persentase perubahan ADHK terhadap triwulan sebelumnya. Positif berarti PDRB riil naik.'),
  ('Pertumbuhan tahunan (YoY; %)', 'Persentase perubahan ADHK terhadap triwulan yang sama tahun sebelumnya, bukan pertumbuhan setahun penuh.'),
  ('Lapangan usaha dan pangsa (% ADHB)', 'Lapangan usaha adalah kelompok kegiatan ekonomi. Pangsa = nilai ADHB komponen dibagi total ADHB, dikali 100%.'),
  ('Sumbangan pertumbuhan (poin persentase; pp)', 'Perubahan ADHK suatu komponen dibagi total ADHK periode sebelumnya, dikali 100%; tanda impor diperlakukan sebagai pengurang. Positif menambah pertumbuhan, negatif menguranginya.'),
  ('Perubahan laju pertumbuhan (pp)', 'Selisih dua persentase pertumbuhan. Dari 3% ke 2% berarti turun 1 poin persentase, bukan turun 1%.'),
  ('Konsumsi rumah tangga, LNPRT dan pemerintah', 'Pengeluaran akhir oleh rumah tangga, lembaga nonprofit yang melayani rumah tangga, dan pemerintah.'),
  ('Pembentukan Modal Tetap Bruto (PMTB)', 'Pembentukan aset tetap untuk produksi, seperti bangunan dan mesin; berbeda dari investasi yang dilaporkan melalui LKPM.'),
  ('Perubahan inventori', 'Bertambah atau berkurangnya persediaan barang dalam suatu periode.'),
  ('Ekspor dan impor dalam PDRB', 'Barang dan jasa yang keluar atau masuk Jawa Timur, termasuk antardaerah dan luar negeri. Impor menjadi pengurang dalam PDRB pengeluaran.')],
 'drivers': [
  ('Produksi dan produktivitas', 'Peningkatan nilai tambah riil sektor usaha dapat menaikkan PDRB.'),
  ('Konsumsi rumah tangga dan pemerintah', 'Peningkatan belanja dapat menaikkan permintaan barang dan jasa.'),
  ('Pembentukan aset tetap', 'Pembangunan pabrik, bangunan dan pembelian mesin dapat menambah kapasitas produksi.'),
  ('Perdagangan', 'Ekspor dapat menambah permintaan produksi, sedangkan impor memenuhi kebutuhan barang dari luar wilayah.')],
 'extra': 'Data pendukung yang diperlukan: pendapatan, belanja, jumlah pekerja, hasil produksi dan investasi fisik. Sumbangan PDRB adalah penjelasan akuntansi, bukan uji sebab-akibat.'
},
2: {
 'defs': [
  ('Pertanian dan pangan', 'Kegiatan menghasilkan bahan pangan; dashboard ini membahas padi dan jagung.'),
  ('Produksi padi (ton GKG)', 'Jumlah padi yang dipanen dalam bentuk gabah kering giling (GKG), sebelum diolah menjadi beras.'),
  ('Produksi jagung (ton JPK-KA 14%)', 'Jumlah jagung pipilan kering dengan kadar air 14%.'),
  ('Produksi bulanan (ton)', 'Jumlah hasil panen pada satu bulan.'),
  ('Produksi kumulatif atau agregat (ton)', 'Jumlah produksi dari awal sampai akhir rentang bulan terpilih.'),
  ('Kontribusi nasional (%)', 'Produksi Jawa Timur dibagi total produksi Indonesia pada periode yang sama, dikali 100%.'),
  ('Peringkat nasional', 'Urutan provinsi dari produksi tertinggi sampai terendah pada periode terpilih.'),
  ('Perubahan bulanan (MtM; %)', 'Persentase perubahan produksi terhadap bulan sebelumnya, dihitung sebagai (nilai saat ini / nilai sebelumnya − 1) × 100%.'),
  ('Bulan produksi tertinggi dan terendah', 'Bulan dengan jumlah produksi terbesar dan terkecil dalam rentang terpilih.')],
 'drivers': [
  ('Luas panen', 'Lahan yang dipanen lebih luas dapat menaikkan hasil produksi.'),
  ('Produktivitas', 'Hasil per hektare dipengaruhi antara lain oleh benih, pupuk, pengairan dan cara bertani.'),
  ('Musim dan cuaca', 'Jadwal tanam, hujan, kekeringan dan hama dapat memengaruhi waktu dan jumlah panen.'),
  ('Pasokan dan harga pangan', 'Panen yang lebih banyak dapat menambah pasokan; dampaknya pada harga juga dipengaruhi permintaan dan distribusi.')],
 'extra': 'Data pendukung yang diperlukan: luas panen, produktivitas, curah hujan, pengairan, jadwal panen dan stok pangan. Produksi saja tidak membuktikan penyebab perubahan panen.'
},
3: {
 'defs': [
  ('Inflasi dan deflasi', 'Inflasi adalah kenaikan harga barang dan jasa secara umum; deflasi adalah penurunannya.'),
  ('Indeks Harga Konsumen (IHK; poin indeks)', 'Indeks tingkat harga paket barang dan jasa yang dikonsumsi rumah tangga, dengan tahun dasar 2022 = 100. Bukan rupiah atau persentase.'),
  ('IHK kelompok pengeluaran (poin indeks)', 'Indeks tingkat harga suatu kelompok kebutuhan, seperti makanan, transportasi atau perawatan pribadi dan jasa lainnya.'),
  ('Perubahan bulanan (MtM; %)', 'Persentase perubahan IHK dibanding bulan sebelumnya. Inflasi umum MtM memakai IHK umum.'),
  ('Perubahan terhadap Januari (%)', 'Persentase perubahan IHK bulan terpilih dibanding Januari 2026. Ini berbeda dari MtM, YoY maupun inflasi tahun kalender resmi (YtD).'),
  ('Inflasi tahunan (YoY; %)', 'Persentase perubahan IHK terhadap bulan yang sama tahun sebelumnya.'),
  ('Perawatan pribadi dan jasa lainnya', 'Kelompok pengeluaran IHK yang antara lain mencakup produk perawatan diri, jasa perawatan pribadi dan emas perhiasan.'),
  ('Andil inflasi (poin persentase; pp)', 'Sumbangan suatu komoditas atau kelompok terhadap inflasi umum berdasarkan bobot dan perubahan harganya. Bukan persentase perubahan IHK kelompok.'),
  ('Harga komoditas (rupiah per satuan)', 'Harga barang pangan tertentu menurut satuan yang digunakan sumber data.'),
  ('Perubahan harga (%)', 'Persentase kenaikan atau penurunan harga pangan dibanding awal periode; bukan inflasi umum.')],
 'drivers': [
  ('Pasokan barang', 'Pasokan yang berkurang karena panen atau pengiriman terganggu dapat menaikkan harga.'),
  ('Permintaan', 'Permintaan yang naik tanpa tambahan pasokan dapat mendorong kenaikan harga.'),
  ('Biaya produksi dan distribusi', 'Harga bahan baku, transportasi, energi dan tarif dapat memengaruhi harga jual.'),
  ('Nilai tukar dan harga dunia', 'Perubahan kurs dan harga dunia dapat memengaruhi biaya barang impor, termasuk komoditas tertentu seperti emas.')],
 'extra': 'Data pendukung yang diperlukan: andil tiap komoditas, bobot IHK, stok, distribusi, harga produsen dan kurs. IHK kelompok tertinggi belum tentu memberi andil terbesar.'
},
4: {
 'defs': [
  ('Realisasi investasi (rupiah)', 'Nilai modal yang telah dilaporkan ditanamkan pada kegiatan usaha, bukan rencana investasi.'),
  ('Penanaman Modal Dalam Negeri (PMDN)', 'Penanaman modal oleh penanam modal dalam negeri dengan menggunakan modal dalam negeri.'),
  ('Penanaman Modal Asing (PMA)', 'Penanaman modal oleh penanam modal asing, baik sepenuhnya asing maupun bersama penanam modal dalam negeri.'),
  ('Agregat investasi (triliun rupiah)', 'Jumlah nilai investasi dari daerah, sektor, jenis modal dan triwulan terpilih.'),
  ('Sektor tujuan investasi', 'Bidang kegiatan usaha yang menerima investasi, misalnya industri makanan atau perumahan.'),
  ('Pangsa investasi (%)', 'Nilai investasi satu jenis modal, daerah atau sektor dibagi total investasi terpilih, dikali 100%.'),
  ('Porsi empat wilayah teratas (%)', 'Jumlah investasi empat daerah terbesar dibagi total investasi terpilih, dikali 100%.'),
  ('Laporan Kegiatan Penanaman Modal (LKPM)', 'Laporan pelaksanaan kegiatan investasi usaha; cakupannya berbeda dengan PMTB dalam PDRB.'),
  ('Cakupan wilayah dan sektor', 'Jumlah kabupaten/kota dan kategori usaha yang tercakup dalam data terpilih, bukan jumlah investor atau proyek.')],
 'drivers': [
  ('Infrastruktur', 'Akses jalan, pelabuhan dan listrik dapat memudahkan kegiatan usaha.'),
  ('Biaya dan tenaga kerja', 'Harga bahan baku, upah dan ketersediaan tenaga terampil dapat memengaruhi biaya usaha.'),
  ('Perizinan dan pembiayaan', 'Kejelasan aturan serta akses pembiayaan dapat memengaruhi keputusan investasi.'),
  ('Kapasitas produksi', 'Investasi dapat menambah kapasitas produksi dan kesempatan kerja, tergantung jenis serta waktu pelaksanaan proyek.')],
 'extra': 'Data pendukung yang diperlukan: jumlah proyek, jenis aset, perizinan, pembiayaan dan tenaga kerja terserap. Nilai LKPM saja tidak membuktikan pengaruh investasi pada PDRB.'
},
5: {
 'defs': [
  ('Perdagangan luar negeri', 'Kegiatan jual beli barang antara Jawa Timur dengan negara lain.'),
  ('Ekspor (juta USD)', 'Nilai barang yang dijual ke luar negeri dari Jawa Timur.'),
  ('Impor (juta USD)', 'Nilai barang yang masuk ke Jawa Timur dari luar negeri.'),
  ('Neraca perdagangan (juta USD)', 'Ekspor dikurangi impor. Positif berarti surplus, negatif berarti defisit, dan nol berarti seimbang.'),
  ('Minyak dan gas (migas) serta nonmigas', 'Migas mencakup minyak dan gas; nonmigas mencakup barang lainnya.'),
  ('Perubahan bulanan (MtM; %)', 'Persentase perubahan nilai ekspor atau impor terhadap bulan sebelumnya.'),
  ('Rasio ekspor terhadap impor (%)', 'Nilai ekspor dibagi impor, dikali 100%. Di bawah 100% berarti nilai impor lebih besar.'),
  ('Neraca kumulatif (juta USD)', 'Jumlah neraca perdagangan dari awal sampai akhir periode terpilih.'),
  ('USD (dolar Amerika Serikat)', 'Satuan nilai uang, bukan berat barang. 1 juta USD = 1.000.000 USD; 1 miliar USD = 1.000 juta USD.')],
 'drivers': [
  ('Permintaan luar negeri', 'Jika pembeli luar negeri membutuhkan lebih banyak barang, nilai ekspor dapat bertambah.'),
  ('Harga dan nilai tukar', 'Perubahan harga dunia dan kurs dapat memengaruhi nilai perdagangan serta biaya impor.'),
  ('Kebutuhan produksi dalam negeri', 'Kebutuhan mesin, energi dan bahan baku dapat meningkatkan impor serta mendukung produksi.'),
  ('Pengiriman dan aturan perdagangan', 'Biaya angkut, jalur pengiriman, tarif dan aturan perdagangan dapat memengaruhi ekspor dan impor.')],
 'extra': 'Data pendukung yang diperlukan: volume, harga per satuan, negara tujuan atau asal, kurs dan biaya angkut. Neraca barang luar negeri tidak sama dengan ekspor neto barang dan jasa dalam PDRB.'
},
6: {
 'defs': [
  ('Ketenagakerjaan', 'Kondisi penduduk usia kerja, angkatan kerja, pekerjaan dan pengangguran.'),
  ('Penduduk usia kerja (orang)', 'Penduduk berusia 15 tahun ke atas.'),
  ('Angkatan kerja (orang)', 'Penduduk usia kerja yang bekerja atau menganggur.'),
  ('Penduduk bekerja (orang)', 'Orang yang bekerja untuk memperoleh atau membantu memperoleh penghasilan, termasuk yang sementara tidak bekerja.'),
  ('Tingkat Pengangguran Terbuka (TPT; %)', 'Jumlah pengangguran dibagi angkatan kerja, dikali 100%. TPT 4% berarti sekitar 4 dari 100 orang angkatan kerja menganggur.'),
  ('Tingkat Partisipasi Angkatan Kerja (TPAK; %)', 'Jumlah angkatan kerja dibagi penduduk usia kerja, dikali 100%. Bukan persentase orang yang sudah bekerja.'),
  ('Pekerja formal dan informal', 'Formal mencakup karyawan/pegawai serta pengusaha dengan pekerja tetap dibayar. Informal antara lain pekerja mandiri, lepas dan keluarga tidak dibayar.'),
  ('Pekerja penuh dan paruh waktu', 'Pekerja penuh bekerja minimal 35 jam per minggu atau sementara tidak bekerja. Paruh waktu bekerja kurang dari 35 jam dan tidak mencari atau tidak bersedia menerima pekerjaan lain.'),
  ('Setengah pengangguran', 'Pekerja kurang dari 35 jam per minggu yang masih mencari atau bersedia menerima pekerjaan lain.'),
  ('Pangsa pekerja menurut sektor dan pendidikan (%)', 'Bagian pekerja dalam kategori sektor atau pendidikan dari seluruh penduduk bekerja.'),
  ('TPT menurut pendidikan (%)', 'Pengangguran dalam kelompok pendidikan tertentu dibagi angkatan kerja dalam kelompok pendidikan yang sama, dikali 100%.'),
  ('Perubahan TPT dan selisih TPAK (pp)', 'Selisih dua angka persentase, antarperiode survei atau antarkelompok.'),
  ('Relative Standard Error (RSE)', 'Ukuran ketidakpastian hasil survei. Tanda bintang (*) menandai angka yang perlu dibaca lebih hati-hati.')],
 'drivers': [
  ('Kesempatan kerja', 'Ketersediaan lowongan dan pertambahan pekerjaan dapat memengaruhi pengangguran.'),
  ('Pendidikan dan keahlian', 'Kesesuaian keahlian dengan kebutuhan usaha membantu akses pekerjaan.'),
  ('Struktur usaha dan daerah', 'Pertanian, industri dan jasa menyediakan jenis serta jumlah pekerjaan berbeda.'),
  ('Partisipasi kerja', 'Usia, pendidikan, tanggung jawab keluarga dan akses transportasi dapat memengaruhi partisipasi angkatan kerja.')],
 'extra': 'Data pendukung yang diperlukan: lowongan, PHK, upah, keterampilan dan penduduk usia kerja. TPAK tinggi tidak otomatis berarti TPT rendah.'
}}
def context(text):
    global current_period
    current_period=text
    st.caption('Data yang dipilih: '+text+' · 2026')
def section(s,sub=''):
    st.markdown(f'<div class="section">{esc(s)}</div>'+ (f'<div class="section-sub">{esc(sub)}</div>' if sub else ''),unsafe_allow_html=True)

def insight(s):
    global current_insight
    current_insight=s
    st.markdown(f'<div class="insight"><b>GAMBARAN SINGKAT</b> &nbsp;·&nbsp; {esc(s)}</div>',unsafe_allow_html=True)

def metric(label,value,note,*keys):
    i=topic_for_keys(keys,active_topic) if active_topic==0 else active_topic
    accent,dark,_,soft,_=THEMES[i]
    st.markdown(f'<div class="kpi" style="--topic-accent:{accent};--topic-dark:{dark};--topic-soft:{soft}"><div class="kpi-label">{esc(label)}</div><div class="kpi-value">{esc(value)}</div><div class="kpi-note">{esc(note)}</div></div>',unsafe_allow_html=True)

def kpis(items):
    for col,item in zip(st.columns(len(items)),items):
        with col:metric(*item)

def chart_reading(fig):
    title=fig.layout.title.text or ''
    traces=list(fig.data)
    parts=[]
    if ' • ' in title:
        raw_unit=title.split(' • ',1)[1]
    else:
        raw_unit=''
    unit=raw_unit if raw_unit in ('ton','triliun Rp','miliar Rp','juta USD','persen poin','juta orang','Rp per satuan komoditas','poin indeks (2022=100)') else ('%' if raw_unit=='%' else '')
    def shown(value):
        return fmt(value)+(unit if unit=='%' else (' '+unit if unit else ''))+(' ('+neraca_label(value)+')' if 'Neraca' in title and unit=='juta USD' else '')
    def extremes(values,labels):
        data=pd.to_numeric(pd.Series(list(values)),errors='coerce').dropna()
        if data.empty:return None
        hi=data.idxmax();lo=data.idxmin()
        long={m[:3]:m for m in MONTHS}
        labels=[long.get(x,x) for x in labels]
        if len(data)==1:return f'{labels[hi]}: {shown(data[hi])}'
        if data[hi]==data[lo]:return f'Semua nilai sama, yaitu {shown(data[hi])}'
        return f'Tertinggi: {labels[hi]} ({shown(data[hi])}). Terendah: {labels[lo]} ({shown(data[lo])})'
    for trace in traces:
        if trace.type=='pie':
            values=pd.Series(list(trace.values),dtype=float)
            if values.empty or values.sum()<=0:continue
            shares=100*values/values.sum()
            hi,lo=shares.idxmax(),shares.idxmin()
            return f'Bagian terbesar: {trace.labels[hi]} ({fmt(shares[hi])}%).'+(f' Bagian terkecil: {trace.labels[lo]} ({fmt(shares[lo])}%).' if hi!=lo else '')
        horizontal=getattr(trace,'orientation',None)=='h'
        values=trace.x if horizontal else trace.y
        labels=trace.y if horizontal else trace.x
        if values is None or labels is None:continue
        body=extremes(values,list(labels))
        if body:
            prefix=f'{trace.name}: ' if len(traces)>1 and trace.name else ''
            parts.append(prefix+body)
    return '. '.join(parts)+'.' if parts else 'Belum ada angka yang dapat dibandingkan.'

# Full category text remains in the underlying data and hover tooltip.
SHORT_LABELS = {
    '1. Pengeluaran Konsumsi Rumah Tangga':'Konsumsi rumah tangga',
    '2. Pengeluaran Konsumsi LNPRT':'Konsumsi LNPRT',
    '3. Pengeluaran Konsumsi Pemerintah':'Konsumsi pemerintah',
    '4. Pembentukan Modal Tetap Bruto':'PMTB (investasi fisik)',
    '5. Perubahan Inventori':'Perubahan inventori',
    '6. Ekspor Barang dan Jasa':'Ekspor barang & jasa',
    '7. Impor Barang dan Jasa':'Impor barang & jasa',
}

def horizontal_labels(fig):
    return list(dict.fromkeys(str(y) for t in fig.data if t.type=='bar' and t.orientation=='h' and t.y is not None for y in t.y))

FOCUS_JS = r"""
(function(){
 const gd=document.getElementById('{plot_id}');
 let locked=null, hovering=null;
 const status=document.getElementById('jei-status'), reset=document.getElementById('jei-reset'), focusSelect=document.getElementById('jei-select');
 const same=(a,b)=>a&&b&&a.curve===b.curve&&a.point===b.point;
 function fromEvent(e){
  const p=e&&e.points&&e.points[0]; if(!p)return null;
  return {curve:p.curveNumber,point:p.pointNumber??p.pointNumbers?.[0],label:String(p.label??(p.fullData.orientation==='h'?p.y:p.x)??p.fullData.name??'Data')};
 }
 function collect(){
  const marks=[];
  gd.querySelectorAll('.barlayer .trace,.scatterlayer .trace,.pielayer .trace').forEach(group=>{
   const data=group.__data__||[], first=data[0]||{};
   const curve=first.trace?.index??first.trace?._index??first.traceIndex??group.__data__?.trace?.index;
   group.querySelectorAll('g.point,path.point,.slice').forEach((el,j)=>{
    const d=el.__data__||{};
    const idx=d.trace?.index??curve;
    const point=d.i??d.pointNumber??d.pointIndex??j;
    if(idx!==undefined) marks.push({el,curve:idx,point});
   });
   // Scatter lines stay bright for the selected series; other series recede.
   group.querySelectorAll('.js-line,.js-fill').forEach(el=>{if(curve!==undefined)marks.push({el,curve,point:null});});
  });
  return marks;
 }
 function paint(){
  const active=locked||hovering, marks=collect();
  const found=active&&marks.some(m=>m.curve===active.curve&&(m.point===active.point||m.point===null));
  marks.forEach(m=>m.el.classList.toggle('jei-dim',!!found && !(m.curve===active.curve&&(m.point===active.point||m.point===null))));
  status.textContent=locked?'Fokus: '+locked.label:'';
  reset.disabled=!locked;
  if(!locked)focusSelect.value='';
 }
 function clear(){locked=null;hovering=null;paint();}
 gd.on('plotly_hover',e=>{hovering=fromEvent(e);paint();});
 gd.on('plotly_unhover',()=>{hovering=null;paint();});
 gd.on('plotly_click',e=>{const k=fromEvent(e);if(!k)return;locked=same(locked,k)?null:k;hovering=null;paint();if(locked)focusSelect.value=locked.curve+':'+locked.point;});
 gd.on('plotly_doubleclick',()=>{clear();});
 gd.on('plotly_afterplot',paint);
 gd.addEventListener('mouseleave',()=>{hovering=null;paint();});
 reset.addEventListener('click',clear);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')clear();});
 // Keyboard-accessible alternative to pointer selection.
 gd.data.forEach((t,c)=>{
  if(!['bar','scatter','pie'].includes(t.type))return;
  const cats=t.type==='pie'?t.labels:(t.orientation==='h'?t.y:t.x);
  if(!cats)return;
  Array.from(cats).forEach((v,i)=>{
   const o=document.createElement('option');o.value=c+':'+i;
   o.textContent=(t.name?t.name+' · ':'')+String(v);o.dataset.label=String(v);focusSelect.appendChild(o);
  });
 });
 focusSelect.addEventListener('change',()=>{if(!focusSelect.value){clear();return;}const [curve,point]=focusSelect.value.split(':').map(Number);locked={curve,point,label:focusSelect.selectedOptions[0].dataset.label};hovering=null;paint();});
 paint();
})();
"""

def interactive_html(fig,height,filename):
    # Shared Plotly library: each iframe sends only its chart, not another 4.7MB bundle.
    bg=fig.layout.paper_bgcolor or '#ffffff'
    body=fig.to_html(full_html=False,include_plotlyjs='app/static/plotly.min.js',default_width='100%',default_height=f'{height}px',config={'responsive':True,'displaylogo':False,'displayModeBar':'hover','scrollZoom':False,'toImageButtonOptions':{'format':'png','filename':filename,'scale':2}},post_script=FOCUS_JS)
    body=body.replace('<script charset="utf-8" src="app/static/plotly.min.js"></script>', '<script charset="utf-8" src="app/static/plotly.min.js" onerror="document.getElementById(&quot;jei-load-error&quot;).hidden=false"></script>')
    return ("""<!doctype html><html lang="id"><head><meta charset="utf-8"><style>
    html,body{margin:0;padding:0;background:#fff;color:#344956;font:12px Segoe UI,Arial,sans-serif;}
    .jei-tools{display:flex;align-items:center;justify-content:flex-end;gap:8px;min-height:30px;padding:0 3px 3px;box-sizing:border-box;}
    #jei-status{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;}
    #jei-select{max-width:34%;min-width:70px;background:white;border:1px solid #cad6df;border-radius:5px;padding:3px;color:#344956;font:inherit;}
    #jei-reset{background:white;border:1px solid #cad6df;border-radius:5px;padding:3px 8px;color:#193243;font:inherit;cursor:pointer;}
    #jei-reset:disabled{color:#6b7782;cursor:default;}
    .jei-dim{opacity:.18!important;}
    .legendtext,.legendtitletext{fill:#193243!important;color:#193243!important;}
    .barlayer .point,.scatterlayer .point,.pielayer .slice,.scatterlayer .js-line{transition:opacity .12s ease;}
    @media(prefers-reduced-motion:reduce){*{transition:none!important;}}
    </style></head><body><div class="jei-tools"><span id="jei-status" aria-live="polite"></span><select id="jei-select" aria-label="Pilih data untuk fokus"><option value="">Pilih fokus</option></select><button id="jei-reset" type="button" disabled>Reset</button></div><p id="jei-load-error" hidden>Grafik belum termuat. Silakan muat ulang halaman.</p>"""+body+'</body></html>').replace('background:#fff;color:#344956;',f'background:{bg};color:#344956;',1)

def render_focus_chart(fig,height,filename):
    # If someone uploads only app.py, native Plotly is
    # available without any external script, keeping all pages usable.
    ready=st.get_option('server.enableStaticServing') and (Path(__file__).resolve().parent/'static'/'plotly.min.js').is_file()
    if not ready:
        st.plotly_chart(fig,use_container_width=True,theme=None,config={'displaylogo':False,'responsive':True,'scrollZoom':False},key=f'native_{active_topic}_{chart_no}')
        return
    from streamlit.components.v1 import html as component_html
    component_html(interactive_html(fig,height,filename),height=height+40,scrolling=False)

def pct_change(a,b):
    return (b/a-1)*100 if pd.notna(a) and pd.notna(b) and a!=0 else float('nan')
def signed(v,suffix='%'):
    return ('+' if v>0 else '')+fmt(v)+suffix if pd.notna(v) else '—'
def signals(items):
    for col,(label,value,detail,period,i) in zip(st.columns(len(items)),items):
        with col:
            st.markdown(f'<div class="signal" style="--signal:{THEMES[i][0]}"><div class="signal-label">{esc(label)}</div><div class="signal-value">{esc(value)}</div><div class="signal-detail">{esc(detail)}</div><div class="signal-period">{esc(period)}</div></div>',unsafe_allow_html=True)

# Angka YoY dan penjelasan regional: BI, Laporan Perekonomian Provinsi Jawa Timur November 2026
# https://www.bi.go.id/id/publikasi/laporan/lpp/Pages/Laporan-Perekonomian-Provinsi-Jawa-Timur-November-2026.aspx
# Tambahan angka inflasi Januari (-0,20%): https://jatim.bps.go.id/id/statistics-table/2/MSMy/inflasi--m-to-m--jawa-timur--mei-2026.html
# Faktor umum inflasi: https://www.bi.go.id/id/fungsi-utama/moneter/inflasi/Default.aspx
# Analisis bulanan menggunakan data paket dashboard; pembanding utama adalah Q2 dan Q3.
ASPECT_LABELS = ['PDRB','Pertanian dan Pangan','Inflasi dan Harga Pangan','Investasi','Ekspor dan Impor','Ketenagakerjaan']
# Ringkasan disusun dari snapshot dataset 2026; tidak menghitung ulang seluruh
# topik saat navigasi. Sumber analisis ditautkan langsung pada klaim terkait.
BI_REPORT = 'https://www.bi.go.id/id/publikasi/laporan/lpp/Documents/Laporan%20Perekonomian%20Provinsi%20Jawa%20Timur%20November%202026.pdf'
BI_INFLASI = ('Bank Indonesia – Penyebab inflasi dan dampaknya', 'https://www.bi.go.id/id/fungsi-utama/moneter/inflasi/Default.aspx')
BI_REGIONAL = ('Bank Indonesia Jatim – Laporan Perekonomian November 2026', 'https://www.bi.go.id/id/publikasi/laporan/lpp/Pages/Laporan-Perekonomian-Provinsi-Jawa-Timur-November-2026.aspx')
def bi_ref(chapter, pages, pdf_page):
    return (f'BI Jatim, November 2026 – {chapter}, hlm. {pages}', BI_REPORT+f'#page={pdf_page}')

# References to consulted publications. Media reports explicitly identify the original agency.
BPS_ECON_OLD=('BPS Jatim, 5 Agustus 2026 – tabel PDRB pengeluaran', 'https://jatim.bps.go.id/id/statistics-table/2/NTk4IzI%3D/pdrb-atas-dasar-harga-konstan-jawa-timur--triwulan-iii-2025.html')
ECON_NEWS=('Lintas Nusantara, 9 November 2026 (mengutip rilis BPS Jatim)', 'https://nusantaradigital.online/2026/11/ekonomi-bisnis/ekonomi-jatim-tumbuh-582-persen-pada-triwulan-iii-2026-konsumsi-pemerintah-melonjak-1810-persen/')
ECON_ANTARA=('ANTARA, 7 November 2026 (keterangan BPS Jatim dan Pemprov)','https://jatim.antaranews.com/berita/1116375/ekonomi-jatim-tumbuh-583-persen-tertinggi-se-jawa')
PADI_NEWS=('ANTARA, 2 November 2026 (keterangan BPS Jatim)', 'https://jatim.antaranews.com/berita/1114411/bps-catat-realisasi-luas-panen-padi-jatim-capai-161-hektare')
PADI_TABLE=('BPS, tabel padi bulanan versi 1 Oktober 2026', 'https://www.bps.go.id/id/statistics-table/2/MjUwNiMy/produksi-padi-')
JAGUNG_NEWS=('Suara Surabaya, 29 September 2026 (keterangan DPKP Jatim)', 'https://www.suarasurabaya.net/kelanakota/2026/24-hektare-lahan-jagung-di-jatim-gagal-panen-akibat-kekeringan-ekstrem/')
IHK_JAN=('BPS Jatim, rilis IHK Januari, 2 Februari 2026','https://jatim.bps.go.id/id/pressrelease/2026/02/02/1546/inflasi-tahunan-provinsi-jawa-timur-januari-2026--sebesar-3-29-persen--inflasi-tertinggi-terjadi-di-sumenep-sebesar--5-06-persen.html')
IHK_FEB=('ANTARA, 2 Maret 2026 (keterangan BPS Jatim)','https://www.antaranews.com/berita/5447118/bps-jatim-cabai-hingga-beras-picu-inflasi-095-persen-pada-februari')
IHK_JUL=('BPS Jatim, rilis IHK Juli, 3 Agustus 2026','https://jatim.bps.go.id/id/pressrelease/2026/08/03/1577/tingkat-deflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-juli-2026-masing-masing-sebesar-0-26-persen-dan-1-48-persen.html')
IHK_JUL_NEWS=('ANTARA, 3 Agustus 2026 (keterangan BPS Jatim)','https://jatim.antaranews.com/berita/1087313/bps-bawang-merah-hingga-tomat-dorong-jatim-deflasi-026-persen')
IHK_OCT=('ANTARA, 2 November 2026 (keterangan BPS Jatim)','https://jatim.antaranews.com/berita/1114499/bps-catat-cabai-hingga-ikan-sebabkan-inflasi-jatim-007-persen')
BKPM_RELEASE=('BKPM, 19 Oktober 2026 – realisasi investasi Januari–September','https://www.bkpm.go.id/id/info/siaran-pers/dua-tahun-pemerintahan-presiden-prabowo-investasi-tembus-rp3-923-2-triliun-dan-serap-5-49-juta-tenaga-kerja')
TRADE_BPS=('BPS Jatim, 1 Oktober 2026 – ekspor impor Agustus','https://jatim.bps.go.id/id/pressrelease/2026/10/01/1589/ekspor-jawa-timur-agustus-2026-turun-2-49-persen-dan-impor-jawa-timur-agustus-2026-naik-7-99-persen-dibandingkan-agustus-2025.html')
TRADE_NEWS=('RRI, 4 Desember 2026 (keterangan BPS Jatim)','https://rri.co.id/surabaya/ekonomi/makro/2953348/ekspor-jatim-oktober-2026-naik-3317-persen')
TRADE_BALANCE=('Nawacita, 21 Desember 2026 – laporan ekonomi Jatim','https://nawacita.co/2026/12/21/ungguli-provinsi-lain-di-jawa-ekonomi-jatim-tumbuh-583-persen/')
LABOR_BPS=('BPS Jatim, 5 Agustus 2026 – Sakernas Mei','https://jatim.bps.go.id/id/pressrelease/2026/08/05/1582/jumlah-angkatan-kerja-di-jawa-timur-pada-mei-2026-mencapai-25-32-juta-orang-.html')
LABOR_NEWS=('Radar Surabaya Bisnis (data BPS Jatim)','https://radarsurabayabisnis.jawapos.com/industri-perdagangan/2611280006/pengangguran-di-jawa-timur-turun-jadi-360-persen-2436-juta-warga-kini-bekerja')

# Ringkasan: perhitungan dari data yang sama dengan grafik; sumber berita/kajian
# ditautkan tepat pada kalimat yang dijelaskannya. Bukan pengganti dataset.
BKPM_Q1=('BKPM – LKPM Triwulan I', 'https://data.go.id/dataset/dataset/data-realisasi-investasi-triwulan-i-tahun-2026')
BKPM_Q2=('BKPM – LKPM Triwulan II', 'https://data.bkpm.go.id/dataset-detail/data-realisasi-investasi-triwulan-ii-tahun-2026')
BKPM_Q3=('BKPM – LKPM Triwulan III', 'https://data.bkpm.go.id/dataset-detail/data-realisasi-investasi-triwulan-iii-tahun-2026')
BI_INVEST=bi_ref('Bab I §1.2.2', '7–8', 32)
IHK_AGS=('BRS IHK Agustus', 'https://jatim.bps.go.id/id/pressrelease/2026/09/01/1583/tingkat-inflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-agustus-2026-masing-masing-sebesar-0-34-persen-dan-1-82-persen.html')
DATA_LINKS={
    1:[
        ('PDRB 17 sektor (BPS)', 'https://jatim.bps.go.id/id/statistics-table/2/NDc5IzI%3D/-seri-2010--pdrb-menurut-lapangan-usaha--17-sektor--triwulanan.html'),
        ('PDRB pengeluaran (BPS)', 'https://jatim.bps.go.id/id/statistics-table/2/NTk4IzI%3D/pdrb-atas-dasar-harga-konstan-jawa-timur--triwulan-iii-2025.html')],
    2:[
        ('Produksi padi bulanan per provinsi (BPS)', 'https://www.bps.go.id/id/statistics-table/2/MjUwNiMy/produksi-padi-'),
        ('Produksi jagung bulanan per provinsi (BPS)', 'https://www.bps.go.id/id/statistics-table/2/MjUwNyMy/produksi-jagung-pipilan-kering-kadar-air-14-persen-menurut-provinsi-bulanan-.html')],
    3:[
        ('Inflasi bulanan (tabel BPS)', 'https://jatim.bps.go.id/id/statistics-table/2/MSMy/inflasi--m-to-m--jawa-timur--mei-2026.html'),
        ('BRS IHK Januari', IHK_JAN[1]),
        ('BRS IHK Februari', 'https://jatim.bps.go.id/id/pressrelease/2026/03/02/1555/februari-2026-terjadi-inflasi-year-on-year--y-on-y--provinsi-jawa-timur-sebesar-4-88-persen-.html'),
        ('BRS IHK Maret', 'https://jatim.bps.go.id/id/pressrelease/2026/04/01/1559/perkembangan-indeks-harga-konsumen-provinsi-jawa-timur-maret-2026.html'),
        ('BRS IHK April', 'https://jatim.bps.go.id/id/pressrelease/2026/05/04/1563/april-2026-inflasi-year-on-year--y-on-y--provinsi-jawa-timur-sebesar-2-85-persen.html'),
        ('BRS IHK Mei', 'https://jatim.bps.go.id/id/pressrelease/2026/06/02/1569/mei-2026-inflasi-year-on-year--y-on-y--provinsi-jawa-timur--sebesar-3-49-persen.html'),
        ('BRS IHK Juni', 'https://jatim.bps.go.id/id/pressrelease/2026/07/01/1574/tingkat-inflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-juni-2026-masing-masing-sebesar-0-30-persen-dan-1-74-persen.html'),
        ('BRS IHK Juli', IHK_JUL[1]),
        IHK_AGS,
        ('BRS IHK September', 'https://jatim.bps.go.id/id/pressrelease/2026/10/01/1588/tingkat-inflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-september-2026-masing-masing-sebesar-0-24-persen-dan-2-07-persen.html'),
        ('Harga pangan PIHPS – tabel pasar tradisional', 'https://www.bi.go.id/hargapangan/TabelHarga/PasarTradisionalDaerah')],
    4:[BKPM_Q1,BKPM_Q2,BKPM_Q3],
    5:[
        ('Nilai ekspor bulanan (BPS)', 'https://jatim.bps.go.id/id/statistics-table/2/NjA5IzI%3D/nilai-ekspor-jawa-timur--januari-2026.html'),
        ('Nilai impor bulanan (BPS)', 'https://jatim.bps.go.id/id/statistics-table/2/NjEwIzI%3D/nilai-impor-jawa-timur-menurut-kategori-migas-dan-non-migas-bulanan.html'),
        ('BRS perdagangan Agustus', TRADE_BPS[1])],
    6:[
        ('BRS Sakernas Februari', 'https://jatim.bps.go.id/id/pressrelease/2026/05/05/1564/jumlah-angkatan-kerja-di-jawa-timur-pada-februari-2026-mencapai-25-14-juta-orang-.html'),
        ('BRS Sakernas Mei', LABOR_BPS[1])]
}
ADDITIONAL_REFS={
    3:[('BRS IHK Oktober nasional – tabel provinsi (salinan PDF)','https://cdn.gnfi.net/goodstats/uploads/publications/files/2026/11/05/perkembangan-indeks-harga-konsumen-oktober-2026-VplZOUGzJF.pdf#page=9'),('IHK Oktober (ANTARA mengutip BPS)',IHK_OCT[1]),('Satuan harga komoditas (FAQ PIHPS)','https://www.bi.go.id/Hargapangan/Informasi/FAQ')],
    5:[('Rilis Oktober (RRI mengutip BPS)',TRADE_NEWS[1])],
    6:[('Sakernas Agustus – laporan BI, Bab V',BI_REPORT+'#page=110'),('Sakernas Agustus – data BPS dikutip Radar Surabaya',LABOR_NEWS[1])]
}
def dataset_links(topic):
    def links(rows):
        return ' &nbsp;·&nbsp; '.join(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(name)}</a>' for name,url in rows)
    primary=links(DATA_LINKS[topic])
    extra=('<div style="margin-top:6px"><b>Rujukan pendukung:</b> '+links(ADDITIONAL_REFS[topic])+'</div>') if topic in ADDITIONAL_REFS else ''
    st.markdown(f'<div class="source" style="margin:4px 0 10px;border-top:0;background:#fff;border:1px solid #C6D4E3;padding:10px 14px;border-radius:9px;font-size:13px;line-height:1.8;color:#263F56"><b>Sumber data:</b> {primary}{extra}</div>',unsafe_allow_html=True)


def go(name):st.session_state["page"]=name

# Tampilan terfokus; tema, sumber, data, dan navigasi asli dipertahankan.
import plotly.graph_objects as pg
import textwrap
MUTED='#416A9B'; POS='#00834A'; NEG='#D42351'; BLUE='#1658D1'; TEAL='#087E8B'; INK='#162E43'
CHART_BG='#F7F9FD'; GRID='#CFDBE8'; BORDER='#C6D4E3'; INFLATION='#D42351'; DEFLATION='#1658D1'
Q_LABELS={1:'Triwulan I',2:'Triwulan II',3:'Triwulan III'}
def header(title,period,tag=None):
    global chart_no
    chart_no=0
    st.markdown(f'<div class="hero"><h1>{esc(title)}</h1><p>{esc(PAGE_DESCRIPTIONS[NAMES.index(page)])}</p><div class="sub">Jawa Timur · {esc(period)} 2026</div></div>',unsafe_allow_html=True)
DEFINITIONS={
    1:[
        ('Gambaran ekonomi Jawa Timur','Kondisi kegiatan ekonomi di Jawa Timur yang dilihat dari nilai produksi barang dan jasa, pertumbuhan ekonomi, serta peran sektor usaha dan pengeluaran.'),
        ('Produk Domestik Regional Bruto (PDRB)','Jumlah nilai tambah bruto yang dihasilkan seluruh kegiatan ekonomi di suatu wilayah selama periode tertentu.'),
        ('PDRB atas dasar harga berlaku (ADHB)','PDRB yang dihitung dengan harga pada periode berjalan. Digunakan untuk melihat besarnya ekonomi dan bagian setiap sektor.'),
        ('PDRB atas dasar harga konstan (ADHK)','PDRB yang dihitung dengan harga tahun dasar 2010. Digunakan untuk melihat perubahan kegiatan ekonomi tanpa pengaruh perubahan harga.'),
        ('Pertumbuhan ekonomi','Persentase perubahan PDRB ADHK. Pertumbuhan antartriwulan membandingkan dengan triwulan sebelumnya, sedangkan pertumbuhan tahunan membandingkan dengan triwulan yang sama tahun sebelumnya.'),
        ('Lapangan usaha dan bagian PDRB','Lapangan usaha adalah kelompok kegiatan ekonomi. Bagian PDRB adalah nilai ADHB suatu sektor dibandingkan total ADHB Jawa Timur, dalam persen.'),
        ('Sumbangan pertumbuhan','Besarnya sumbangan perubahan PDRB ADHK suatu sektor atau komponen pengeluaran terhadap pertumbuhan ekonomi total. Satuannya poin persentase (pp). Nilai positif menambah pertumbuhan dan nilai negatif mengurangi pertumbuhan.'),
        ('Konsumsi rumah tangga','Pengeluaran rumah tangga untuk memperoleh barang dan jasa guna memenuhi kebutuhan sehari-hari.'),
        ('Pembentukan Modal Tetap Bruto (PMTB)','Investasi fisik berupa penambahan aset tetap yang digunakan dalam kegiatan produksi, seperti bangunan dan mesin, setelah dikurangi pelepasan aset tetap.'),
        ('Ekspor dalam PDRB','Nilai barang dan jasa yang dijual ke luar Jawa Timur, baik ke provinsi lain maupun ke luar negeri.'),
        ('Satuan rupiah','T berarti triliun rupiah. Satu triliun rupiah sama dengan seribu miliar rupiah.')
    ],
    2:[
        ('Pertanian dan pangan','Kegiatan menghasilkan bahan pangan melalui budidaya pertanian. Topik ini membahas hasil produksi padi dan jagung di Jawa Timur.'),
        ('Produksi padi','Jumlah hasil panen padi dalam bentuk gabah kering giling (GKG), yaitu gabah yang sudah dikeringkan dan siap digiling menjadi beras. Satuannya ton.'),
        ('Produksi jagung','Jumlah hasil panen jagung berupa pipilan kering dengan kadar air 14 persen. Satuannya ton.'),
        ('Produksi bulanan dan triwulanan','Jumlah hasil produksi dalam satu bulan atau penjumlahan produksi selama tiga bulan dalam satu triwulan.'),
        ('Total produksi','Penjumlahan produksi suatu komoditas selama periode Januari hingga Oktober 2026.'),
        ('Peringkat nasional','Urutan 38 provinsi berdasarkan total produksi komoditas pada periode yang sama, dari jumlah terbesar hingga terkecil.'),
        ('Bagian produksi nasional','Persentase produksi suatu komoditas di Jawa Timur terhadap total produksi komoditas yang sama di Indonesia pada periode yang sama.'),
        ('Perubahan produksi antartriwulan','Persentase perubahan jumlah produksi dari suatu triwulan ke triwulan berikutnya. Nilai positif menunjukkan kenaikan dan nilai negatif menunjukkan penurunan.'),
        ('Satuan produksi','Ribu ton berarti seribu ton dan juta ton berarti satu juta ton.')
    ],
    3:[
        ('Inflasi dan harga pangan','Perubahan tingkat harga barang dan jasa yang dikonsumsi rumah tangga, serta perubahan harga bahan pangan tertentu yang dibeli masyarakat.'),
        ('Indeks Harga Konsumen (IHK)','Indeks yang menunjukkan tingkat harga paket barang dan jasa konsumsi rumah tangga dibandingkan tahun dasar 2022 = 100. IHK dinyatakan dalam poin indeks, bukan rupiah atau persen.'),
        ('IHK umum dan IHK kelompok pengeluaran','IHK umum mencakup seluruh kelompok barang dan jasa konsumsi. IHK kelompok pengeluaran mengukur tingkat harga pada kelompok tertentu, seperti makanan atau transportasi.'),
        ('Inflasi dan deflasi bulanan','Persentase perubahan IHK umum dibandingkan bulan sebelumnya. Inflasi berarti tingkat harga umum meningkat, sedangkan deflasi berarti tingkat harga umum menurun.'),
        ('Perubahan IHK sejak Januari','Persentase perubahan IHK Oktober terhadap IHK Januari 2026. Ini bukan inflasi bulanan atau inflasi tahun kalender resmi.'),
        ('Harga pangan','Harga komoditas pangan yang tercatat dalam Pusat Informasi Harga Pangan Strategis (PIHPS). Satuannya rupiah per kilogram untuk bahan pangan yang ditampilkan dan rupiah per liter untuk minyak goreng.'),
        ('Perubahan harga pangan','Persentase selisih harga pada pengamatan Oktober dibandingkan pengamatan Januari. Angka ini menunjukkan perubahan harga komoditas, bukan inflasi umum.'),
        ('Periode harga pangan','Harga yang ditampilkan adalah harga pada tanggal pengamatan awal setiap bulan, bukan rata-rata harga sepanjang bulan.')
    ],
    4:[
        ('Realisasi investasi','Nilai modal yang benar-benar telah dilaporkan ditanamkan untuk kegiatan usaha di Jawa Timur melalui Laporan Kegiatan Penanaman Modal (LKPM), bukan nilai rencana penanaman modal.'),
        ('Penanaman Modal Dalam Negeri (PMDN)','Kegiatan penanaman modal oleh penanam modal dalam negeri dengan menggunakan modal dalam negeri.'),
        ('Penanaman Modal Asing (PMA)','Kegiatan penanaman modal oleh penanam modal asing, baik menggunakan modal asing sepenuhnya maupun bersama penanam modal dalam negeri.'),
        ('Total realisasi investasi','Jumlah nilai realisasi PMDN dan PMA selama periode yang ditampilkan, dalam triliun rupiah.'),
        ('Bagian PMDN dan PMA','Persentase nilai masing-masing jenis modal terhadap total realisasi investasi Jawa Timur pada periode yang sama.'),
        ('Peringkat nasional','Urutan provinsi berdasarkan total realisasi investasi pada periode yang sama, dari nilai terbesar hingga terkecil.'),
        ('Investasi menurut daerah dan sektor','Nilai investasi yang dikelompokkan berdasarkan kabupaten atau kota lokasi proyek dan bidang usaha tujuan investasi.'),
        ('Perubahan investasi antartriwulan','Selisih atau persentase perubahan realisasi investasi dibandingkan triwulan sebelumnya. Selisih nilai dinyatakan dalam triliun rupiah, sedangkan perubahan relatif dinyatakan dalam persen.')
    ],
    5:[
        ('Ekspor dan impor','Kegiatan perdagangan barang antara Jawa Timur dan luar negeri yang tercatat dalam statistik perdagangan BPS.'),
        ('Nilai ekspor','Nilai barang yang dikirim ke luar negeri, dinyatakan dalam dolar Amerika Serikat (USD).'),
        ('Nilai impor','Nilai barang yang didatangkan dari luar negeri, dinyatakan dalam dolar Amerika Serikat (USD).'),
        ('Total ekspor dan impor','Penjumlahan nilai ekspor atau nilai impor dari Januari hingga Oktober 2026.'),
        ('Neraca perdagangan','Selisih antara nilai ekspor dan nilai impor. Bukan ukuran keuntungan usaha atau utang.'),
        ('Surplus dan defisit perdagangan','Surplus terjadi ketika nilai ekspor lebih besar daripada impor. Defisit terjadi ketika nilai impor lebih besar daripada ekspor.'),
        ('Migas dan nonmigas','Migas mencakup minyak dan gas bumi, sedangkan nonmigas mencakup barang di luar kelompok minyak dan gas. Neraca masing-masing kelompok dihitung dari ekspor dikurangi impor kelompok tersebut.'),
        ('Satuan nilai perdagangan','USD adalah dolar Amerika Serikat. Juta USD berarti juta dolar AS dan satu miliar USD sama dengan seribu juta USD.')
    ],
    6:[
        ('Ketenagakerjaan','Kondisi penduduk usia kerja dalam hubungannya dengan kegiatan bekerja, pengangguran, dan partisipasi dalam pasar kerja.'),
        ('Penduduk usia kerja','Penduduk berusia 15 tahun ke atas.'),
        ('Angkatan kerja','Penduduk usia kerja yang bekerja, memiliki pekerjaan tetapi sementara tidak bekerja, atau termasuk pengangguran.'),
        ('Penduduk bekerja','Penduduk yang melakukan kegiatan ekonomi untuk memperoleh atau membantu memperoleh pendapatan paling sedikit satu jam dalam seminggu terakhir, termasuk orang yang sementara tidak bekerja tetapi masih memiliki pekerjaan.'),
        ('Tingkat Pengangguran Terbuka (TPT)','Persentase jumlah pengangguran terhadap seluruh angkatan kerja, bukan terhadap seluruh penduduk.'),
        ('Tingkat Partisipasi Angkatan Kerja (TPAK)','Persentase jumlah angkatan kerja terhadap seluruh penduduk usia kerja.'),
        ('Pekerja formal dan informal','Pekerja formal meliputi buruh, karyawan, pegawai, dan pengusaha yang dibantu buruh tetap atau dibayar. Pekerja informal mencakup pekerja mandiri, pengusaha yang dibantu buruh tidak tetap atau tidak dibayar, pekerja bebas, serta pekerja keluarga atau tidak dibayar. Persentasenya dihitung dari seluruh penduduk bekerja.'),
        ('Bagian pekerja menurut sektor','Persentase penduduk yang bekerja di suatu sektor usaha terhadap seluruh penduduk bekerja di Jawa Timur.'),
        ('TPT menurut wilayah dan pendidikan','Persentase pengangguran terhadap angkatan kerja di wilayah atau kelompok pendidikan yang bersangkutan, bukan terhadap seluruh penduduk pada kelompok tersebut.'),
        ('Tanda bintang','Angka survei bertanda bintang memiliki ketidakpastian yang tinggi sehingga perlu ditafsirkan dengan hati-hati.')
    ]
}
def glossary(topic):
    with st.expander('Pengertian topik dan indikator'):
        for name,desc in DEFINITIONS[topic]:st.markdown(f'**{name}** — {desc}')
def note(msg):st.markdown(f'<div class="analytic-note">{esc(msg)}</div>',unsafe_allow_html=True)
def direct_ref(ref):
    name,url=ref
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(name)}</a>'
def summary(topic,period,rows):
    section('Ringkasan Umum',period)
    with st.container(border=True):
        parts=[]
        for label,body,refs in rows:
            link=(' <span style="font-size:13px">('+ ' · '.join(direct_ref(x) for x in refs)+')</span>') if refs else ''
            parts.append(f'<p><strong>{esc(label)}.</strong> {esc(body)}{link}</p>')
        st.markdown('<div class="analysis-copy">'+''.join(parts)+'</div>',unsafe_allow_html=True)
def panel(fig,title,scope,unit,reading,height=320,horizontal=False,featured=False):
    global chart_no
    chart_no+=1
    accent,dark,_,soft,palette=THEMES[active_topic]
    with st.container(border=True):
        st.markdown(f'<div class="panel-head{' panel-head-featured' if featured else ''}"><div class="panel-title">{esc(title)}</div><div class="question">{esc(scope)} · {esc(unit)}</div></div>',unsafe_allow_html=True)
        fig.update_layout(template='plotly_white',title=None,height=height,margin=dict(l=12,r=52,t=62,b=50),paper_bgcolor='#FFFFFF',plot_bgcolor=CHART_BG,font=dict(family='Segoe UI, Arial, sans-serif',size=14,color=INK),legend=dict(orientation='h',yanchor='bottom',y=1.015,xanchor='left',x=0,font=dict(color=INK,size=13),bgcolor='#FFFFFF',title_text=''),showlegend=True,hoverlabel=dict(bgcolor='#153549',font_color='#FFFFFF'),separators=',.',hovermode='closest',bargap=.29)
        if any(t.type=='pie' for t in fig.data):
            fig.update_layout(legend=dict(orientation='h',yanchor='top',y=-.04,x=0,font=dict(color=INK,size=13)),margin=dict(l=16,r=16,t=12,b=58))
        else:
            fig.update_xaxes(automargin=True,showgrid=horizontal,gridcolor=GRID,tickfont=dict(size=13,color=INK),zerolinecolor='#95A8BA',tickangle=0)
            fig.update_yaxes(automargin=True,showgrid=not horizontal,gridcolor=GRID,tickfont=dict(size=13,color=INK),zerolinecolor='#95A8BA')
        if horizontal:
            labels=list(dict.fromkeys(str(y) for t in fig.data if t.type=='bar' and t.y is not None for y in t.y))
            if labels:
                wrapped=['<br>'.join(textwrap.wrap(v,38,break_long_words=False,break_on_hyphens=False)) for v in labels]
                fig.update_yaxes(tickmode='array',tickvals=labels,ticktext=wrapped)
                fig.update_layout(height=max(height,100+sum(max(38,17*(v.count('<br>')+1)+15) for v in wrapped)))
                height=fig.layout.height
        for t in fig.data:
            if t.type in ('bar','scatter','pie'):t.update(showlegend=True)
            if t.type=='bar':
                t.update(textangle=0,cliponaxis=False,textfont=dict(color=INK,size=12),marker_line_width=0)
                if t.textposition=='inside':t.update(insidetextfont=dict(color='#FFFFFF',size=12))
            if t.type=='scatter':t.update(cliponaxis=False,textfont=dict(color=INK,size=12))
        render_focus_chart(fig,height,f'Jatim_2026_{active_topic:02d}_{chart_no:02d}')
        st.markdown(f'<div class="chart-insight"><b>KETERANGAN GRAFIK</b>{esc(reading)}</div>',unsafe_allow_html=True)
def twos(left,right):
    for col,fn in zip(st.columns(2,gap='medium'),(left,right)):
        with col:fn()
def unit_label(v,unit,n=2):
    value=fmt(v,n)
    if unit=='%':return value+'%'
    if unit=='poin persentase':return value+' pp'
    if unit=='triliun Rp':return ('-Rp'+fmt(abs(v),n) if v<0 else 'Rp'+value)+' T'
    if unit=='juta USD':return value+' jt USD'
    if unit.startswith('Rp/'):return 'Rp'+value+'/'+unit.split('/',1)[1]
    if unit=='Rp per satuan':return 'Rp'+value
    if unit=='poin indeks':return value+' poin'
    return value+(' '+unit if unit else '')
def axis_label(unit):
    return {'poin persentase':'Poin persentase (pp)','triliun Rp':'Triliun rupiah (T)','juta USD':'Juta USD (dolar AS)','%':'Persen (%)','poin indeks':'Poin indeks','Rp per satuan':'Rupiah per satuan komoditas'}.get(unit,unit)
def vbars(x,y,name,color,unit='',n=2,peak=False):
    vals=list(y); f=pg.Figure()
    if peak:
        i=vals.index(max(vals))
        for label,select,c in [('Bulan lainnya',[k for k in range(len(vals)) if k!=i],MUTED),('Produksi tertinggi',[i],color)]:
            f.add_bar(x=[x[k] for k in select],y=[vals[k] for k in select],name=label,marker_color=c,text=[unit_label(vals[k],unit,n) for k in select],textposition='outside',hovertemplate='%{x}<br>%{y:,.2f} '+unit+'<extra></extra>')
        f.update_layout(barmode='overlay');f.update_xaxes(categoryorder='array',categoryarray=list(x))
    else:
        f.add_bar(x=list(x),y=vals,name=name,marker_color=color,text=[unit_label(v,unit,n) for v in vals],textposition='outside',hovertemplate='%{x}<br>'+name+': %{y:,.2f} '+unit+'<extra></extra>')
    top=max(vals);f.update_yaxes(range=[0,top*1.24] if top>0 and min(vals)>=0 else None,title=axis_label(unit))
    return f
def lines(x,series,unit,n=2,low=None,labels=True):
    f=pg.Figure(); maxv=max(max(vals) for _,vals,_ in series)
    for i,(name,vals,color) in enumerate(series):
        points=[unit_label(v,unit,n) if labels or j==len(vals)-1 else '' for j,v in enumerate(vals)]
        f.add_trace(pg.Scatter(x=list(x),y=list(vals),name=name,mode='lines+markers+text',text=points,textposition=['top center','bottom center','top left'][i%3],line=dict(color=color,width=3,dash='solid' if i==0 else 'dash'),marker=dict(size=8,symbol='circle' if i==0 else 'square'),hovertemplate='%{x}<br>'+name+': %{y:,.2f} '+unit+'<extra></extra>'))
    f.update_yaxes(title=axis_label(unit))
    if low is not None:f.update_yaxes(range=[low,maxv+max((maxv-low)*.18,.05)])
    return f
def hcompare(frame,label,value,name,unit,accent,highlight=None,signed=False,n=2):
    frame=frame.sort_values(value,ascending=False).copy();labels=frame[label].tolist(); f=pg.Figure()
    if highlight is not None:groups=[('Jawa Timur',frame[frame[label].eq(highlight)],accent),('Provinsi pembanding',frame[~frame[label].eq(highlight)],MUTED)]
    elif signed:groups=[('Positif / naik',frame[frame[value].ge(0)],POS),('Negatif / turun',frame[frame[value].lt(0)],NEG)]
    else:groups=[(name,frame,accent)]
    for group,part,c in groups:
        if not part.empty:
            f.add_bar(x=part[value].tolist(),y=part[label].tolist(),orientation='h',name=group,marker_color=c,text=[unit_label(v,unit,n) for v in part[value]],textposition='outside',hovertemplate='%{y}<br>%{x:,.2f} '+unit+'<extra></extra>')
    lo=min(0,float(frame[value].min()));hi=max(0,float(frame[value].max()));pad=max((hi-lo)*.33,.01)
    f.update_xaxes(range=[lo-pad if lo<0 else 0,hi+pad],title=axis_label(unit),zeroline=True)
    f.update_yaxes(categoryorder='array',categoryarray=labels,autorange='reversed');f.update_layout(barmode='overlay')
    return f
def extremes(d,key,label,unit,n=2):
    high=d.loc[d[key].idxmax()];low=d.loc[d[key].idxmin()]
    return f'Tertinggi: {high[label]} ({fmt(high[key],n)} {unit}). Terendah: {low[label]} ({fmt(low[key],n)} {unit}).'
def signed_bars(d,x,y,plus,minus,unit,n=2,colors=(POS,NEG)):
    f=pg.Figure()
    for label,part,c in [(plus,d[d[y].ge(0)],colors[0]),(minus,d[d[y].lt(0)],colors[1])]:
        if not part.empty:f.add_bar(x=part[x].tolist(),y=part[y].tolist(),name=label,marker_color=c,text=[unit_label(v,unit,n) for v in part[y]],textposition='outside',hovertemplate='%{x}<br>'+label+': %{y:,.2f} '+unit+'<extra></extra>')
    lo=min(0,float(d[y].min()));hi=max(0,float(d[y].max()));pad=max((hi-lo)*.25,.01)
    f.update_yaxes(range=[lo-pad,hi+pad],title=axis_label(unit));f.update_xaxes(categoryorder='array',categoryarray=d[x].tolist());f.update_layout(barmode='overlay')
    return f
def stacked(x,series,unit,percent=False):
    f=pg.Figure()
    for name,vals,color in series:f.add_bar(x=list(x),y=list(vals),name=name,marker_color=color,text=[unit_label(v,unit) for v in vals],textposition='inside',insidetextfont=dict(color='white',size=12),hovertemplate='%{x}<br>'+name+': %{y:,.2f} '+unit+'<extra></extra>')
    f.update_layout(barmode='stack');f.update_yaxes(range=[0,100] if percent else [0,max(sum(vs) for vs in zip(*(v for _,v,_ in series)))*1.18],title=axis_label(unit))
    return f
def two_period_bars(d,category,group_defs,unit,n=2):
    f=pg.Figure()
    for column,name,c in group_defs:f.add_bar(x=d[category].tolist(),y=d[column].tolist(),name=name,marker_color=c,text=[unit_label(v,unit,n) for v in d[column]],textposition='outside',hovertemplate='%{x}<br>'+name+': %{y:,.2f} '+unit+'<extra></extra>')
    vals=[float(v) for col,_,_ in group_defs for v in d[col]]
    lo=min(0,min(vals));hi=max(0,max(vals));pad=max((hi-lo)*.19,.01)
    f.update_layout(barmode='group');f.update_yaxes(range=[lo-pad if lo<0 else 0,hi+pad],title=axis_label(unit))
    return f
def grouped_horizontal(d,category,groups,unit,n=2):
    f=pg.Figure()
    for column,name,c in groups:
        f.add_bar(x=d[column].tolist(),y=d[category].tolist(),orientation='h',name=name,marker_color=c,text=[unit_label(v,unit,n) for v in d[column]],textposition='outside',hovertemplate='%{y}<br>'+name+': %{x:,.2f} '+unit+'<extra></extra>')
    vals=[float(v) for col,_,_ in groups for v in d[col]]
    lo=min(0,min(vals));hi=max(0,max(vals));pad=max((hi-lo)*.30,.01)
    f.update_layout(barmode='group');f.update_xaxes(range=[lo-pad if lo<0 else 0,hi+pad],title=axis_label(unit),zeroline=True)
    f.update_yaxes(categoryorder='array',categoryarray=d[category].tolist(),autorange='reversed')
    return f

@st.cache_data
def national_investment(files):
    parts=[]
    for path,modified in files:
        frame=pd.read_csv(path,sep=';',encoding='utf-8-sig',decimal=',')
        frame=frame[frame.periode.str.contains('2026',na=False)].copy();frame['provinsi']=frame.provinsi.str.strip()
        frame['investasi_rp_juta']=pd.to_numeric(frame.investasi_rp_juta,errors='raise')
        parts.append(frame.groupby('provinsi',as_index=False).investasi_rp_juta.sum())
    result=pd.concat(parts).groupby('provinsi',as_index=False).investasi_rp_juta.sum()
    result['triliun']=result.investasi_rp_juta/1e6
    result['provinsi']=result.provinsi.replace({'Daerah Khusus Ibukota Jakarta':'DKI Jakarta'})
    return result.sort_values('triliun',ascending=False).reset_index(drop=True)
BI_PANEN=('BI Jatim, Nov 2026, Bab V hlm. 86–87',BI_REPORT+'#page=111')
BI_PERDAGANGAN=('BI Jatim, Nov 2026, Bab I hlm. 10',BI_REPORT+'#page=35')
BI_HARGA_BERAS=('BI Jatim, Nov 2026, Bab V hlm. 91',BI_REPORT+'#page=116')
BKPM_RANK=('BKPM, 19 Oktober 2026',BKPM_RELEASE[1])
LABOR_ANTARA=('ANTARA, mengutip BPS Jatim','https://jatim.antaranews.com/amp/berita/1121051/disnakertrans-jatim-polres-malang-perluas-akses-lapangan-kerja-warga')
PADI_RANK_SOURCE=('ANTARA, mengutip BPS, 28 Desember 2026','https://www.antaranews.com/berita/5939720/daftar-10-daerah-penghasil-beras-terbesar-2026-ini-datanya')

IHK_JAN_MTM=('ANTARA, mengutip BPS Jatim, 2 Februari 2026','https://jatim.antaranews.com/berita/1030410/bps-jatim-catat-cabai-rawit-hingga-tomat-picu-deflasi-januari-02-persen')

VISIBLE_TOPICS=tuple(range(1,8))
if st.session_state.get('page') not in [NAMES[i] for i in VISIBLE_TOPICS]:st.session_state['page']=NAMES[1]
page=st.session_state['page'];current_insight='';chart_no=0;current_period=''
active_topic=NAMES.index(page)
COLORS=THEMES[active_topic][4]
px.defaults.color_discrete_sequence=COLORS
st.markdown(topic_theme_css(active_topic),unsafe_allow_html=True)
# Display labels only; NAMES and page routing retain the original identifiers.
NAV_LABELS=['Overview','Gambaran Ekonomi Jatim (PDRB)','Pertanian & Pangan','Inflasi & Harga Pangan','Realisasi Investasi','Ekspor-Impor','Ketenagakerjaan','Kesimpulan Akhir']
with st.sidebar:
    st.markdown('<div class="jei-brand"><div class="jei-logo-row"><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Telkom University"></div><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Kominfo Jawa Timur"></div><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Pemerintah Provinsi Jawa Timur"></div></div><div class="jei-brand-title"><span class="jei-title-main">POTRET PEREKONOMIAN JATIM DILIHAT DARI 6 ASPEK</span></div></div>',unsafe_allow_html=True)
    for i in VISIBLE_TOPICS:
        name=NAMES[i]
        prefix='✓' if i==7 else f'{i:02d}'
        # Inline Markdown code creates a separate number badge; native callbacks keep navigation functional.
        st.button(f'`{prefix}` {NAV_LABELS[i]}',key=f'nav_{i}',type='primary' if page==name else 'secondary',use_container_width=True,on_click=go,args=(name,))
if not (ROOT/TOPICS[1]).is_dir():st.error(f'Dataset enam topik belum lengkap. Periksa dashboard_data.zip.');st.stop()

st.markdown("""<style>
.hero {margin-bottom:2px!important;padding:18px 22px!important;}
.hero .sub {font-weight:600!important;font-size:12px!important;}
.kpi {min-height:108px!important;}
.kpi-value {font-size:clamp(21px,2.2vw,32px)!important;}
.section {margin-top:12px!important;}
.panel-title {color:#193243!important;}
.chart-insight {font-size:13px!important;padding-top:9px!important;}
.analysis-copy p {margin:0 0 12px!important;}
.analysis-copy p:last-child {margin-bottom:0!important;}
[data-testid="stMain"] [data-testid="stExpander"] details {background:#fff!important;border-color:#CEDBE6!important;}
[data-testid="stMain"] [data-testid="stExpander"] summary,
[data-testid="stMain"] [data-testid="stExpander"] summary p,
[data-testid="stMain"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {color:#193243!important;}
[data-testid="stMain"] [data-testid="stExpander"] summary svg {color:#193243!important;fill:currentColor;}
.analytic-note {color:#193243!important;}
 
[data-testid="stAppViewContainer"],.stApp,[data-testid="stHeader"] {background:#E9EFF7!important;}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"], 
[data-testid="stMain"] [data-testid="stVerticalBlock"][style*="border"] {background:#FFFFFF!important;border:1px solid #D8E3ED!important;border-radius:14px!important;box-shadow:0 2px 8px #203A5308;}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] > div {border-color:#D8E3ED!important;}
.panel-head{padding:1px 2px 5px;}
.panel-head-featured{border-left:4px solid var(--topic-accent);padding:7px 12px;background:var(--topic-soft);border-radius:8px;}
.panel-head-featured .panel-title{color:var(--topic-dark)!important;}
.panel-title{font-size:18px!important;font-weight:700!important;letter-spacing:-.1px;}
.question{color:#475569!important;font-size:13px!important;}
.kpi{background:#FFFFFF!important;border:1px solid #D8E3ED!important;border-top:3px solid var(--topic-accent)!important;border-radius:12px!important;}
.kpi-label{color:#475569!important;font-size:13px!important;font-weight:600!important;}
.kpi-note{color:#475569!important;}
.chart-insight{background:#F8FAFC!important;border-top:1px solid #E0E8F0!important;border-radius:0 0 8px 8px;padding:10px!important;}
.insight{background:var(--topic-soft)!important;}

.hero {background:linear-gradient(110deg,var(--topic-dark),var(--topic-accent))!important;border:0!important;box-shadow:0 4px 14px #102F4233!important;}
.hero h1,.hero p,.hero .sub,.hero .eyebrow{color:#FFFFFF!important;}
.hero p{font-size:14px!important;}
.section{color:var(--topic-dark)!important;font-weight:750!important;}
.kpi{border-top:5px solid var(--topic-accent)!important;box-shadow:0 3px 10px #183A5920!important;}
.kpi-value{color:var(--topic-accent)!important;}
.insight{border-left:5px solid var(--topic-accent)!important;background:var(--topic-soft)!important;color:#162E43!important;}
.panel-head-featured{background:var(--topic-soft);border-left:6px solid var(--topic-accent);padding:9px 13px;}
.source a,.analysis-copy a,.conclusion-row a{color:#164CA6!important;font-weight:650!important;text-decoration:underline!important;text-underline-offset:2px;}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {box-shadow:0 3px 10px #183A5912!important;border-color:#C6D4E3!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"],[data-testid="stSidebar"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] {background:#265B8D!important;border-color:#4E8BCA!important;}
.conclusion-lead{background:linear-gradient(110deg,#123B66,#1658A2);color:#fff;border-radius:13px;padding:23px 25px;margin:12px 0;box-shadow:0 4px 12px #183A5930;}
.conclusion-lead h2,.conclusion-lead p{color:#fff!important;margin:7px 0!important;}
.conclusion-kicker{font-size:12px;letter-spacing:.07em;font-weight:700;color:#DDEBFF;}
.conclusion-lead a{color:#E4F0FF!important;text-decoration:underline;}
.conclusion-row{background:#fff;border:1px solid #C6D4E3;border-left:6px solid var(--row-accent);border-radius:11px;padding:13px 18px;margin:8px 0;box-shadow:0 2px 8px #183A5910;}
.conclusion-title{font-size:16px;color:var(--row-accent);font-weight:750;}
.conclusion-status{font-size:12px;font-weight:700;color:#18364D;margin:5px 0;}
.conclusion-row p{font-size:14px;color:#193243;line-height:1.6;margin:6px 0!important;}
.conclusion-refs{font-size:12px;}

</style>""",unsafe_allow_html=True)
if page==NAMES[1]:
    header('Gambaran Ekonomi Jawa Timur Dilihat dari PDRB','Triwulan I–III')
    dataset_links(1);glossary(1)
    p=data(1,'pdrb_ringkasan_2026.csv').sort_values('triwulan')
    s=data(1,'pdrb_lapangan_usaha_2026.csv');e=data(1,'pdrb_pengeluaran_2026.csv')
    a=p.iloc[-1];prev=p.iloc[-2];q3=s[s.triwulan.eq(3)].copy()
    kpis([('PDRB harga berlaku','Rp'+fmt(a.adhb_triliun)+' T','Triwulan III · ADHB (triliun Rp)','pdrb_usaha'),('PDRB harga konstan','Rp'+fmt(a.adhk_triliun)+' T','Triwulan III · ADHK (triliun Rp)','pdrb_usaha'),('Pertumbuhan ekonomi',fmt(a.pertumbuhan_qtq_persen)+'%','Triwulan III dibanding II','pdrb_usaha')])
    insight(f'Ekonomi Jawa Timur masih tumbuh {fmt(a.pertumbuhan_qtq_persen)}%, tetapi lebih lambat daripada triwulan II ({fmt(prev.pertumbuhan_qtq_persen)}%).')
    section('Perkembangan Ekonomi')
    growth=p.dropna(subset=['pertumbuhan_qtq_persen']).copy()
    f=lines(p.periode.tolist(),[('Harga berlaku (ADHB)',p.adhb_triliun.tolist(),BLUE),('Harga konstan (ADHK)',p.adhk_triliun.tolist(),TEAL)],'triliun Rp',low=0)
    f.update_yaxes(title='Triliun rupiah (T)')
    g=vbars(growth.periode.tolist(),growth.pertumbuhan_qtq_persen.tolist(),'Pertumbuhan ADHK',BLUE,'%');g.update_yaxes(title='Persen (%)')
    twos(lambda:panel(f,'Nilai PDRB','Triwulan I–III','triliun rupiah',f'ADHK naik dari Rp{fmt(p.iloc[0].adhk_triliun)} menjadi Rp{fmt(a.adhk_triliun)} triliun.',350),
         lambda:panel(g,'Pertumbuhan Antartriwulan','Triwulan II–III','%',f'Tertinggi: Triwulan II ({fmt(prev.pertumbuhan_qtq_persen)}%). Terendah: Triwulan III ({fmt(a.pertumbuhan_qtq_persen)}%). Triwulan I tidak dihitung karena data Triwulan IV 2025 tidak tersedia.',350))
    section('Sektor utama dan sumber pertumbuhan')
    label_map={'Perdagangan Besar dan Eceran; Reparasi dan Perawatan Mobil dan Sepeda Motor':'Perdagangan dan Reparasi Kendaraan','Administrasi Pemerintahan, Pertahanan dan Jaminan Sosial Wajib':'Administrasi Pemerintahan','Penyediaan Akomodasi dan Makan Minum':'Akomodasi dan Makan Minum'}
    q3['sektor']=q3.kategori.replace(label_map);top=q3.nlargest(5,'kontribusi_adhb_persen')
    panel(hcompare(top,'sektor','kontribusi_adhb_persen','Bagian PDRB','%',BLUE),'Lima Sektor Terbesar dalam PDRB','Triwulan III','% dari PDRB ADHB',f'{top.iloc[0].sektor} paling besar ({fmt(top.iloc[0].kontribusi_adhb_persen)}%). Lima sektor ini mencakup {fmt(top.kontribusi_adhb_persen.sum())}% PDRB Jawa Timur.',330,True)
    drivers=pd.concat([q3.nlargest(3,'sumber_pertumbuhan_pp'),q3.nsmallest(3,'sumber_pertumbuhan_pp')]).drop_duplicates('kategori')
    driver_q=s[s.kategori.isin(drivers.kategori)&s.triwulan.isin([2,3])].pivot(index='kategori',columns='triwulan',values='sumber_pertumbuhan_pp').reset_index()
    driver_q['sektor']=driver_q.kategori.replace(label_map);driver_q=driver_q.sort_values(3,ascending=False)
    panel(grouped_horizontal(driver_q,'sektor',[(2,'Triwulan II',MUTED),(3,'Triwulan III',BLUE)],'poin persentase'),'Sektor yang Mendorong dan Menahan Pertumbuhan','Triwulan II dan III','poin persentase · tiga pendorong dan tiga penahan terbesar pada TW III',f'Pertanian memberi sumbangan terbesar pada Triwulan III (+0,60 poin persentase), turun dari +1,00 pada Triwulan II. Penahan terbesar pada Triwulan III: {q3.loc[q3.sumber_pertumbuhan_pp.idxmin(),"sektor"]} ({signed(q3.sumber_pertumbuhan_pp.min()," poin persentase")}).',440,True)

    exp=e[e.kategori.str.startswith(('1.','4.','6.'))].pivot(index='kategori',columns='triwulan',values='sumber_pertumbuhan_pp').reset_index()
    exp['komponen']=exp.kategori.replace(SHORT_LABELS);exp=exp.sort_values('kategori')
    panel(two_period_bars(exp,'komponen',[(2,'Triwulan II',MUTED),(3,'Triwulan III',BLUE)],'poin persentase'),'Sumbangan Konsumsi, Investasi Fisik, dan Ekspor','Triwulan II dan III','poin persentase · tiga komponen terpilih','Sumbangan konsumsi rumah tangga turun dari +1,53 menjadi -0,02 poin persentase. PMTB tetap memberi sumbangan positif.',350)
    summary(1,'Triwulan I–III 2026',[
        ('Kondisi','Ekonomi tetap tumbuh, tetapi laju antartriwulan melambat dari 2,85% menjadi 1,80%. Industri pengolahan menjadi sektor terbesar (31,22% PDRB).',()),
        ('Penyebab','Sumbangan pertanian terhadap pertumbuhan berkurang. Konsumsi rumah tangga juga hampir tidak bertambah dari triwulan II. BI mencatat berkurangnya produksi padi pascapanen dan aktivitas tanam saat kemarau.',(BI_PANEN,)),
        ('Makna','Pertanian dan investasi fisik masih menopang pertumbuhan. Secara tahunan, BI mencatat pertumbuhan triwulan III 5,82%. Angka ini berbeda dari pertumbuhan antartriwulan.',(BI_REGIONAL,)),
    ])
elif page==NAMES[2]:
    header('Pertanian dan Pangan Jawa Timur','Januari–Oktober')
    dataset_links(2);glossary(2)
    crop=data(2,'produksi_jatim_bulanan_2026.csv');raw=data(2,'produksi_pembanding_2026.csv');q=data(2,'produksi_jatim_triwulan_2026.csv')
    kom=st.radio('Komoditas yang ditampilkan',['Padi','Jagung'],horizontal=True,key='crop_focus')
    d=crop[crop.komoditas.eq(kom)].sort_values('bulan_no').copy()
    unit='GKG' if kom=='Padi' else 'pipilan kering KA 14%'
    all_rank=raw[raw.komoditas.eq(kom)&raw.provinsi.str.upper().ne('INDONESIA')].groupby('provinsi',as_index=False).produksi_ton.sum(min_count=1).dropna().sort_values('produksi_ton',ascending=False).reset_index(drop=True)
    all_rank['ranking']=all_rank.produksi_ton.rank(ascending=False,method='min').astype(int);all_rank['wilayah']=all_rank.provinsi.str.title();all_rank['juta_ton']=all_rank.produksi_ton/1e6
    rank=all_rank[all_rank.provinsi.str.upper().eq('JAWA TIMUR')].iloc[0];contribution=d.produksi_ton.sum()/d.nasional_ton.sum()*100
    peak=d.loc[d.produksi_ton.idxmax()];low=d.loc[d.produksi_ton.idxmin()]
    section('Posisi Jawa Timur di Indonesia')
    top=all_rank.head(5).copy()
    if 'Jawa Timur' not in top.wilayah.tolist():top=pd.concat([top,all_rank[all_rank.wilayah.eq('Jawa Timur')]],ignore_index=True)
    top['label_peringkat']=top.ranking.astype(str)+'. '+top.wilayah
    f=hcompare(top,'label_peringkat','juta_ton','Produksi','juta ton',THEMES[2][0],highlight=f'{int(rank.ranking)}. Jawa Timur')
    panel(f,f'Peringkat Produksi {kom} Nasional','Januari–Oktober 2026','juta ton · lima produsen terbesar',f'Jawa Timur menghasilkan {fmt(rank.produksi_ton,0)} ton {kom.lower()}, tertinggi dari {len(all_rank)} provinsi pada data yang digunakan.',350,True,featured=True)
    kpis([('Peringkat nasional','#'+str(int(rank.ranking)),f'Dari {len(all_rank)} provinsi · Jan–Okt','padi'),('Produksi Jawa Timur',fmt(d.produksi_ton.sum()/1e6)+' jt ton',unit+' · Jan–Okt','padi'),('Bagian produksi Indonesia',fmt(contribution)+'%','Jan–Okt · '+kom,'padi')])
    note('Peringkat dihitung dari 38 provinsi. Angka produksi merupakan data sementara BPS untuk periode yang ditampilkan.')
    f=pg.Figure(pg.Pie(labels=['Jawa Timur','Provinsi lainnya'],values=[float(d.produksi_ton.sum()),float(d.nasional_ton.sum()-d.produksi_ton.sum())],hole=.62,sort=False,marker=dict(colors=[THEMES[2][0],MUTED],line=dict(color='#FFFFFF',width=2)),textinfo='percent',textposition='inside',insidetextfont=dict(color=['#FFFFFF','#FFFFFF'],size=15),hovertemplate='%{label}<br>%{value:,.0f} ton (%{percent:.2%})<extra></extra>'))
    f.update_layout(annotations=[dict(text=fmt(contribution)+'%',x=.5,y=.5,showarrow=False,font=dict(color=INK,size=24))])
    panel(f,'Bagian Produksi Jawa Timur dari Indonesia','Januari–Oktober','% dari total produksi Indonesia',f'Jawa Timur: {fmt(contribution)}%. Seluruh provinsi lainnya: {fmt(100-contribution)}%.',300)
    section('Perkembangan produksi Jawa Timur')
    d['bulan_singkat']=d.bulan.str[:3];d['ribu_ton']=d.produksi_ton/1000
    f=vbars(d.bulan_singkat.tolist(),d.ribu_ton.tolist(),'Produksi',THEMES[2][0],'ribu ton',1,peak=True);f.update_yaxes(title='Ribu ton')
    panel(f,f'Produksi {kom} per Bulan','Januari–Oktober',f'ribu ton · {unit}',f'Tertinggi: {peak.bulan} ({fmt(peak.produksi_ton,0)} ton). Terendah: {low.bulan} ({fmt(low.produksi_ton,0)} ton).',340)
    section('Perubahan panen antartriwulan')
    w=q[q.triwulan.isin([2,3])].pivot(index='komoditas',columns='triwulan',values='produksi_ton').reset_index();w[[2,3]]=w[[2,3]]/1e6;w=w.sort_values('komoditas',ascending=False)
    panel(two_period_bars(w,'komoditas',[(2,'Triwulan II',MUTED),(3,'Triwulan III',THEMES[2][0])],'juta ton'),'Produksi Padi dan Jagung: Triwulan II vs III','April–September','juta ton · satuan produksi masing-masing','Padi turun 20,77% (3,08 menjadi 2,44 juta ton), sedangkan jagung naik 38,64% (0,91 menjadi 1,27 juta ton). Oktober tidak masuk perbandingan karena triwulan IV belum lengkap.',340)
    summary(2,'Januari–Oktober 2026 · kedua komoditas',[
        ('Posisi Jawa Timur','Pada snapshot data Januari–Oktober, Jawa Timur peringkat 1 padi (9,66 juta ton atau 18,43% dari produksi nasional) dan jagung (3,89 juta ton atau 26,92% dari produksi nasional).',()),
        ('Penyebab','Padi mencapai puncak pada Maret. Sesudah panen raya, kemarau mengurangi kegiatan tanam. Produksi padi triwulan III turun 20,77%, sedangkan jagung naik 38,64%. Kenaikan jagung memberi tambahan pasokan pangan ketika produksi padi menurun.',(BI_PANEN,PADI_NEWS)),
        ('Makna','Jawa Timur menjadi pemasok pangan utama. Turunnya padi setelah panen raya dapat menekan pasokan beras. BI juga mencatat pengurangan pasokan gabah berkaitan dengan kenaikan harga beras.',(BI_HARGA_BERAS,)),
    ])
elif page==NAMES[3]:
    header('Inflasi dan Harga Pangan Jawa Timur','Januari–Oktober')
    dataset_links(3);glossary(3)
    d=data(3,'ihk_kelompok_2026.csv');general=d[d.kelompok.str.casefold().eq('umum')].sort_values('bulan_no').copy();general['bulan_singkat']=general.bulan.str[:3]
    m=data(3,'inflasi_mtm_2026.csv');m=pd.concat([pd.DataFrame([{'bulan':'Januari','inflasi_mtm_persen':-.20,'tahun':2026}]),m],ignore_index=True);m['bulan_singkat']=m.bulan.str[:3]
    h=data(3,'harga_pangan_2026.csv');h=h[h.level.eq('kelompok')].sort_values('bulan_no')
    high=m.loc[m.inflasi_mtm_persen.idxmax()];low=m.loc[m.inflasi_mtm_persen.idxmin()]
    kpis([('IHK Oktober',fmt(general.ihk.iloc[-1]),'poin indeks · 2022=100','ihk_okt'),('Inflasi Oktober',fmt(m.inflasi_mtm_persen.iloc[-1])+'%','Dibanding September','inflasi'),('Perubahan IHK sejak Januari',signed(pct_change(general.ihk.iloc[0],general.ihk.iloc[-1])),'Januari–Oktober · bukan inflasi tahun kalender','ihk_okt')])
    insight(f'IHK umum naik dari {fmt(general.ihk.iloc[0])} ke {fmt(general.ihk.iloc[-1])} poin indeks. Inflasi bulanan tertinggi terjadi pada {high.bulan} ({fmt(high.inflasi_mtm_persen)}%).')
    section('Perkembangan IHK dan Inflasi')
    f=lines(general.bulan_singkat.tolist(),[('IHK umum',general.ihk.tolist(),TEAL)],'poin indeks',low=80,labels=False);f.update_yaxes(title='Poin indeks (2022=100)')
    f.add_annotation(x=general.bulan_singkat.iloc[0],y=general.ihk.iloc[0],text=unit_label(general.ihk.iloc[0],'poin indeks'),showarrow=False,yshift=17,font=dict(color=INK,size=12))
    panel(f,'Perkembangan IHK Umum','Januari–Oktober','poin indeks (2022=100)',extremes(general,'ihk','bulan','poin indeks'),305)
    panel(signed_bars(m,'bulan_singkat','inflasi_mtm_persen','Inflasi','Deflasi','%',colors=(INFLATION,DEFLATION)),'Inflasi dan Deflasi Bulanan','Januari–Oktober','% dibanding bulan sebelumnya',extremes(m,'inflasi_mtm_persen','bulan','%'),315)
    section('Perubahan Harga Konsumen dan Pangan')
    g=d[d.kelompok.str.casefold().ne('umum')].pivot(index='kelompok',columns='bulan_no',values='ihk')
    g=(100*(g[10]/g[1]-1)).rename('perubahan').reset_index();g=pd.concat([g.nlargest(3,'perubahan'),g.nsmallest(1,'perubahan')]).drop_duplicates('kelompok')
    panel(hcompare(g,'kelompok','perubahan','Perubahan IHK','%',TEAL,signed=True),'Kelompok Pengeluaran dengan Perubahan IHK Terbesar dan Terkecil','Januari–Oktober','% perubahan indeks sejak Januari',extremes(g,'perubahan','kelompok','%')+' Ini bukan sumbangan setiap kelompok terhadap inflasi.',330,True)
    w=h.pivot(index='komoditas',columns='bulan_no',values='harga_rp');delta=(100*(w[10]/w[1]-1)).rename('perubahan').reset_index();delta=pd.concat([delta.nlargest(3,'perubahan'),delta.nsmallest(3,'perubahan')]).drop_duplicates('komoditas')
    panel(hcompare(delta,'komoditas','perubahan','Perubahan harga','%',TEAL,signed=True),'Perubahan Harga Pangan Terbesar','Pengamatan awal Januari dan Oktober','% · tiga kenaikan dan tiga penurunan terbesar',extremes(delta,'perubahan','komoditas','%')+' Berdasarkan harga PIHPS pada tanggal pengamatan, bukan rata-rata bulanan.',330,True)
    choice=st.selectbox('Lihat perkembangan harga pangan',sorted(h.komoditas.unique()),index=sorted(h.komoditas.unique()).index('Cabai Merah'),key='food_focus')
    b=h[h.komoditas.eq(choice)].copy();b['bulan_singkat']=b.bulan.str[:3]
    price_unit='Rp/liter' if choice=='Minyak Goreng' else 'Rp/kg'
    f=lines(b.bulan_singkat.tolist(),[(choice,b.harga_rp.tolist(),TEAL)],price_unit,n=0,low=0,labels=False)
    f.update_yaxes(title=price_unit)
    panel(f,f'Harga {choice}','Tanggal pengamatan awal bulan',price_unit,extremes(b,'harga_rp','bulan',price_unit,0),310)
    summary(3,'Januari–Oktober 2026',[
        ('Kondisi','Tingkat harga umum meningkat (IHK 110,03 → 112,61 poin indeks). Februari mengalami inflasi tertinggi 0,95%, sedangkan Juli mengalami deflasi 0,26%.',()),
        ('Penyebab','BPS menyebut kenaikan harga cabai dan beberapa pangan saat Februari. Panen meningkatkan pasokan hortikultura pada Juli. Oktober, cuaca kering membatasi hasil panen cabai dan tomat sehingga harga naik.',(IHK_FEB,IHK_JUL_NEWS,IHK_OCT)),
        ('Makna','Kenaikan harga dapat menekan daya beli jika pendapatan tidak ikut naik. IHK perawatan pribadi dan jasa lainnya turun 1,29% sejak Januari. Kelompok ini mencakup emas perhiasan, yang harganya juga turun pada Juli. Minus tidak berarti seluruh produk turun setiap bulan.',(IHK_JUL_NEWS,BI_INFLASI)),
    ])
elif page==NAMES[4]:
    header('Realisasi Investasi Jawa Timur','Triwulan I–III')
    dataset_links(4);glossary(4)
    d=data(4,'investasi_detail_2026.csv').copy();d['triliun']=d.investasi_rp_juta/1e6
    modal=d.groupby('status_penanaman_modal').triliun.sum();q=d.groupby(['triwulan','status_penanaman_modal']).triliun.sum().unstack(fill_value=0).sort_index();total=d.triliun.sum()
    files=tuple((str(f),f.stat().st_mtime_ns) for f in sorted((ROOT/TOPICS[4]/'raw data').glob('*.csv')));nat=national_investment(files)
    nr=nat.index[nat.provinsi.eq('Jawa Timur')][0]+1
    kpis([('Total investasi','Rp'+fmt(total)+' T','Jan–Sep · triliun rupiah','inv1'),('PMDN','Rp'+fmt(modal['PMDN'])+' T',fmt(100*modal['PMDN']/total)+'% dari total','inv1'),('PMA','Rp'+fmt(modal['PMA'])+' T',fmt(100*modal['PMA']/total)+'% dari total','inv1'),('Peringkat nasional','#'+str(nr),f'Dari {len(nat)} provinsi · Jan–Sep','inv1')])
    change=pct_change(q.loc[2].sum(),q.loc[3].sum())
    insight(f'Investasi Jawa Timur mencapai Rp{fmt(total)} triliun, peringkat {nr} nasional. Pada triwulan III nilainya turun {fmt(abs(change))}% dibanding triwulan II.')
    section('Perkembangan Realisasi Investasi')
    f=stacked([Q_LABELS[i] for i in q.index],[('PMDN',q.PMDN.tolist(),TEAL),('PMA',q.PMA.tolist(),THEMES[4][0])],'triliun Rp')
    for i in q.index:f.add_annotation(x=Q_LABELS[i],y=q.loc[i].sum(),text='Rp'+fmt(q.loc[i].sum())+' T',showarrow=False,yshift=12,font=dict(color=INK,size=12))
    panel(f,'Perkembangan Investasi Menurut Sumber Modal','Triwulan I–III','triliun rupiah',f'Tertinggi: {Q_LABELS[q.sum(axis=1).idxmax()]} (Rp{fmt(q.sum(axis=1).max())} triliun). Terendah: {Q_LABELS[q.sum(axis=1).idxmin()]} (Rp{fmt(q.sum(axis=1).min())} triliun).',350)
    panel(hcompare(nat.head(5),'provinsi','triliun','Investasi','triliun Rp',THEMES[4][0],highlight='Jawa Timur'),'Peringkat Investasi Nasional','Januari–September','triliun rupiah · lima provinsi terbesar',f'Jawa Timur peringkat {nr} dari {len(nat)} provinsi (Rp{fmt(total)} triliun). Urutan sesuai rilis BKPM 19 Oktober 2026.',350,True)
    section('Sebaran dan Perubahan Investasi')
    region=d.groupby('kabupaten_kota').triliun.sum().nlargest(5).rename('nilai').reset_index()
    panel(hcompare(region,'kabupaten_kota','nilai','Investasi','triliun Rp',THEMES[4][0]),'Lima Daerah Penerima Investasi Terbesar di Jatim','Januari–September','triliun rupiah',f'{region.iloc[0].kabupaten_kota} tertinggi (Rp{fmt(region.iloc[0].nilai)} triliun). Lima daerah menerima {fmt(region.nilai.sum()/total*100)}% investasi provinsi.',330,True)
    sec=d[d.triwulan.isin([2,3])].pivot_table(index='nama_sektor',columns='triwulan',values='triliun',aggfunc='sum',fill_value=0)
    sec=(sec[3]-sec[2]).rename('selisih').reset_index();sec=pd.concat([sec.nlargest(3,'selisih'),sec.nsmallest(3,'selisih')]).drop_duplicates('nama_sektor')
    panel(hcompare(sec,'nama_sektor','selisih','Perubahan','triliun Rp',THEMES[4][0],signed=True),'Sektor dengan Perubahan Investasi Terbesar','Triwulan III dibanding II','triliun rupiah · tiga kenaikan dan tiga penurunan',extremes(sec,'selisih','nama_sektor','triliun Rp'),380,True)
    summary(4,'Januari–September 2026',[
        ('Posisi Jawa Timur','Total Rp110,53 triliun, peringkat keempat nasional. PMDN menyumbang 67,19% dan Kota Surabaya menjadi penerima terbesar.',(BKPM_RANK,)),
        ('Penyebab','Realisasi investasi turun 5,64% dari triwulan II ke III, terutama karena PMDN berkurang Rp2,32 triliun. Nilai investasi perdagangan dan reparasi turun dari Rp3,26 menjadi Rp0,97 triliun. BI juga menjelaskan bahwa laju investasi fisik tahunan melambat karena investasi nonbangunan melemah, terlihat dari pertumbuhan impor barang modal serta kondisi investasi dunia usaha yang lebih landai. Penjelasan BI tersebut membahas investasi fisik tahunan, sedangkan LKPM mengukur realisasi penanaman modal antartriwulan.',(BKPM_Q2,BKPM_Q3,BI_INVEST)),
        ('Makna','Investasi tetap menopang ekonomi: BI mencatat pembangunan jalan, bendungan, sekolah, serta proyek lainnya mendorong investasi fisik. Namun penurunan realisasi LKPM antartriwulan perlu diperhatikan karena investasi yang lebih rendah dapat membatasi penambahan kapasitas usaha.',(BI_INVEST,)),
    ])
elif page==NAMES[5]:
    header('Ekspor dan Impor Jawa Timur','Januari–Oktober')
    dataset_links(5);glossary(5)
    d=data(5,'perdagangan_ringkasan_2026.csv').sort_values('bulan_no').copy();d['bulan_singkat']=d.bulan.str[:3]
    exp=d.Ekspor.sum();imp=d.Impor.sum();balance=d.neraca_juta_usd.sum();last=d.iloc[-1]
    kpis([('Total ekspor','US$ '+fmt(exp/1000),'miliar USD · Jan–Okt','ekspor'),('Total impor','US$ '+fmt(imp/1000),'miliar USD · Jan–Okt','impor'),('Neraca perdagangan',neraca_label(balance),'US$ '+fmt(abs(balance)/1000)+' miliar · Jan–Okt','ekspor')])
    insight(f'Jawa Timur masih defisit US$ {fmt(abs(balance)/1000)} miliar pada Januari–Oktober. Oktober mencatat surplus US$ {fmt(last.neraca_juta_usd)} juta.')
    note('Neraca = ekspor − impor. Nilai negatif berarti impor lebih besar daripada ekspor (defisit), bukan berarti kerugian atau utang.')
    section('Perkembangan Ekspor dan Impor')
    f=lines(d.bulan_singkat.tolist(),[('Ekspor',d.Ekspor.tolist(),THEMES[5][0]),('Impor',d.Impor.tolist(),NEG)],'juta USD',low=0,labels=False);f.update_yaxes(title='Juta USD (dolar AS)')
    panel(f,'Nilai Ekspor dan Impor Bulanan','Januari–Oktober','juta USD',f'Ekspor tertinggi pada {d.loc[d.Ekspor.idxmax(),"bulan"]} (US$ {fmt(d.Ekspor.max())} juta). Impor tertinggi pada {d.loc[d.Impor.idxmax(),"bulan"]} (US$ {fmt(d.Impor.max())} juta).',340)
    g=signed_bars(d,'bulan_singkat','neraca_juta_usd','Surplus','Defisit','juta USD',0)
    panel(g,'Surplus dan Defisit Perdagangan','Januari–Oktober','juta USD',f'Defisit terbesar pada {d.loc[d.neraca_juta_usd.idxmin(),"bulan"]} (US$ {fmt(abs(d.neraca_juta_usd.min()))} juta). Tertinggi pada {d.loc[d.neraca_juta_usd.idxmax(),"bulan"]} (surplus US$ {fmt(d.neraca_juta_usd.max())} juta). Label batang dibulatkan ke juta USD.',360)
    section('Komposisi dan Perubahan Neraca Perdagangan')
    trade=data(5,'perdagangan_struktur_2026.csv');trade['triwulan']=(trade.bulan_no-1)//3+1
    trade=trade[trade.triwulan.isin([2,3])].groupby(['triwulan','jenis'])[['Migas','Non Migas']].sum()
    q2=trade.loc[(2,'Ekspor')]-trade.loc[(2,'Impor')];q3=trade.loc[(3,'Ekspor')]-trade.loc[(3,'Impor')]
    w=pd.DataFrame({'kelompok':['Migas','Nonmigas'],2:q2.values,3:q3.values})
    panel(two_period_bars(w,'kelompok',[(2,'Triwulan II',MUTED),(3,'Triwulan III',THEMES[5][0])],'juta USD',0),'Neraca Migas dan Nonmigas','Triwulan II vs III','juta USD · ekspor dikurangi impor',f'Defisit migas mengecil dari US$ {fmt(abs(q2["Migas"]))} menjadi US$ {fmt(abs(q3["Migas"]))} juta. Surplus nonmigas meningkat. Label grafik dibulatkan.',340)
    summary(5,'Januari–Oktober 2026',[
        ('Kondisi','Neraca masih defisit US$ 3,08 miliar, tetapi defisit triwulan III lebih kecil daripada triwulan II. Oktober berbalik menjadi surplus US$ 545,91 juta.',()),
        ('Penyebab','Dari data, impor migas turun US$ 824,19 juta dari triwulan II ke III, sementara ekspor nonmigas naik US$ 478,52 juta. BI mengaitkan perlambatan impor migas tahunan dengan penyesuaian stok, pengurangan pasokan luar negeri dan efisiensi energi.',(BI_PERDAGANGAN,)),
        ('Makna','Ekspor nonmigas memperkuat permintaan terhadap produk Jawa Timur. Impor bahan baku juga diperlukan industri. Kenaikan nilai impor tidak otomatis menaikkan harga konsumen.',(TRADE_NEWS,BI_INFLASI)),
    ])
elif page==NAMES[6]:
    header('Ketenagakerjaan Jawa Timur','Februari, Mei, Agustus')
    dataset_links(6);glossary(6)
    d=data(6,'ketenagakerjaan_ringkasan_2026.csv').sort_values('bulan_no');a=d.iloc[-1];prev=d.iloc[-2]
    kpis([('Penduduk bekerja',fmt(a.bekerja_juta)+' juta','orang · Agustus','kerja_ags'),('Tingkat pengangguran',fmt(a.tpt)+'%','TPT · Agustus','kerja_ags'),('Partisipasi kerja',fmt(a.tpak)+'%','TPAK · Agustus','kerja_ags'),('Pekerja formal',fmt(a.formal)+'%','Bagian dari penduduk bekerja','kerja_ags')])
    insight(f'Tingkat pengangguran naik dari {fmt(prev.tpt)}% pada Mei menjadi {fmt(a.tpt)}% pada Agustus, tetapi lebih rendah daripada Agustus 2025 (3,88%).')
    section('Kondisi Ketenagakerjaan')
    f=lines(d.bulan.tolist(),[('Jawa Timur',d.tpt.tolist(),THEMES[6][0]),('Perkotaan',d.tpt_kota.tolist(),BLUE),('Perdesaan',d.tpt_desa.tolist(),TEAL)],'%',labels=False,low=0)
    for i,t in enumerate(f.data):t.line.dash=['solid','dash','dot'][i];t.marker.symbol=['circle','square','diamond'][i]
    f.update_yaxes(title='% angkatan kerja')
    f.data[0].update(textposition='top left');f.data[1].update(textposition='top right');f.data[2].update(textposition='bottom center')
    g=stacked(d.bulan.tolist(),[('Formal',d.formal.tolist(),BLUE),('Informal',d.informal.tolist(),THEMES[6][0])],'%',True)
    for t in g.data:t.update(text=[fmt(v)+'%' for v in t.y],textposition='inside',insidetextfont=dict(color='white',size=12))
    twos(lambda:panel(f,'Perkembangan Tingkat Pengangguran Terbuka','Februari, Mei, Agustus','%',f'TPT Jawa Timur tertinggi Agustus ({fmt(a.tpt)}%), terendah Mei ({fmt(prev.tpt)}%).',350),
         lambda:panel(g,'Komposisi Pekerja Formal dan Informal','Februari, Mei, Agustus','% dari penduduk bekerja',f'Porsi formal naik dari {fmt(d.formal.iloc[0])}% menjadi {fmt(a.formal)}%. Informal masih menjadi bagian terbesar.',350))
    section('Sektor dan kelompok pekerja yang perlu diperhatikan')
    s=data(6,'ketenagakerjaan_sektor_2026.csv');s=s[s.bulan.eq('Agustus')].nlargest(5,'persen').copy();s['label']=s.sektor.where(~s.rse_tinggi,s.sektor+' *')
    panel(hcompare(s,'label','persen','Bagian pekerja','%',THEMES[6][0]),'Lima Sektor Penyerap Pekerja Terbesar','Agustus','% dari seluruh penduduk bekerja',f'{s.iloc[0].sektor} menjadi penyerap terbesar ({fmt(s.iloc[0].persen)}%).',340,True)
    e=data(6,'tpt_pendidikan_2026.csv');e=e[e.bulan.eq('Agustus')].copy();e['label']=e.pendidikan.where(~e.rse_tinggi,e.pendidikan+' *')
    f=hcompare(e,'label','tpt','TPT menurut pendidikan','%',THEMES[6][0]);f.add_vline(x=float(a.tpt),line_color='#405B71',line_dash='dash',name='TPT Jawa Timur '+fmt(a.tpt)+'%',showlegend=True)
    panel(f,'Pengangguran Menurut Pendidikan','Agustus','% · garis putus-putus: TPT provinsi',f'Tertinggi: {e.loc[e.tpt.idxmax(),"pendidikan"]} ({fmt(e.tpt.max())}%). Terendah: {e.loc[e.tpt.idxmin(),"pendidikan"]} ({fmt(e.tpt.min())}%). *Ketidakpastian survei tinggi.',350,True)
    k=data(6,'tpt_tpak_kab_kota_agustus_2026.csv');k=k.nlargest(5,'tpt').copy();k['label']=k.kabupaten_kota.where(~k.tpt_rse_tinggi,k.kabupaten_kota+' *')
    f=hcompare(k,'label','tpt','TPT kabupaten/kota','%',THEMES[6][0]);f.add_vline(x=float(a.tpt),line_color='#405B71',line_dash='dash',name='TPT Jawa Timur '+fmt(a.tpt)+'%',showlegend=True)
    panel(f,'Lima Kabupaten/Kota dengan TPT Tertinggi','Agustus','% · garis putus-putus: TPT provinsi',f'Tertinggi: {k.iloc[0].kabupaten_kota} ({fmt(k.iloc[0].tpt)}%). Lima wilayah ini memiliki TPT di atas angka provinsi.',330,True)
    summary(6,'Februari, Mei, dan Agustus 2026',[
        ('Kondisi','Penduduk bekerja turun dari 24,46 juta pada Mei menjadi 24,36 juta pada Agustus. TPT naik dari 3,42% ke 3,60%. Dibanding Agustus 2025, TPT justru turun dari 3,88%.',(LABOR_ANTARA,)),
        ('Penyebab','BI menjelaskan penurunan aktivitas pertanian setelah masa panen, kemarau, serta berakhirnya kontrak kerja musiman mengurangi kebutuhan tenaga kerja pada Agustus.',(BI_PANEN,)),
        ('Makna','Pertanian tetap menyerap pekerja terbanyak. Porsi formal naik menjadi 39,27%, tetapi pekerja informal masih dominan. TPT lulusan SMK tertinggi (6,09%). Perlu perhatian terhadap kesesuaian keterampilan dan peluang kerja, bukan bukti penyebab langsung.',()),
    ])

elif page==NAMES[7]:
    header('Kesimpulan Akhir Perekonomian Jawa Timur','Hingga Oktober')
    lead = (
        '<div class="conclusion-lead"><h2>Kondisi Umum Perekonomian Jawa Timur</h2>'
        '<p>Hingga triwulan III 2026, ekonomi Jawa Timur masih tumbuh, tetapi lebih lambat daripada triwulan sebelumnya. '
        'Pertanian dan investasi fisik tetap menopang pertumbuhan, meskipun sumbangan pertanian dan konsumsi rumah tangga berkurang. '
        'Di sektor pertanian, Jawa Timur unggul dalam produksi pangan nasional, tetapi produksi padi menurun setelah panen raya. Berkurangnya pasokan pangan turut mendorong kenaikan harga beras dan berkurangnya kegiatan pertanian menekan kebutuhan pekerja. Harga konsumen yang meningkat juga dapat membatasi kemampuan belanja masyarakat apabila pendapatan tidak ikut naik.</p>'
        '<p>Selain produksi dan konsumsi, perkembangan ekonomi juga berkaitan dengan kegiatan investasi serta perdagangan. Realisasi penanaman modal pada triwulan III menurun terutama karena berkurangnya modal dalam negeri. '
        'Sementara itu, defisit perdagangan luar negeri menyempit karena impor migas berkurang dan ekspor nonmigas meningkat, meskipun neraca Januari–Oktober masih defisit. '
        'Perbaikan neraca perdagangan tersebut belum diikuti oleh perbaikan seluruh indikator ketenagakerjaan. Pengangguran pada Agustus justru lebih tinggi dibandingkan Mei. '
        'Dengan demikian, ekonomi Jawa Timur tetap ditopang oleh kegiatan produksi dan investasi fisik, tetapi penurunan produksi padi, kenaikan harga, berkurangnya realisasi penanaman modal, defisit perdagangan yang masih tersisa, serta penyerapan tenaga kerja yang melemah perlu diperhatikan bersama.</p>'
        '<p>Kesimpulan ini berdasarkan PDRB dan investasi hingga September, produksi pangan, inflasi serta perdagangan hingga Oktober, dan ketenagakerjaan hingga Agustus 2026.</p>'
        '<p>'+direct_ref(BI_REGIONAL)+' · '+direct_ref(IHK_OCT)+'</p></div>'
    )
    st.markdown(lead,unsafe_allow_html=True)
    section('Kesimpulan Berdasarkan Enam Aspek')
    rows=[
        (1,'Gambaran Ekonomi Jawa Timur (PDRB)',[
            ('Hasil',
             'Pertumbuhan ekonomi Jawa Timur melambat dari 2,85% pada triwulan II menjadi 1,80% pada triwulan III. Artinya, kegiatan ekonomi masih meningkat, hanya saja tidak secepat triwulan sebelumnya. Industri pengolahan merupakan sektor terbesar dengan bagian 31,22% dari PDRB harga berlaku triwulan III. '
             'Meskipun demikian, pertanian, kehutanan dan perikanan menjadi penyumbang pertumbuhan terbesar pada triwulan III, yaitu 0,60 poin persentase, disusul konstruksi sebesar 0,50 poin persentase. Sebaliknya, sektor akomodasi dan makan minum mengurangi pertumbuhan sebesar 0,15 poin persentase.',
             (DATA_LINKS[1][0],)),
            ('Penyebab dan makna',
             'Salah satu hal yang menjelaskan perlambatan tersebut adalah berkurangnya sumbangan pertanian dari 1,00 menjadi 0,60 poin persentase. BI mencatat bahwa produksi padi dan kegiatan tanam berkurang setelah panen raya dan saat kemarau. Selain itu, sumbangan konsumsi rumah tangga turun dari 1,53 menjadi minus 0,02 poin persentase. '
             'Di sisi lain, investasi fisik (PMTB) masih menambah pertumbuhan sebesar 1,33 poin persentase. Pertanian dan investasi fisik tetap menopang ekonomi, tetapi dorongan dari konsumsi rumah tangga dan pertanian tidak sebesar triwulan II. Karena pertanian merupakan penyumbang pertumbuhan terbesar pada triwulan III, perkembangan produksi pangannya menjadi penting untuk memahami kondisi ekonomi Jawa Timur.',
             (DATA_LINKS[1][1],BI_PANEN,BI_REGIONAL)),
        ]),
        (2,'Pertanian dan Pangan',[
            ('Hasil',
             'Pentingnya peran pertanian terlihat dari posisi Jawa Timur sebagai produsen utama pangan nasional. Pada Januari–Oktober 2026, Jawa Timur menempati peringkat pertama dari 38 provinsi dengan produksi padi 9,66 juta ton, setara dengan 18,43% produksi Indonesia. Jawa Timur juga menempati peringkat pertama produksi jagung dengan 3,89 juta ton atau 26,92% produksi nasional. '
             'Meskipun unggul secara nasional, produksi padi Jawa Timur mengalami perubahan sepanjang tahun. Produksi tertinggi terjadi pada Maret sebesar 2,23 juta ton, sedangkan terendah pada Januari sebesar 474,75 ribu ton. Dari triwulan II ke triwulan III, produksi padi berkurang dari 3,08 juta ton menjadi 2,44 juta ton (turun 20,77%). Sebaliknya, produksi jagung meningkat dari 0,91 menjadi 1,27 juta ton (naik 38,64%).',
             (DATA_LINKS[2][0],DATA_LINKS[2][1])),
            ('Penyebab dan makna',
             'Menurut BI, musim kemarau setelah panen raya Maret–April mengurangi kegiatan tanam dan hasil produksi padi. Berkurangnya pasokan gabah juga berkaitan dengan kenaikan harga beras. Kenaikan produksi jagung merupakan perkembangan positif bagi komoditas pangan lainnya, tetapi kebutuhan beras tetap perlu diperhatikan. '
             'Dengan demikian, pertanian tetap menjadi kekuatan Jawa Timur. Namun, perubahan musim panen tidak hanya berpengaruh pada hasil produksi, tetapi juga berkaitan dengan kebutuhan pekerja dan ketersediaan pangan. Keterbatasan pasokan pangan inilah yang turut memengaruhi perkembangan harga di masyarakat.',
             (BI_PANEN,BI_HARGA_BERAS,PADI_NEWS)),
        ]),
        (3,'Inflasi dan Harga Pangan',[
            ('Hasil',
             'Perubahan pasokan pangan turut memengaruhi harga yang dibayar masyarakat. Indeks Harga Konsumen (IHK) Jawa Timur naik dari 110,03 poin indeks pada Januari menjadi 112,61 poin indeks pada Oktober (naik 2,34% sejak Januari, tahun dasar 2022=100). Inflasi bulanan tertinggi terjadi pada Februari sebesar 0,95%, sedangkan penurunan harga secara umum atau deflasi terbesar terjadi pada Juli sebesar 0,26%. '
             'Sejak Januari, indeks harga kelompok transportasi serta kelompok makanan, minuman dan tembakau meningkat masing-masing sebesar 4,37% dan 3,92%. Salah satu contoh perubahan harga pangan adalah cabai merah yang naik dari Rp28.850 menjadi Rp38.200 per kg (32,41%) berdasarkan pengamatan awal Januari dan Oktober.',
             (DATA_LINKS[3][0],DATA_LINKS[3][2],IHK_JUL,ADDITIONAL_REFS[3][0],DATA_LINKS[3][-1])),
            ('Penyebab dan makna',
             'BPS mengaitkan inflasi Februari dengan kenaikan harga cabai dan beras. Sebaliknya, bertambahnya pasokan bawang merah dan tomat dari hasil panen membantu menurunkan harga pada Juli. Pada Oktober, BPS menjelaskan bahwa kekurangan air mengurangi hasil panen cabai dan tomat ketika permintaan masyarakat masih tinggi. '
             'Kenaikan harga ketika pasokan terbatas dapat mengurangi kemampuan belanja masyarakat apabila pendapatan tidak ikut meningkat. Hal ini berhubungan dengan konsumsi rumah tangga sebagai salah satu komponen PDRB, meskipun tidak berarti seluruh penurunan sumbangan konsumsi disebabkan oleh inflasi. Selain kemampuan belanja masyarakat, kegiatan ekonomi juga bergantung pada investasi untuk mendukung kapasitas produksi.',
             (IHK_FEB,IHK_JUL_NEWS,IHK_OCT,BI_INFLASI)),
        ]),
        (4,'Realisasi Investasi',[
            ('Hasil',
             'Selain konsumsi rumah tangga, investasi berperan dalam mendukung kegiatan usaha dan penambahan kapasitas produksi. Jawa Timur menempati peringkat keempat nasional dengan realisasi investasi Rp110,53 triliun selama Januari–September 2026. Modal dalam negeri (PMDN) mencapai Rp74,27 triliun atau 67,19% dari total, sedangkan modal asing (PMA) mencapai Rp36,26 triliun. '
             'Realisasi investasi mencapai nilai tertinggi pada triwulan II sebesar Rp40,09 triliun, kemudian menurun 5,64% menjadi Rp37,83 triliun pada triwulan III. Dari sisi wilayah, Kota Surabaya menerima investasi terbesar yaitu Rp28,48 triliun.',
             (BKPM_RELEASE,BKPM_Q1,BKPM_Q2,BKPM_Q3)),
            ('Penyebab dan makna',
             'Penurunan realisasi investasi pada triwulan III terutama berasal dari PMDN yang berkurang Rp2,32 triliun, meskipun PMA meningkat Rp0,06 triliun. Penurunan terbesar terjadi pada sektor perdagangan dan reparasi, yaitu dari Rp3,26 menjadi Rp0,97 triliun. '
             'Dari sisi investasi fisik dalam PDRB, BI menjelaskan bahwa pertumbuhan dibandingkan tahun sebelumnya melambat sejalan dengan investasi nonbangunan dan pertumbuhan impor barang modal yang lebih rendah. Meski demikian, pembangunan infrastruktur tetap mendukung investasi fisik. '
             'Realisasi penanaman modal dan investasi fisik dalam PDRB merupakan ukuran yang berbeda, tetapi keduanya memberikan gambaran perkembangan kegiatan investasi. Kaitan antara investasi fisik dan impor barang modal juga menunjukkan pentingnya perdagangan luar negeri dalam mendukung kebutuhan produksi Jawa Timur.',
             (BKPM_Q2,BKPM_Q3,BI_INVEST)),
        ]),
        (5,'Ekspor dan Impor',[
            ('Hasil',
             'Perdagangan luar negeri berperan dalam memenuhi kebutuhan barang dari luar negeri sekaligus memperluas pasar bagi produk Jawa Timur. Selama Januari–Oktober 2026, total ekspor mencapai US$24.493,98 juta dan impor mencapai US$27.575,66 juta. Nilai impor yang lebih tinggi daripada ekspor menyebabkan neraca masih defisit US$3.081,68 juta (sekitar US$3,08 miliar). '
             'Namun, defisit menyempit dari US$1.836,87 juta pada triwulan II menjadi US$546,59 juta pada triwulan III. Pada Oktober, ekspor bahkan mencapai US$3.231,28 juta, lebih tinggi daripada impor sebesar US$2.685,37 juta. Selisih tersebut menghasilkan surplus US$545,91 juta pada bulan Oktober.',
             (DATA_LINKS[5][0],DATA_LINKS[5][1],TRADE_NEWS)),
            ('Penyebab dan makna',
             'Perbaikan neraca perdagangan pada triwulan III terutama didukung oleh berkurangnya nilai impor minyak dan gas (migas) sebesar US$824,19 juta serta meningkatnya ekspor nonmigas sebesar US$478,52 juta dibandingkan triwulan II. '
             'Dalam perbandingan dengan tahun sebelumnya, BI mengaitkan perlambatan impor migas dengan ketersediaan pasokan dari luar negeri, penyesuaian persediaan kilang, dan efisiensi penggunaan energi industri. BPS melalui RRI juga menjelaskan bahwa peningkatan ekspor Oktober secara tahunan terutama didukung produk nonmigas. '
             'Meskipun surplus Oktober belum menutup defisit sebelumnya, penyempitan defisit menjadi perkembangan positif pada perdagangan luar negeri. Neraca ini tidak sama dengan ekspor neto dalam PDRB yang juga mencakup perdagangan antarwilayah dan jasa. Untuk memahami apakah perkembangan kegiatan usaha turut diikuti peningkatan kesempatan kerja, kondisi perdagangan dan investasi perlu dilihat bersama indikator ketenagakerjaan.',
             (BI_PERDAGANGAN,TRADE_NEWS)),
        ]),
        (6,'Ketenagakerjaan',[
            ('Hasil',
             'Di tengah pertumbuhan ekonomi dan perbaikan neraca perdagangan, perkembangan ketenagakerjaan menunjukkan kondisi yang berbeda. Jumlah penduduk bekerja turun dari 24,46 juta orang pada Mei menjadi 24,36 juta orang pada Agustus 2026. Pada periode yang sama, Tingkat Pengangguran Terbuka (TPT) meningkat dari 3,42% menjadi 3,60%, sedangkan tingkat partisipasi angkatan kerja turun dari 75,14% menjadi 74,88%. '
             'Pertanian, kehutanan dan perikanan merupakan sektor yang menyerap pekerja terbanyak (31,67%), disusul perdagangan (17,45%) dan industri (14,89%). Persentase pekerja formal meningkat dari 35,56% pada Februari menjadi 39,27% pada Agustus, tetapi pekerja informal masih mendominasi dengan 60,73%. '
             'TPT lulusan SMK mencapai 6,09%, tertinggi menurut kelompok pendidikan pada Agustus.',
             (DATA_LINKS[6][0],DATA_LINKS[6][1],ADDITIONAL_REFS[6][0],ADDITIONAL_REFS[6][1])),
            ('Penyebab dan makna',
             'BI menjelaskan bahwa berkurangnya kegiatan pertanian saat kemarau dan berakhirnya pekerjaan musiman turut mengurangi penyerapan tenaga kerja. Ini menunjukkan keterkaitan antara perkembangan produksi padi dan kebutuhan pekerja pada sektor yang menjadi penyerap tenaga kerja terbesar. '
             'Kenaikan persentase pekerja formal menjadi perkembangan positif, tetapi penurunan jumlah penduduk bekerja dan kenaikan TPT menunjukkan bahwa kondisi ketenagakerjaan Agustus belum sebaik Mei. Tingginya TPT lulusan SMK menunjukkan perlunya perhatian pada kesempatan kerja bagi kelompok tersebut. Jika keenam aspek dibaca bersama, ekonomi Jawa Timur masih tumbuh dengan dukungan pertanian dan investasi fisik serta neraca perdagangan yang membaik. Namun, pertumbuhan tersebut belum diikuti perbaikan yang merata dalam produksi pangan, keterjangkauan harga, realisasi investasi dan kesempatan kerja.',
             (BI_PANEN,LABOR_NEWS)),
        ]),
    ]
    for i,title,paragraphs in rows:
        accent=THEMES[i][0]
        parts=[]
        for label,body,refs in paragraphs:
            links=' · '.join(direct_ref(r) for r in refs)
            caption='Sumber data:' if label=='Hasil' else 'Rujukan penjelasan:'
            parts.append(f'<p><b>{esc(label)}.</b> {esc(body)}</p><div class="conclusion-refs"><b>{caption}</b> {links}</div>')
        st.markdown(f'<div class="conclusion-row" style="--row-accent:{accent}"><div class="conclusion-title">{i:02d} · {esc(title)}</div>{"".join(parts)}</div>',unsafe_allow_html=True)
