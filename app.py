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
NAMES=['Overview','Pertumbuhan ekonomi','Produksi pangan','Inflasi & harga pangan','Investasi','Ekspor-impor','Ketenagakerjaan','Sintesis lintas topik']
COLORS=['#00847C', '#2563EB', '#7C3AED', '#D62F50', '#168341', '#0369A1']
px.defaults.color_discrete_sequence=COLORS
# Topic-aware palettes: accent, dark banner, pale canvas, soft accent, chart series.
THEMES = {
    0: ('#00847C', '#006A70', '#F2FAF9', '#DDF6F2', ['#00847C', '#2563EB', '#7C3AED', '#D62F50', '#168341', '#0369A1']),
    1: ('#2563EB', '#1747C7', '#F4F8FF', '#E4EEFF', ['#2563EB', '#00847C', '#7C3AED', '#D62F50', '#168341', '#0369A1']),
    2: ('#168341', '#087331', '#F3FAF5', '#DCF5E5', ['#168341', '#2563EB', '#00847C', '#7C3AED', '#D62F50', '#0369A1']),
    3: ('#00847C', '#006D77', '#F2FAFA', '#DDF6F2', ['#00847C', '#2563EB', '#0369A1', '#7C3AED', '#168341', '#D62F50']),
    4: ('#7C3AED', '#6025CC', '#F8F5FF', '#EDE4FF', ['#7C3AED', '#00847C', '#2563EB', '#D62F50', '#168341', '#0369A1']),
    5: ('#007DB8', '#0369A1', '#F2F9FF', '#DFF1FF', ['#007DB8', '#D62F50', '#00847C', '#7C3AED', '#168341', '#2563EB']),
    6: ('#D62F50', '#B91C45', '#FFF5F7', '#FFE3EB', ['#D62F50', '#2563EB', '#00847C', '#7C3AED', '#168341', '#0369A1']),
    7: ('#5145CD', '#3730A3', '#F5F5FF', '#E8E7FF', ['#5145CD', '#00847C', '#007DB8', '#D62F50', '#168341', '#7C3AED']),
    8: ('#3269A8', '#244D86', '#F5F8FC', '#E4EEFB', ['#3269A8', '#00847C', '#D62F50', '#7C3AED', '#168341', '#007DB8']),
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
 'Perbandingan deskriptif antarindikator; bukan hubungan sebab-akibat.']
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
def explain_topic(topic):
    guide=TOPIC_GUIDE[topic]
    accent,dark,_,soft,_=THEMES[topic]
    st.markdown(f'''<style>
    .guide-panel {{background:#fff;border:1px solid #d7e3ec;border-top:3px solid {accent};border-radius:12px;padding:16px 18px;margin:3px 0 10px;color:#193243;}}
    .guide-panel h3 {{font-size:17px!important;font-weight:700!important;color:{dark}!important;line-height:1.4;margin:0 0 12px!important;}}
    .guide-panel dl {{margin:0;}}
    .guide-panel dt {{font-size:14px;font-weight:700;color:#193243;line-height:1.45;margin:0 0 3px;}}
    .guide-panel dd {{font-size:14px;line-height:1.55;color:#435664;margin:0 0 11px;overflow-wrap:anywhere;}}
    .guide-panel dd:last-child {{margin:0;}}
    [data-testid="stMain"] [data-testid="stExpander"] details {{background:#fff!important;border:1px solid #CEDBE6!important;border-radius:12px;}}
    [data-testid="stMain"] [data-testid="stExpander"] summary,
    [data-testid="stMain"] [data-testid="stExpander"] summary p,
    [data-testid="stMain"] [data-testid="stExpander"] summary span,
    [data-testid="stMain"] [data-testid="stExpander"] summary svg {{color:#193243!important;fill:currentColor;}}
    [data-testid="stMain"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stMain"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stMain"] [data-testid="stExpander"] [data-testid="stCaptionContainer"] {{color:#344956!important;}}
    [data-testid="stMain"] [data-testid="stExpander"] code {{color:#193243!important;background:#E7EEF5!important;}}
    .guide-note {{background:{soft};border-radius:8px;padding:10px 12px;margin:12px 0 0;color:#253b4d;font-size:12px;line-height:1.5;}}
    </style>''',unsafe_allow_html=True)
    left,right=st.columns([1.15,1],gap='medium')
    def render_panel(title,items,note=''):
        terms=''.join(f'<dt>{esc(term)}</dt><dd>{esc(desc)}</dd>' for term,desc in items)
        foot=f'<div class="guide-note">{esc(note)}</div>' if note else ''
        st.markdown(f'<div class="guide-panel"><h3>{esc(title)}</h3><dl>{terms}</dl>{foot}</div>',unsafe_allow_html=True)
    with left:
        render_panel('Pengertian topik dan indikator',guide['defs'])
    with right:
        render_panel('Faktor yang dapat memengaruhi',guide['drivers'],guide['extra'])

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
        return f'Tertinggi: {labels[hi]} ({shown(data[hi])}); terendah: {labels[lo]} ({shown(data[lo])})'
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

TITLE_MAP = {'PDRB riil': 'PDRB Jawa Timur pada Harga Konstan',
 'Lima sektor terbesar': 'Lima Sektor dengan Bagian PDRB Terbesar',
 'PDRB nominal dan riil': 'PDRB pada Harga Berlaku dan Harga Konstan',
 'Pertumbuhan riil antartriwulan': 'Pertumbuhan Ekonomi per Triwulan',
 'Kontribusi 17 sektor': 'Bagian 17 Sektor dalam PDRB',
 'Struktur pengeluaran': 'Bagian PDRB menurut Jenis Pengeluaran',
 'Sumber pertumbuhan Q-to-Q': 'Sumbangan Setiap Sektor terhadap Pertumbuhan Ekonomi',
 'Perubahan sumbangan pertumbuhan antartriwulan': 'Perubahan Sumbangan Sektor dari Triwulan II ke III',
 'Pangsa ekonomi vs pertumbuhan sektor': 'Bagian PDRB dan Pertumbuhan Setiap Sektor',
 'Produksi bulanan': 'Produksi komoditas terpilih per Bulan',
 'Kontribusi terhadap nasional': 'Bagian Produksi komoditas Jawa Timur dari Produksi Indonesia',
 'Produksi kumulatif': 'Total Produksi komoditas terpilih sampai Bulan yang Dipilih',
 'Perubahan produksi terhadap bulan sebelumnya': 'Perubahan Produksi komoditas terpilih dari Bulan Sebelumnya',
 'Indeks harga konsumen': 'Indeks Harga Konsumen (IHK)',
 'Inflasi umum MtM': 'Inflasi dan Deflasi per Bulan',
 'Perubahan harga Jan–Okt': 'Perubahan Harga 10 Jenis Pangan, Januari–Oktober',
 'Perubahan IHK menurut kelompok pengeluaran': 'Perubahan IHK menurut Kelompok Pengeluaran',
 'Investasi per triwulan': 'Jumlah Investasi per Triwulan',
 'Komposisi sumber modal': 'Bagian PMA dan PMDN',
 '10 wilayah terbesar': '10 Kabupaten/Kota dengan Investasi Terbesar',
 '10 sektor terbesar': '10 Sektor dengan Investasi Terbesar',
 'Ekspor dan impor': 'Nilai Ekspor dan Impor per Bulan',
 'Neraca bulanan': 'Neraca Perdagangan per Bulan',
 'Neraca perdagangan': 'Neraca Perdagangan per Bulan',
 'Pengangguran terbuka': 'Tingkat Pengangguran Terbuka (TPT)',
 'Status formal dan informal': 'Pekerja Formal dan Informal',
 'Struktur jam kerja': 'Pekerja menurut Jam Kerja',
 'Partisipasi angkatan kerja menurut gender': 'TPAK Laki-Laki dan Perempuan',
 '10 sektor penyerap pekerja': '10 Sektor dengan Pekerja Terbanyak',
 'TPT menurut pendidikan': 'Tingkat Pengangguran menurut Pendidikan',
 'TPAK Jawa Timur': 'Tingkat Partisipasi Angkatan Kerja (TPAK)',
 'Penduduk bekerja menurut pendidikan': 'Pekerja menurut Tingkat Pendidikan',
 'TPAK dan TPT 38 kabupaten/kota': 'TPAK dan TPT di 38 Kabupaten/Kota',
 'Padi dan harga beras': 'Indeks produksi padi dan harga beras Jawa Timur (Januari=100)',
 'Pertumbuhan riil Q-to-Q': 'Pertumbuhan ekonomi riil Jawa Timur terhadap triwulan sebelumnya',
 'Komposisi lima lapangan usaha terbesar dan sektor lainnya dalam PDRB Jawa Timur': 'Bagian Lima Sektor Terbesar dan '
                                                                                    'Sektor Lainnya',
 'Pertumbuhan riil 17 lapangan usaha Jawa Timur terhadap triwulan sebelumnya': 'Pertumbuhan Ekonomi 17 Sektor per '
                                                                               'Triwulan',
 'Sumbangan komponen pengeluaran terhadap pertumbuhan ekonomi Jawa Timur': 'Sumbangan Jenis Pengeluaran terhadap '
                                                                           'Pertumbuhan Ekonomi',
 'Perubahan IHK tiap kelompok terhadap Januari menurut bulan': 'Perubahan IHK Setiap Kelompok dibanding Januari',
 'Komposisi investasi PMA dan PMDN menurut kabupaten/kota': 'PMA dan PMDN menurut Kabupaten/Kota',
 'Investasi menurut sektor dan jenis modal': 'Investasi menurut Sektor dan Jenis Modal',
 'Komposisi angkatan kerja Jawa Timur menurut status kegiatan': 'Jumlah Penduduk Bekerja dan Pengangguran'}
FIXED_SCOPE={'PDRB riil':'Triwulan I–III','PDRB nominal dan riil':'Triwulan I–III','Pertumbuhan riil antartriwulan':'Triwulan II–III','Lima sektor terbesar':'Triwulan III','Inflasi umum MtM':'Januari–Oktober','Pengangguran terbuka':'Februari, Mei, Agustus','Status formal dan informal':'Februari, Mei, Agustus','Struktur jam kerja':'Februari, Mei, Agustus','Partisipasi angkatan kerja menurut gender':'Februari, Mei, Agustus','TPAK Jawa Timur':'Februari, Mei, Agustus','TPAK dan TPT 38 kabupaten/kota':'Agustus','Padi dan harga beras':'Januari–Oktober','Pertumbuhan riil Q-to-Q':'Triwulan II–III'}
def chart(fig,*keys,height=320,reading=None,question=None):
    global chart_no
    chart_no+=1
    title=fig.layout.title.text or ''; horizontal=any(getattr(t,'orientation',None)=='h' for t in fig.data)
    topic=topic_for_keys(keys,active_topic) if active_topic in (0,7) else active_topic
    accent,dark,_,soft,palette=THEMES[topic]
    if topic!=active_topic and not (topic==5 and {str(t.name) for t in fig.data}=={'Surplus','Defisit'}):
        remap=dict(zip(COLORS,palette))
        for trace in fig.data:
            if trace.type=='scatter':
                if isinstance(trace.line.color,str) and trace.line.color in remap:trace.line.color=remap[trace.line.color]
                if isinstance(trace.marker.color,str) and trace.marker.color in remap:trace.marker.color=remap[trace.marker.color]
            elif trace.type=='bar' and isinstance(trace.marker.color,str) and trace.marker.color in remap:
                trace.marker.color=remap[trace.marker.color]
            elif trace.type=='pie' and trace.marker.colors is not None:
                trace.marker.colors=[remap.get(c,c) for c in trace.marker.colors]

    base=title.split(' • ')[0]; displayed=TITLE_MAP.get(base,base)
    scope=FIXED_SCOPE.get(base,current_period)
    if active_topic==3 and base=='Inflasi umum MtM':scope='Januari–Oktober'
    if active_topic==3 and base=='Indeks harga konsumen':displayed='IHK '+group+' per Bulan'
    if active_topic==2 and base in ('Produksi bulanan','Produksi kumulatif','Kontribusi terhadap nasional','Perubahan produksi terhadap bulan sebelumnya'):displayed=displayed.replace('komoditas terpilih',kom.lower()).replace('komoditas Jawa Timur',kom.lower()+' Jawa Timur')
    if active_topic==6 and base.startswith(('10 TPT','10 TPAK')):displayed=base.replace('10 ','10 Kabupaten/Kota dengan ',1)
    if active_topic==3 and base.startswith('Harga '):displayed=base+' per Bulan'
    if active_topic==5 and base.startswith('Struktur '):displayed='Nilai '+base.split(' ',1)[1]+' Migas dan Nonmigas'
    if active_topic==5 and base.startswith('Neraca kumulatif'):displayed='Total Neraca Perdagangan sampai Bulan Pilihan'
    if active_topic==5 and base.startswith('Rasio ekspor'):displayed='Perbandingan Ekspor dan Impor per Bulan'
    if active_topic==0 and base=='Neraca perdagangan':scope='Januari–Oktober'
    if active_topic==7 and base=='Investasi per triwulan':scope='Triwulan I–III'
    if active_topic==6 and base.startswith(('10 TPT','10 TPAK')):scope='Agustus'
    unit_label=title.split(' • ',1)[1] if ' • ' in title else ''
    question=' · '.join(x for x in [scope+' 2026' if '2026' not in scope else scope,unit_label] if x)
    if base=='Pangsa ekonomi vs pertumbuhan sektor':question+=' · X: bagian PDRB; Y: pertumbuhan; ukuran titik: ADHB'
    if base=='TPAK dan TPT 38 kabupaten/kota':question+=' · X: TPAK; Y: TPT'
    if base=='Perubahan IHK menurut kelompok pengeluaran':question+=' · Bukan sumbangan terhadap inflasi'
    if active_topic==4:question+=' · Total investasi pada pilihan' 
    labels=horizontal_labels(fig) if horizontal else []
    if horizontal:
        # Give each category its own row. Dense charts use full width in pair().
        import textwrap
        wrap_width=46 if len(labels)>=13 else 32
        wrapped=['<br>'.join(textwrap.wrap(SHORT_LABELS.get(v,v),wrap_width,break_long_words=False)) for v in labels]
        lines=max((x.count('<br>')+1 for x in wrapped),default=1)
        height=max(280, 80+len(labels)*max(30,lines*16+10))
    elif height>420:height=max(height,480)
    with st.container(border=True):
        st.markdown(f'<div class="panel-title">{esc(displayed)}</div><div class="question">{esc(question)}</div>',unsafe_allow_html=True)
        summary=reading or chart_reading(fig)
        if any(t.type=='bar' and t.orientation=='h' for t in fig.data) and {str(t.name) for t in fig.data} in ({'Naik','Turun'},):
            ordered=sorted([(str(c),float(v)) for t in fig.data for c,v in zip(t.y,t.x)],key=lambda z:z[1],reverse=True)
            fig.update_yaxes(categoryorder='array',categoryarray=[c for c,_ in ordered],autorange='reversed')
        if all(t.type=='bar' and t.orientation!='h' for t in fig.data):
            cats=list(dict.fromkeys(str(c) for t in fig.data for c in t.x))
            short=[m[:3] for m in MONTHS]
            if cats and set(cats).issubset(short):fig.update_xaxes(categoryorder='array',categoryarray=[m for m in short if m in cats])
        fig.update_layout(title=None,template='plotly_white',height=height,margin=dict(l=12,r=24,t=28,b=34),paper_bgcolor=soft,plot_bgcolor=soft,font=dict(family='Segoe UI, Arial, sans-serif',size=13,color='#344956'),legend=dict(orientation='h',yanchor='bottom',y=1.01,x=0,title_text=''),hoverlabel=dict(bgcolor=dark,font_color='white'),separators=',.',hovermode='closest')
        fig.update_xaxes(title=None,automargin=True,showgrid=horizontal,gridcolor='#C5D5E2',tickfont=dict(size=12,color='#344956'))
        fig.update_yaxes(title=None,automargin=True,showgrid=not horizontal,gridcolor='#C5D5E2',zerolinecolor='#a9b9be',tickfont=dict(size=12,color='#344956'))
        # Solid colors: no hatching. Distinguish lines with markers and dash styles.
        scatter_traces=[t for t in fig.data if t.type=='scatter' and 'lines' in (t.mode or '')]
        for j,t in enumerate(scatter_traces):
            t.update(opacity=1,line=dict(width=3,dash=['solid','dash','dot','dashdot','longdash','longdashdot'][j%6]),marker=dict(size=8,symbol=['circle','square','diamond','triangle-up','cross','x'][j%6]))
        bar_traces=[t for t in fig.data if t.type=='bar']
        signed_chart=bool(bar_traces) and {str(t.name) for t in bar_traces} in ({'Naik','Turun'},{'Inflasi','Deflasi'},{'Surplus','Defisit'})
        for t in bar_traces:
            t.update(opacity=1,marker=dict(opacity=1,line=dict(width=0),pattern=dict(shape='')))
            if signed_chart:
                vals=t.x if t.orientation=='h' else t.y
                percent='%' in title
                t.update(text=[f'{float(v):+,.2f}'.replace(',','@').replace('.',',').replace('@','.')+('%' if percent else '') if pd.notna(v) else '' for v in vals],textposition='outside',textfont=dict(size=12,color='#243746'),cliponaxis=False)
        if signed_chart:
            # Add space for signed labels, without changing the data or baseline.
            horizontal_signed=any(t.orientation=='h' for t in bar_traces)
            vals=[float(v) for t in bar_traces for v in (t.x if horizontal_signed else t.y) if pd.notna(v)]
            if vals:
                lo=min(0,min(vals));hi=max(0,max(vals));pad=max((hi-lo)*.22,.01)
                if horizontal_signed:fig.update_xaxes(range=[lo-pad,hi+pad],zeroline=True,zerolinecolor='#7A8D9A',zerolinewidth=1)
                else:fig.update_yaxes(range=[lo-pad,hi+pad],zeroline=True,zerolinecolor='#7A8D9A',zerolinewidth=1)
        for t in fig.data:
            if t.type=='pie':
                fig.update_layout(legend=dict(orientation='h',yanchor='top',y=-.08,x=0),margin=dict(l=15,r=15,t=15,b=115))
                t.update(opacity=1,textinfo='percent',textposition='inside',insidetextfont=dict(size=13,color='#FFFFFF'),marker_line_color=soft,marker_line_width=2,hovertemplate='%{label}<br>%{percent:.2%}<br>Nilai: %{value:,.2f}<extra></extra>')
                if 'pattern' in t.marker._valid_props:
                    t.update(marker_pattern=dict(shape=''))
        if horizontal:
            fig.update_yaxes(tickmode='array',tickvals=labels,ticktext=wrapped,automargin=True)
            fig.update_layout(bargap=.32)
            # Outside values + clear zero line; retain original categories in hover.
            if not signed_chart and len(bar_traces)==1:
                t=bar_traces[0];vals=[float(v) for v in t.x if pd.notna(v)]
                unit='%' if '%' in title else ''
                t.update(text=[fmt(v)+unit if pd.notna(v) else '' for v in t.x],textposition='outside',textfont=dict(size=12,color='#193243'),cliponaxis=False)
                if vals:
                    lo=min(0,min(vals));hi=max(0,max(vals));pad=max((hi-lo)*.18,.0001)
                    fig.update_xaxes(range=[lo-pad if lo<0 else 0,hi+pad],zeroline=True,zerolinecolor='#9AABB5')
        # All categorical legends use a dark explicit font and meaningful names.
        # Continuous and hierarchical diagrams get separate, readable colour keys.
        trace_labels={
            'PDRB riil':'PDRB harga konstan (ADHK)',
            'Pertumbuhan riil antartriwulan':'Pertumbuhan ekonomi Jawa Timur',
            'Kontribusi 17 sektor':'Bagian PDRB (%)',
            'Struktur pengeluaran':'Bagian PDRB (%)',
            'Pertumbuhan riil 17 lapangan usaha Jawa Timur terhadap triwulan sebelumnya':'Pertumbuhan sektor (%)',
            'Sumber pertumbuhan Q-to-Q':'Sumbangan pertumbuhan (poin persentase)',
            'Sumbangan komponen pengeluaran terhadap pertumbuhan ekonomi Jawa Timur':'Sumbangan pertumbuhan (poin persentase)',
            'Perubahan sumbangan pertumbuhan antartriwulan':'Perubahan sumbangan (poin persentase)',
            'Pertumbuhan lima sektor terbesar':'Pertumbuhan sektor (%)',
            'Indeks harga konsumen':'Indeks harga konsumen',
            '10 wilayah terbesar':'Nilai investasi',
            '10 sektor terbesar':'Nilai investasi',
            'Rasio ekspor terhadap impor':'Rasio ekspor terhadap impor (%)',
            'Neraca kumulatif dalam rentang pilihan':'Neraca perdagangan kumulatif',
            '10 sektor penyerap pekerja':'Bagian penduduk bekerja (%)',
            'TPT menurut pendidikan':'Tingkat pengangguran terbuka (%)',
            'TPAK Jawa Timur':'Partisipasi angkatan kerja (%)',
            'Penduduk bekerja menurut pendidikan':'Bagian penduduk bekerja (%)',
        }
        if active_topic==2:
            trace_labels.update({
                'Produksi bulanan':f'Produksi {kom.lower()} (ton)',
                'Kontribusi terhadap nasional':'Kontribusi Jawa Timur (%)',
                'Perubahan produksi terhadap bulan sebelumnya':'Perubahan produksi (%)',
                'Produksi kumulatif':f'Total produksi {kom.lower()} (ton)',
            })
        if active_topic==3 and base=='Indeks harga konsumen':
            trace_labels[base]='IHK '+group
        is_special=any(t.type in ('heatmap','treemap') for t in fig.data)
        for t in fig.data:
            if t.type in ('bar','scatter','pie'):
                t.update(showlegend=True)
                if t.type!='pie':
                    rename={'ADHB':'Harga berlaku (ADHB)','ADHK':'Harga konstan (ADHK)','Non Migas':'Nonmigas','Provinsi lain':'Provinsi lainnya'}
                    if t.name in rename:t.update(name=rename[t.name])
                    if not t.name or len(fig.data)==1 and base in trace_labels:
                        t.update(name=trace_labels.get(base,displayed))
        if not is_special:
            fig.update_layout(showlegend=True,legend=dict(font=dict(family='Segoe UI, Arial, sans-serif',size=13,color='#193243'),bgcolor=soft,borderwidth=0,title_text='',traceorder='normal'))
            if any(t.type=='pie' for t in fig.data):
                n=max(len(t.labels) for t in fig.data if t.type=='pie')
                if n>3:
                    fig.update_layout(margin=dict(b=170),height=height+55)
                    height+=55
            else:
                n=len(fig.data)+sum(bool(sh.showlegend) for sh in (fig.layout.shapes or []))
                fig.update_layout(margin=dict(t=70 if n>=3 else 52))
        else:
            if any(t.type=='heatmap' for t in fig.data):
                for t in fig.data:
                    if t.type=='heatmap':
                        t.update(colorbar=dict(title=dict(text='Perubahan (%)',font=dict(color='#193243')),tickfont=dict(color='#193243')))
                st.markdown('<div class="graph-color-key"><span><i style="background:#244A91"></i>Turun dibanding Januari</span><span><i style="background:#F3F8FB;border:1px solid #A7B8C4"></i>Sama dengan Januari</span><span><i style="background:#00847C"></i>Naik dibanding Januari</span></div>',unsafe_allow_html=True)
            if any(t.type=='treemap' for t in fig.data):
                st.markdown('<div class="graph-color-key"><span><i style="background:#7C3AED"></i>PMA</span><span><i style="background:#00847C"></i>PMDN</span><span><i style="background:#9CA3AF"></i>Total sektor (PMA dan PMDN)</span><span>Luas kotak: nilai investasi</span></div>',unsafe_allow_html=True)
        unit='%' if '%' in title else ' pp' if 'persen poin' in title else ' juta USD' if 'juta USD' in title else ' triliun Rp' if ('triliun Rp' in title or 'triliun rupiah' in title) else ' ton' if 'ton' in title else ' poin indeks' if 'poin indeks' in title else ''
        for trace in fig.data:
            name=esc(trace.name or title.split(' • ')[0])
            if trace.type in ('bar','scatter') and not (trace.type=='bar' and trace.customdata is not None) and not (trace.type=='scatter' and 'lines' not in (trace.mode or '')):
                horiz=getattr(trace,'orientation',None)=='h'
                trace.hovertemplate=('%{y}<br>'+name+': %{x:,.2f}'+unit if horiz else '%{x}<br>'+name+': %{y:,.2f}'+unit)+'<extra></extra>'
            if trace.type=='bar' and not horizontal and not signed_chart and len(bar_traces)==1:
                trace.update(text=[fmt(v)+unit if pd.notna(v) else '' for v in trace.y],textposition='auto',textfont=dict(size=12))
        if active_topic==2 and bar_traces and not horizontal:
            fig.update_traces(textangle=0,selector=dict(type='bar'))
            if base=='Perubahan produksi terhadap bulan sebelumnya':
                vals=[float(v) for t in bar_traces for v in t.y if pd.notna(v)]
                if vals:
                    lo=min(0,min(vals));hi=max(0,max(vals));pad=max((hi-lo)*.18,2)
                    fig.update_yaxes(range=[lo-pad,hi+pad],zeroline=True,zerolinecolor='#7A8D9A')
                for t in bar_traces:
                    t.update(text=[signed(v) if pd.notna(v) else '' for v in t.y],textangle=0,textposition='outside',textfont=dict(size=13,color='#193243'),cliponaxis=False)
                fig.update_layout(uniformtext_minsize=12,uniformtext_mode='show',bargap=.38)
                fig.update_xaxes(tickangle=0)
        if not horizontal and all(t.type in ('bar','scatter') for t in fig.data) and not any(t.type=='scatter' and 'lines' not in (t.mode or '') for t in fig.data):
            if unit_label:fig.update_yaxes(title=unit_label)
        if horizontal and '%' in title:fig.update_xaxes(title='Persen (%)')
        elif horizontal and 'persen poin' in title:fig.update_xaxes(title='Persen poin')
        elif horizontal and 'ton' in title:fig.update_xaxes(title='Ton')
        elif horizontal and 'triliun Rp' in title:fig.update_xaxes(title='Triliun rupiah')
        if 'Pangsa ekonomi vs' in title:fig.update_xaxes(title='Bagian PDRB (%)');fig.update_yaxes(title='Pertumbuhan Q-to-Q (%)')
        if 'TPAK dan TPT 38' in title:fig.update_xaxes(title='TPAK (%)');fig.update_yaxes(title='TPT (%)')
        if any(t.type in ('heatmap','treemap') for t in fig.data):
            st.plotly_chart(fig,use_container_width=True,theme=None,config={'displaylogo':False},key=f'plot_{active_topic}_{chart_no}')
        else:render_focus_chart(fig,height,f'JEI2026_{NAMES.index(page):02d}_{chart_no:02d}')
        st.markdown(f'<div class="chart-insight"><b style="color:{dark}">KETERANGAN GRAFIK</b>{esc(summary)}</div>',unsafe_allow_html=True)
def pair(a,b):
    if any(len(horizontal_labels(spec[0]))>=13 for spec in (a,b)):
        for fig,keys,h in (a,b):chart(fig,*keys,height=h)
        return
    c=st.columns(2)
    for col, spec in zip(c,[a,b]):
        fig,keys,h=spec
        with col:chart(fig,*keys,height=h)
def spec(fig,keys,h=320):return (fig,keys,h)
def hbar(d,x,y,title,color=None):
    d=d.sort_values(x,ascending=False)
    f=px.bar(d,x=x,y=y,orientation='h',title=title,color=color,category_orders={y:d[y].tolist()})
    f.update_yaxes(categoryorder='array',categoryarray=d[y].tolist(),autorange='reversed')
    return f
def donut(labels,values,title,center,colors=None):
    import plotly.graph_objects as go
    f=go.Figure(go.Pie(labels=labels,values=values,hole=.63,sort=False,marker=dict(colors=colors or COLORS)))
    f.update_layout(title=title,annotations=[dict(text=center,x=.5,y=.5,showarrow=False,font=dict(size=17,color='#193243'))])
    return f

def line(d,x,y,title,labels=None):return px.line(d,x=x,y=y,markers=True,title=title,labels=labels or {})
def bar(d,x,y,title,**kwargs):
    if x in ('bulan','periode') and 'category_orders' not in kwargs:
        kwargs['category_orders']={x:d[x].drop_duplicates().tolist()}
    return px.bar(d,x=x,y=y,title=title,**kwargs)
def label_month(d):return d.assign(bulan=d.bulan.str[:3])
def qfilter(d,key):return st.selectbox('Triwulan fokus',sorted(d.triwulan.unique()),index=len(d.triwulan.unique())-1,format_func=lambda x:f'Triwulan {int(x)}',key=key)
def go(name):st.session_state['page']=name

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
TOPIC_SUMMARIES = {
1: ('PDRB','Triwulan I–III 2026',[
    ('Kondisi ekonomi','Ekonomi Jawa Timur masih tumbuh. Nilai PDRB harga konstan naik dari Rp538,59 triliun pada triwulan II menjadi Rp548,27 triliun pada triwulan III. Pertumbuhan dari triwulan sebelumnya melambat dari 2,85% menjadi 1,80%. Dibanding triwulan III tahun 2025, ekonomi tumbuh 5,82%.',(ECON_NEWS,ECON_ANTARA,BI_REGIONAL)),
    ('Apa yang membuat pertumbuhan melambat?','Dari hasil olah data, sumbangan pertumbuhan pertanian berkurang paling besar dari triwulan II ke III, meskipun sektor itu tetap tumbuh 6,29%. Konsumsi rumah tangga juga hampir tidak bertambah dibanding triwulan II. BI menjelaskan panen raya telah berlalu dan musim kemarau membatasi kegiatan hortikultura. Penjelasan BI memberi konteks, bukan bukti langsung seluruh perlambatan antartriwulan.',(bi_ref('Bab I §1.3.3','14–15',39),bi_ref('Bab V §5.2.1','86–87',111))),
    ('Apa yang menopang ekonomi?','Pertanian dan pembentukan aset tetap (PMTB, misalnya bangunan dan mesin) masih membantu pertumbuhan antartriwulan. Untuk perbandingan tahunan, BI menjelaskan aktivitas konsumsi, perjalanan masyarakat dan perdagangan neto ikut mendukung pertumbuhan; laju investasi dan konsumsi pemerintah lebih landai.',(BI_REGIONAL,)),
], 'Ekonomi Jawa Timur hingga triwulan III tetap tumbuh, tetapi pertumbuhannya dari triwulan sebelumnya melambat. Data belum mencakup setahun penuh.'),
2: ('Pertanian dan Pangan','Januari–Oktober 2026',[
    ('Kondisi produksi','Berdasarkan data yang diolah, Jawa Timur berada pada peringkat pertama produksi padi (9,66 juta ton GKG; 18,43% nasional) dan jagung (3,89 juta ton pipilan kering kadar air 14%; 26,92% nasional) pada Januari–Oktober. Dari triwulan II ke III, padi turun 20,77% menjadi 2,44 juta ton, sedangkan jagung naik 38,64% menjadi 1,27 juta ton.',()),
    ('Mengapa padi turun?','Panen terbesar terjadi pada Maret (2,23 juta ton GKG). Menurut BPS melalui ANTARA dan kajian BI, setelah panen raya Maret–April, aktivitas tanam berkurang saat musim kemarau. Berkurangnya panen bisa mengurangi pasokan, walaupun stok dan distribusi juga berpengaruh.',(PADI_NEWS,bi_ref('Bab V §5.2.1','86–87',111))),
    ('Mengapa jagung berbeda?','Dalam data, produksi jagung Agustus (545.135 ton) lebih tinggi daripada Juli (323.245 ton). Dinas Pertanian Jatim menjelaskan kekeringan hanya menyebabkan gagal panen di sebagian kecil lahan jagung, sehingga pasokan pakan diperkirakan tetap mencukupi. Data ini belum memisahkan pengaruh luas panen dan hasil per hektare.',(JAGUNG_NEWS,)),
], 'Jawa Timur memiliki kapasitas produksi pangan yang besar, tetapi hasil panen padi dan jagung bergerak berbeda menurut musim. Penurunan padi dapat mengurangi pasokan beras apabila stok dan pasokan daerah lain tidak mencukupi.'),
3: ('Inflasi dan Harga Pangan','Januari–Oktober 2026',[
    ('Kondisi harga','IHK umum naik dari 110,03 menjadi 112,61 poin indeks (2022=100), atau 2,34% dibanding Januari. Inflasi bulanan tertinggi terjadi pada Februari (0,95%) dan terendah pada Juli (-0,26%). Oktober mencatat inflasi bulanan 0,07%.',(IHK_JAN,IHK_FEB,IHK_JUL,IHK_OCT)),
    ('Mengapa harga berubah?','BPS menjelaskan Februari dipengaruhi kenaikan harga cabai, emas perhiasan dan beberapa bahan pangan. Pada Juli, pasokan hortikultura membaik dan harga emas turun. Pada Oktober, kondisi cuaca kering mengurangi pasokan cabai dan tomat sehingga harganya naik.',(IHK_FEB,IHK_JUL_NEWS,IHK_OCT)),
    ('Mengapa Perawatan Pribadi dan Jasa Lainnya sering minus?','IHK kelompok ini turun dari 133,81 poin indeks pada Januari menjadi 132,09 pada Oktober (turun 1,29%). Kelompok tersebut juga mencakup emas perhiasan. Penurunan harga emas pada Juli adalah salah satu faktor yang dilaporkan BPS. Angka negatif dibanding Januari bukan berarti setiap bulan atau semua barang dalam kelompok itu turun.',(IHK_JUL_NEWS,)),
    ('Dampak terhadap daya beli','Inflasi mengukur kenaikan harga secara umum. Jika pendapatan tidak naik secepat harga, daya beli bisa berkurang. Data IHK tidak mengukur langsung perubahan pendapatan rumah tangga.',(BI_INFLASI,)),
], 'Harga umum meningkat selama periode pengamatan. Perubahan pasokan, permintaan dan harga komoditas tertentu membantu menjelaskan kenaikan dan penurunan harga.'),
4: ('Realisasi Investasi','Triwulan I–III 2026',[
    ('Kondisi investasi','Total realisasi Januari–September mencapai Rp110,53 triliun. Triwulan III mencapai Rp37,83 triliun, turun 5,64% dibanding triwulan II (Rp40,09 triliun). Namun, dibanding triwulan III tahun 2025, BI mencatat kenaikan 24,41%.',(BKPM_RELEASE,bi_ref('Boks investasi','117',142))),
    ('Mengapa jumlahnya turun?','Dari hasil pengolahan LKPM, PMDN turun Rp2,32 triliun sementara PMA naik Rp0,06 triliun. Penurunan terbesar berasal dari sektor perdagangan dan reparasi, sedangkan industri makanan mencatat kenaikan terbesar. Angka ini menjelaskan bagian yang berubah; alasan keputusan setiap perusahaan tidak tersedia.',()),
    ('Konteks investasi dan dampak ekonomi','BI menjelaskan pertumbuhan pembentukan aset tetap tahunan lebih landai sejalan dengan melemahnya pertumbuhan investasi mesin dan perlengkapan. Pembangunan infrastruktur dan sejumlah industri masih mendukung kegiatan investasi. Investasi dapat menambah kapasitas produksi dan peluang kerja. Data LKPM berbeda cakupannya dari PMTB.',(bi_ref('Bab I §1.2.2','7–8',32),BKPM_RELEASE)),
], 'Realisasi investasi turun dibanding triwulan sebelumnya, tetapi meningkat dibanding triwulan III tahun 2025. Investasi tetap berperan dalam kegiatan ekonomi.'),
5: ('Ekspor dan Impor','Januari–Oktober 2026',[
    ('Kondisi perdagangan','Ekspor mencapai US$24.493,98 juta dan impor US$27.575,66 juta, sehingga terjadi defisit US$3.081,68 juta. Defisit triwulan III lebih kecil daripada triwulan II, dan Oktober mencatat surplus US$545,91 juta.',(TRADE_NEWS,TRADE_BALANCE)),
    ('Mengapa neraca membaik?','Dari hasil olah data, ekspor nonmigas naik US$478,52 juta dan impor migas berkurang US$824,19 juta dari triwulan II ke III. BI menjelaskan perlambatan impor migas secara tahunan antara lain karena pasokan dari luar negeri berkurang, penyesuaian stok kilang dan efisiensi energi industri.',(bi_ref('Bab I §1.2.3','10',35),)),
    ('Mengapa Oktober surplus?','Ekspor naik 21,79% dibanding September, terutama dari nonmigas, sedangkan impor turun 2,87%. RRI mengutip BPS bahwa nilai ekspor nonmigas menopang ekspor Oktober. Data yang tersedia belum menunjukkan sumbangan setiap komoditas terhadap kenaikan bulanan.',(TRADE_NEWS,)),
    ('Dampak terhadap ekonomi dan harga','Ekspor dapat menambah permintaan bagi produsen. Impor bahan baku dan barang modal juga menunjang produksi, tetapi kenaikan harga barang impor dapat meningkatkan biaya produksi. Nilai impor yang naik sendiri bukan bukti harga barang pasti naik.',(BI_INFLASI,BI_REGIONAL)),
], 'Neraca perdagangan Januari–Oktober masih defisit, tetapi membaik pada triwulan III dan surplus pada Oktober. Defisit berarti nilai impor lebih besar daripada ekspor, bukan otomatis kerugian.'),
6: ('Ketenagakerjaan','Februari, Mei, dan Agustus 2026',[
    ('Kondisi tenaga kerja','Tingkat pengangguran terbuka naik dari 3,42% pada Mei menjadi 3,60% pada Agustus. Penduduk bekerja berkurang dari 24,46 menjadi 24,36 juta orang. Namun dibanding Agustus 2025, tingkat pengangguran turun dari 3,88% menjadi 3,60%.',(LABOR_BPS,bi_ref('Bab V, Tabel 5.1','87',112))),
    ('Mengapa tenaga kerja berkurang?','BI menjelaskan panen raya berakhir, musim kemarau mengurangi kegiatan tanam, dan kontrak musiman di perdagangan selesai. Hal tersebut mengurangi kebutuhan sebagian tenaga kerja, termasuk pekerja paruh waktu.',(bi_ref('Bab V §5.2.1','86–87',111),)),
    ('Perubahan jenis pekerjaan','Porsi pekerja formal meningkat dari 36,18% pada Mei menjadi 39,27% pada Agustus. BI mengaitkan peningkatan pekerja formal secara tahunan dengan kegiatan konstruksi, transportasi dan akomodasi. Di sisi lain, TPT lulusan SMK pada Agustus sebesar 6,09%, tertinggi menurut pendidikan dalam dataset.',(bi_ref('Bab V §5.2.1','86–88',111),LABOR_NEWS)),
    ('Dampak kepada masyarakat','Kesempatan kerja dapat memengaruhi pendapatan dan kemampuan membeli barang dan jasa. Data jumlah pekerja saja tidak menunjukkan besar pengaruhnya terhadap PDRB.',(bi_ref('Bab V §5.2.1','86–87',111),)),
], 'Kondisi pasar kerja Agustus melemah dibanding Mei, tetapi secara tahunan pengangguran menurun dan porsi pekerja formal meningkat.')
}

# Specific cross-checks against publicly accessible publications; never imply
# that every row has been verified where the actual dated source file is missing.
DATA_CHECKS={
1: ('Angka utama Triwulan III cocok: ADHB Rp953,79 triliun, ADHK Rp548,27 triliun dan pertumbuhan 1,80% antartriwulan sesuai pemberitaan rilis BPS. BI juga mencatat pertumbuhan tahunan 5,82%. Tabel BPS versi 5 Agustus menampilkan ADHB triwulan II Rp930,00 triliun, sedangkan snapshot olahan Rp929,92 triliun. Tanggal publikasi tabel berbeda; versi terbaru per sektor belum dapat dicocokkan seluruhnya.',(ECON_NEWS,ECON_ANTARA,BI_REGIONAL,BPS_ECON_OLD)),
2: ('Padi Januari–September sebesar 9,14 juta ton dan Maret 2,23 juta ton sesuai penjelasan BPS dalam rilis 2 November setelah pembulatan. Namun tabel BPS versi 1 Oktober masih mencatat angka September/Oktober berbeda; kajian BI juga mencatat produksi triwulan III 2,53 juta ton padi dan 1,23 juta ton jagung (data olahan 2,44 dan 1,27 juta ton). Angka produksi masih sementara; total jagung serta seluruh baris provinsi belum terverifikasi terhadap versi tabel yang dipakai saat pengolahan.',(PADI_NEWS,PADI_TABLE,bi_ref('Bab I §1.3.3','14',39))),
3: ('IHK Januari 110,03, Juli 111,88 dan Oktober 112,61 cocok dengan rilis BPS dan pemberitaan BPS. Inflasi Februari 0,95%, Juli -0,26% dan Oktober 0,07% juga cocok. Perhitungan bulanan dari indeks sesuai rilis setelah pembulatan. Rincian harga PIHPS per komoditas serta semua kelompok IHK belum dicocokkan baris demi baris.',(IHK_JAN,IHK_FEB,IHK_JUL,IHK_OCT)),
4: ('Total Rp110,53 triliun dari data LKPM cocok dengan laporan BI; BKPM menyajikan Rp110,5 triliun karena pembulatan satu desimal. Triwulan II Rp40,09 triliun juga mendekati rilis BKPM Rp40,1 triliun. Rincian daerah dan sektor merupakan agregasi berkas LKPM yang digunakan dalam dashboard, bukan kutipan dari berita.',(bi_ref('Boks investasi','117',142),BKPM_RELEASE,('BKPM, 14 Agustus 2026 – kinerja triwulan II','https://bkpm.go.id/id/info/siaran-pers/81-tahun-indonesia-merdeka-investasi-dan-hilirisasi-jadi-penggerak-ekonomi-dan-kemandirian-nasional'))),
5: ('Total ekspor Januari–Oktober US$24,49 miliar dan ekspor Oktober US$3,23 miliar cocok dengan penjelasan BPS di RRI. Impor Januari–Agustus US$22,13 miliar dan defisit US$3,52 miliar cocok dengan rilis BPS setelah pembulatan. Surplus Oktober US$545,91 juta juga dilaporkan. Total impor Januari–Oktober dan setiap kategori migas/nonmigas belum dicocokkan dengan tabel resmi terbaru secara keseluruhan.',(TRADE_NEWS,TRADE_BPS,TRADE_BALANCE)),
6: ('TPT Mei 3,42%, penduduk bekerja Mei 24,46 juta, TPT Agustus 3,60% dan TPAK Agustus 74,88% cocok dengan publikasi BPS dan BI. Tabel BI juga mencatat penganggur Agustus 0,91 juta, sedangkan angka 24,36 juta penduduk bekerja sesuai BI dan pemberitaan. Rincian kabupaten/kota dan pendidikan belum dicocokkan seluruhnya.',(LABOR_BPS,bi_ref('Bab V, Tabel 5.1','87',112),LABOR_NEWS))
}

def analysis_panel(topic):
    title, period, blocks, conclusion = TOPIC_SUMMARIES[topic]
    section('Ringkasan Hasil – '+title,'Seluruh Jawa Timur · '+period+' · ringkasan periode data, bukan hasil filter.')
    def cite(refs):
        # Clickable source attribution immediately follows each statement.
        if not refs:return ' <span style="color:#435664;font-size:13px">(Hasil olah dataset dashboard)</span>'
        return ' <span style="font-size:13px">('+ '; '.join(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(name)}</a>' for name,url in refs)+')</span>'
    content=[]
    with st.container(border=True):
        for label,body,refs in blocks:
            content.append(f'<h4>{esc(label)}</h4><p>{esc(body)}{cite(refs)}</p>')
        checked,refs=DATA_CHECKS[topic]
        content.append(f'<div class="check"><h4 style="margin-top:0">Pencocokan angka utama</h4><p style="margin-bottom:0">{esc(checked)}{cite(refs)}</p></div>')
        content.append(f'<p><b>Kesimpulan:</b> {esc(conclusion)}</p>')
        st.markdown('<div class="analysis-copy">'+''.join(content)+'</div>',unsafe_allow_html=True)


SOURCE_ROWS = {
 1: [
  ('BPS Jawa Timur', '[Seri 2010] PDRB Menurut Lapangan Usaha (17 Sektor) Triwulanan', 'Triwulan I–III 2026', 'https://jatim.bps.go.id/id/statistics-table/2/NDc5IzI%3D/-seri-2010--pdrb-menurut-lapangan-usaha--17-sektor--triwulanan.html', 'Tabel resmi'),
  ('BPS Jawa Timur', '[Seri 2010][2] PDRB Menurut Pengeluaran Triwulanan', 'Triwulan I–III 2026', 'https://jatim.bps.go.id/id/statistics-table/2/NTk4IzI%3D/pdrb-atas-dasar-harga-konstan-jawa-timur--triwulan-iii-2025.html', 'Tabel resmi'),
  ('Bank Indonesia', 'Laporan Perekonomian Provinsi Jawa Timur, November 2026', 'Konteks YoY / ekonomi regional', 'https://www.bi.go.id/id/publikasi/laporan/lpp/Pages/Laporan-Perekonomian-Provinsi-Jawa-Timur-November-2026.aspx', 'Rujukan konteks')],
 2: [
  ('BPS Indonesia','Produksi Padi Menurut Provinsi (Bulanan)','Januari–Oktober 2026','https://www.bps.go.id/id/statistics-table/2/MjUwNiMy/produksi-padi-menurut-provinsi--bulanan-.html','Tabel resmi'),
  ('BPS Indonesia','Produksi Jagung Pipilan Kering Kadar Air 14 Persen Menurut Provinsi (Bulanan)','Januari–Oktober 2026','https://www.bps.go.id/id/statistics-table/2/MjUwNyMy/produksi-jagung-pipilan-kering-kadar-air-14-persen-menurut-provinsi-bulanan-.html','Tabel resmi')],
 3: [
  ('BPS Jawa Timur','Indeks Harga Konsumen Menurut Kelompok Pengeluaran, 2026 (CSV)','Januari–Mei 2026','https://jatim.bps.go.id/id/statistics-table','Katalog tabel resmi; cari judul dan pilih 2026'),
  ('BPS Jawa Timur','Inflasi (m-to-m) Jawa Timur','Januari–Oktober 2026','https://jatim.bps.go.id/id/statistics-table/2/MSMy/inflasi--m-to-m--jawa-timur--mei-2026.html','Tabel resmi'),
  ('BPS Jawa Timur','Perkembangan IHK Provinsi Jawa Timur Juni 2026','Juni 2026','https://jatim.bps.go.id/id/pressrelease/2026/07/01/1574/tingkat-inflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-juni-2026-masing-masing-sebesar-0-30-persen-dan-1-74-persen.html','Rilis resmi'),
  ('BPS Jawa Timur','Perkembangan IHK Provinsi Jawa Timur Juli 2026','Juli 2026','https://jatim.bps.go.id/id/pressrelease/2026/08/03/1577/tingkat-deflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-juli-2026-masing-masing-sebesar-0-26-persen-dan-1-48-persen.html','Rilis resmi'),
  ('BPS Jawa Timur','Perkembangan IHK Provinsi Jawa Timur Agustus dan Oktober 2026','Agustus dan Oktober 2026','https://jatim.bps.go.id/id/pressrelease','Katalog rilis resmi; cari judul bulan terkait'),
  ('BPS Jawa Timur','Perkembangan IHK Provinsi Jawa Timur September 2026','September 2026','https://jatim.bps.go.id/id/pressrelease/2026/10/01/1588/tingkat-inflasi-month-to-month--m-to-m--dan-inflasi-year-to-date--y-to-d--provinsi-jawa-timur-pada-september-2026-masing-masing-sebesar-0-24-persen-dan-2-07-persen.html','Rilis resmi'),
  ('Bank Indonesia (PIHPS)','Harga Pangan Strategis Nasional – pilih Jawa Timur','Januari–Oktober 2026','https://www.bi.go.id/Hargapangan/Website/','Portal resmi'),
  ('RRI mengutip BPS Jawa Timur','Jawa Timur Deflasi 0,26 Persen pada Juli 2026 — emas perhiasan turun','Juli 2026','https://rri.co.id/surabaya/ekonomi/makro/2622985/jawa-timur-deflasi-026-persen-pada-juli-2026-dipicu-turunnya-harga-hortikultura','Rujukan penjelasan'),
  ('RRI mengutip BPS Jawa Timur','Inflasi Jatim Agustus 2026 Capai 3,32 Persen','Agustus 2026','https://rri.co.id/surabaya/regional/2699419/inflasi-jatim-agustus-2026-capai-332-persen-sumenep-tertinggi-di-11-kota-ihk','Rujukan YoY kelompok perawatan pribadi')],
 4: [
  ('Kementerian Investasi/BKPM','Data Realisasi Investasi Triwulan I Tahun 2026 (LKPM)','Triwulan I 2026','https://data.go.id/dataset/dataset/data-realisasi-investasi-triwulan-i-tahun-2026','Dataset resmi Satu Data Indonesia'),
  ('Kementerian Investasi/BKPM','Data Realisasi Investasi Triwulan II Tahun 2026 (LKPM)','Triwulan II 2026','https://data.bkpm.go.id/cari-data?page=3&query=REALISASI','Katalog dataset resmi; cari judul'),
  ('Kementerian Investasi/BKPM','Data Realisasi Investasi Triwulan III Tahun 2026 (LKPM)','Triwulan III 2026','https://data.bkpm.go.id/dataset-detail/data-realisasi-investasi-triwulan-iii-tahun-2026','Dataset resmi'),
  ('Kementerian Investasi/BKPM','Laporan Realisasi Investasi Triwulan I, II dan III 2026','Januari–September 2026','https://bkpm.go.id/id/info/realisasi-investasi','Laporan resmi pembanding')],
 5: [
  ('BPS Jawa Timur','Nilai Ekspor Jawa Timur Menurut Kategori Migas dan Non Migas Bulanan','Januari–Oktober 2026','https://jatim.bps.go.id/id/statistics-table/2/NjA5IzI%3D/nilai-ekspor-jawa-timur--januari-2026.html','Tabel resmi'),
  ('BPS Jawa Timur','Nilai Impor Jawa Timur Menurut Kategori Migas dan Non Migas Bulanan','Januari–Oktober 2026','https://jatim.bps.go.id/id/statistics-table/2/NjEwIzI%3D/nilai-impor-jawa-timur-menurut-kategori-migas-dan-non-migas-bulanan.html','Tabel resmi'),
  ('BPS Jawa Timur','Berita Resmi Statistik Ekspor dan Impor Jawa Timur','Januari–Oktober 2026','https://jatim.bps.go.id/id/pressrelease','Katalog rilis resmi untuk pembanding'),
  ('BPS Jawa Timur','Ekspor dan Impor Jawa Timur Agustus 2026','Agustus 2026','https://jatim.bps.go.id/id/pressrelease/2026/10/01/1589/ekspor-jawa-timur-agustus-2026-turun-2-49-persen-dan-impor-jawa-timur-agustus-2026-naik-7-99-persen-dibandingkan-agustus-2025.html','Rilis resmi')],
 6: [
  ('BPS Jawa Timur','Keadaan Ketenagakerjaan Provinsi Jawa Timur Februari 2026','Februari 2026','https://jatim.bps.go.id/id/pressrelease/2026/05/05/1564/jumlah-angkatan-kerja-di-jawa-timur-pada-februari-2026-mencapai-25-14-juta-orang-.html','Rilis resmi'),
  ('BPS Jawa Timur','Keadaan Ketenagakerjaan Provinsi Jawa Timur Mei 2026','Mei 2026','https://jatim.bps.go.id/id/pressrelease/2026/08/05/1582/jumlah-angkatan-kerja-di-jawa-timur-pada-mei-2026-mencapai-25-32-juta-orang-.html','Rilis resmi'),
  ('BPS Jawa Timur','Keadaan Ketenagakerjaan Provinsi Jawa Timur Agustus 2026','Agustus 2026','https://jatim.bps.go.id/id/pressrelease','Katalog rilis resmi; cari bulan Agustus 2026')]
}
def dataset_links(topic):
    """Links to official dataset/tables only, near the top; no duplicate footer."""
    names={
        1:['PDRB 17 sektor','PDRB pengeluaran'],
        2:['Produksi padi','Produksi jagung'],
        3:['IHK kelompok (katalog BPS)','Inflasi bulanan','IHK Juni','IHK Juli','IHK Agustus & Oktober (katalog BPS)','IHK September','Harga pangan PIHPS'],
        4:['LKPM Q1','LKPM Q2 (katalog BKPM)','LKPM Q3'],
        5:['Nilai ekspor bulanan','Nilai impor bulanan','Rilis perdagangan (katalog BPS)','Rilis Agustus'],
        6:['Sakernas Februari','Sakernas Mei','Sakernas Agustus (katalog BPS)']
    }[topic]
    selected=[row for row in SOURCE_ROWS[topic] if not any(x in row[4] for x in ('Rujukan','pembanding')) or (topic==5 and 'Katalog rilis' in row[4])]
    if topic==4:selected=selected[:3]
    links=' &nbsp;·&nbsp; '.join(f'<a href="{esc(row[3])}" target="_blank" rel="noopener noreferrer" title="{esc(row[0]+" · "+row[1]+" · "+row[2]+" · "+row[4])}">{esc(name)}</a>' for name,row in zip(names,selected))
    _,dark,_,_,_=THEMES[topic]
    st.markdown(f'<div class="source" style="margin:4px 0 10px;border-top:0;background:#fff;border:1px solid #D7E3EC;padding:9px 12px;border-radius:9px;font-size:12px;line-height:1.8;color:#3F5565"><b>Sumber data:</b> {links}</div>',unsafe_allow_html=True)

VISIBLE_TOPICS=tuple(range(1,7))
if st.session_state.get('page') not in [NAMES[i] for i in VISIBLE_TOPICS]:st.session_state['page']=NAMES[1]
page=st.session_state['page'];current_insight='';chart_no=0;current_period=''
active_topic=NAMES.index(page)
COLORS=THEMES[active_topic][4]
px.defaults.color_discrete_sequence=COLORS
st.markdown(topic_theme_css(active_topic),unsafe_allow_html=True)
# Display labels only; NAMES and page routing retain the original identifiers.
NAV_LABELS=['Overview','Gambaran Ekonomi Jatim (PDRB)','Pertanian & Pangan','Inflasi & Harga Pangan','Realisasi Investasi','Ekspor-Impor','Ketenagakerjaan','Sintesis Lintas Topik']
with st.sidebar:
    st.markdown('<div class="jei-brand"><div class="jei-logo-row"><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Telkom University"></div><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Kominfo Jawa Timur"></div><div class="jei-logo-tile"><img src="data:image/png;base64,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" alt="Pemerintah Provinsi Jawa Timur"></div></div><div class="jei-brand-title"><span class="jei-title-main">POTRET PEREKONOMIAN JATIM DILIHAT DARI 6 ASPEK</span></div></div>',unsafe_allow_html=True)
    for i in VISIBLE_TOPICS:
        name=NAMES[i]
        prefix=f'{i:02d}'
        # Inline Markdown code creates a separate number badge; native callbacks keep navigation functional.
        st.button(f'`{prefix}` {NAV_LABELS[i]}',key=f'nav_{i}',type='primary' if page==name else 'secondary',use_container_width=True,on_click=go,args=(name,))
if not (ROOT/TOPICS[1]).is_dir():st.error(f'Dataset enam topik belum lengkap. Periksa dashboard_data.zip.');st.stop()
if page==NAMES[1]:
    header('Gambaran ekonomi Jawa Timur dilihat dari PDRB','Triwulan I–III','01 / PDRB')
    dataset_links(1)
    explain_topic(1)
    st.caption('Pertumbuhan Triwulan I tidak dihitung karena data akhir 2025 tidak tersedia. ADHB untuk nilai ekonomi, ADHK untuk pertumbuhan.')
    p=data(1,'pdrb_ringkasan_2026.csv').sort_values('triwulan');q=qfilter(p,'pdrb_q');a=p[p.triwulan.eq(q)].iloc[0]
    kpis([('PDRB harga berlaku (ADHB)','Rp '+fmt(a.adhb_triliun)+' T','Harga berlaku','pdrb_usaha'),('PDRB harga konstan (ADHK)','Rp '+fmt(a.adhk_triliun)+' T','Harga konstan','pdrb_usaha'),('Pertumbuhan antartriwulan',fmt(a.pertumbuhan_qtq_persen)+'%' if pd.notna(a.pertumbuhan_qtq_persen) else '—','Periode terpilih','pdrb_usaha')])
    s=data(1,'pdrb_lapangan_usaha_2026.csv');s=s[s.triwulan.eq(q)].sort_values('kontribusi_adhb_persen');e=data(1,'pdrb_pengeluaran_2026.csv');e=e[e.triwulan.eq(q)].sort_values('kontribusi_adhb_persen')
    top=s.iloc[-1]
    context(f'Triwulan {q}')
    signals([('Pangsa industri pengolahan',fmt(s.loc[s.kode_sektor.eq('C'),'kontribusi_adhb_persen'].iloc[0])+'%','Terhadap PDRB ADHB Jawa Timur',f'Q{q} 2026',1),('Pangsa konsumsi rumah tangga',fmt(e.loc[e.kategori.str.startswith('1.'),'kontribusi_adhb_persen'].iloc[0])+'%','Terhadap PDRB ADHB Jawa Timur',f'Q{q} 2026',1),('Perubahan laju pertumbuhan',signed(a.pertumbuhan_qtq_persen-p.iloc[q-2].pertumbuhan_qtq_persen,' pp') if q==3 else '—','Selisih pertumbuhan dari triwulan sebelumnya','2026',1)])
    if q>1:
        driver=s.loc[s.sumber_pertumbuhan_pp.idxmax()];prev=p[p.triwulan.eq(q-1)].iloc[0]
        signals([('Perubahan PDRB riil','Rp '+fmt(a.adhk_triliun-prev.adhk_triliun)+' T','Selisih terhadap triwulan sebelumnya',f'Q{q} dibanding Q{q-1}',1),('Bagian sektor terbesar',fmt(top.kontribusi_adhb_persen)+'%',top.kategori,f'Q{q} · ADHB',1),('Sumbangan pertumbuhan terbesar',signed(driver.sumber_pertumbuhan_pp,' pp'),driver.kategori,f'Q{q} · ADHK',1)])
    base_summary=f'{top.kategori} memiliki bagian terbesar dalam perekonomian Jawa Timur ({fmt(top.kontribusi_adhb_persen)}%).'
    if q>1:
        rate=float(a.pertumbuhan_qtq_persen)
        if rate>0:
            growth_note=f'Ekonomi Jawa Timur tumbuh {fmt(rate)}% dibanding triwulan sebelumnya.'
        elif rate<0:
            growth_note=f'Ekonomi Jawa Timur turun {fmt(abs(rate))}% dibanding triwulan sebelumnya.'
        else:
            growth_note='Ukuran ekonomi riil Jawa Timur tidak berubah dibanding triwulan sebelumnya.'
        if q==3:
            previous=float(p.loc[p.triwulan.eq(2),'pertumbuhan_qtq_persen'].iloc[0])
            if rate>0 and previous>0 and rate<previous:
                growth_note+=f' Pertumbuhannya lebih lambat dibanding Triwulan II ({fmt(previous)}%).'
        insight(growth_note+' '+base_summary)
    else:
        insight(base_summary+' Data pembanding akhir 2025 tidak tersedia dalam paket ini.')
    section('Nilai dan Pertumbuhan PDRB','Harga berlaku menunjukkan nilai saat ini. Harga konstan digunakan untuk menghitung pertumbuhan.')
    pair(spec(line(p,'periode',['adhb_triliun','adhk_triliun'],'PDRB nominal dan riil • triliun Rp',{'variable':'Jenis PDRB'}).for_each_trace(lambda t:t.update(name={'adhb_triliun':'Harga berlaku (ADHB)','adhk_triliun':'Harga konstan (ADHK)'}.get(t.name,t.name))),TOPIC_SOURCES[1]),spec(bar(p.dropna(subset=['pertumbuhan_qtq_persen']),'periode','pertumbuhan_qtq_persen','Pertumbuhan riil antartriwulan • %'),['pdrb_usaha']))
    section('PDRB menurut Sektor dan Pengeluaran','Bagian setiap sektor dan jenis pengeluaran pada triwulan pilihan.')
    pair(spec(hbar(s,'kontribusi_adhb_persen','kategori','Kontribusi 17 sektor • %'),['pdrb_usaha'],520),spec(hbar(e,'kontribusi_adhb_persen','kategori','Struktur pengeluaran • %'),['pdrb_pengeluaran'],520))
    top5=s.nlargest(5,'kontribusi_adhb_persen'); rest=100-top5.kontribusi_adhb_persen.sum()
    chart(donut(top5.kategori.tolist()+['Lapangan usaha lainnya'],top5.kontribusi_adhb_persen.tolist()+[rest],'Komposisi lima lapangan usaha terbesar dan sektor lainnya dalam PDRB Jawa Timur • %','Rp '+fmt(a.adhb_triliun)+' T'),'pdrb_usaha',height=380)
    if q>1:
        chart(hbar(s,'pertumbuhan_qtq_persen','kategori','Pertumbuhan riil 17 lapangan usaha Jawa Timur terhadap triwulan sebelumnya • %'),'pdrb_usaha')
        chart(hbar(s,'sumber_pertumbuhan_pp','kategori','Sumber pertumbuhan Q-to-Q • persen poin'),'pdrb_usaha',height=490)
        chart(hbar(e,'sumber_pertumbuhan_pp','kategori','Sumbangan komponen pengeluaran terhadap pertumbuhan ekonomi Jawa Timur • persen poin'),'pdrb_pengeluaran')
    if q==3:
        all_sec=data(1,'pdrb_lapangan_usaha_2026.csv')
        change=all_sec.pivot(index='kategori',columns='triwulan',values='sumber_pertumbuhan_pp')
        change=(change[3]-change[2]).rename('perubahan_pp').reset_index()
        section('Mengapa pertumbuhan triwulan III melambat?','Perubahan sumbangan sektor dari triwulan II ke III. Positif berarti sumbangan membaik; negatif berarti sumbangan berkurang.')
        context('Triwulan II–III')
        chart(hbar(change,'perubahan_pp','kategori','Perubahan sumbangan pertumbuhan antartriwulan • persen poin'),'pdrb_usaha')
        context(f'Triwulan {q}')
    if q>1:
        section('Perbandingan Sektor Utama','Lima sektor dipilih berdasarkan bagian PDRB terbesar. Grafik menunjukkan pertumbuhan masing-masing sektor dari triwulan sebelumnya.')
        comparison=s.nlargest(5,'kontribusi_adhb_persen').sort_values('kontribusi_adhb_persen',ascending=False).copy()
        # Short display labels, complete official name retained in the hover information.
        comparison['sektor_singkat']=comparison.kategori.replace({
            'Perdagangan Besar dan Eceran; Reparasi dan Perawatan Mobil dan Sepeda Motor':'Perdagangan dan Reparasi Kendaraan',
            'Pertanian, Kehutanan dan Perikanan':'Pertanian, Kehutanan dan Perikanan',
            'Penyediaan Akomodasi dan Makan Minum':'Akomodasi dan Makan Minum',
        })
        f=px.bar(comparison,x='pertumbuhan_qtq_persen',y='sektor_singkat',orientation='h',title='Pertumbuhan lima sektor terbesar • %',custom_data=['kategori','kontribusi_adhb_persen'])
        f.update_traces(name='Pertumbuhan sektor',showlegend=True,hovertemplate='%{customdata[0]}<br>Pertumbuhan: %{x:.2f}%<br>Bagian PDRB: %{customdata[1]:.2f}%<extra></extra>')
        f.update_yaxes(categoryorder='array',categoryarray=comparison.sektor_singkat.tolist(),autorange='reversed')
        f.add_vline(x=float(a.pertumbuhan_qtq_persen),line_dash='dash',line_color='#53677E',name='Pertumbuhan Jatim ('+fmt(a.pertumbuhan_qtq_persen)+'%)',showlegend=True)
        highest=comparison.loc[comparison.pertumbuhan_qtq_persen.idxmax()]
        lowest=comparison.loc[comparison.pertumbuhan_qtq_persen.idxmin()]
        chart(f,'pdrb_usaha',height=350,reading=f'Di antara lima sektor terbesar, pertumbuhan tertinggi: {highest.kategori} ({signed(highest.pertumbuhan_qtq_persen)}); terendah: {lowest.kategori} ({signed(lowest.pertumbuhan_qtq_persen)}). Garis putus-putus menunjukkan pertumbuhan ekonomi Jawa Timur ({fmt(a.pertumbuhan_qtq_persen)}%).')
    with st.expander('Eksplorasi satu lapangan usaha atau komponen pengeluaran'):
        scope_type=st.radio('Pendekatan',['Lapangan usaha','Pengeluaran'],horizontal=True,key='pdrb_approach')
        frame=data(1,'pdrb_lapangan_usaha_2026.csv' if scope_type=='Lapangan usaha' else 'pdrb_pengeluaran_2026.csv')
        category=st.selectbox('Pilih kategori',sorted(frame.kategori.unique()),key='pdrb_category')
        chosen=frame[frame.kategori.eq(category)].sort_values('triwulan');chosen=chosen.assign(ADHB=chosen.adhb_bertanda_miliar/1000,ADHK=chosen.adhk_bertanda_miliar/1000)
        context('Triwulan I–III')
        chart(line(chosen,'periode',['ADHB','ADHK'],f'PDRB {category} per Triwulan • triliun Rp'),'pdrb_usaha' if scope_type=='Lapangan usaha' else 'pdrb_pengeluaran')
        context(f'Triwulan {q}')
    analysis_panel(1)
elif page==NAMES[2]:
    header('Produksi Padi dan Jagung','Januari–Oktober','02 / PANGAN')
    dataset_links(2)
    explain_topic(2)
    st.caption('Angka produksi belum final. Tidak ada rincian kabupaten/kota.')
    d=data(2,'produksi_jatim_bulanan_2026.csv');kom=st.selectbox('Komoditas',sorted(d.komoditas.unique()),index=1);d=d[d.komoditas.eq(kom)].sort_values('bulan_no');key='padi' if kom.lower()=='padi' else 'jagung'
    months=st.slider('Pilih bulan produksi',1,10,(1,10),format='%d',key='crop_months');d=d[d.bulan_no.between(*months)].copy();period_label=MONTHS[months[0]-1]+'–'+MONTHS[months[1]-1] if months[0]!=months[1] else MONTHS[months[0]-1];context(period_label+' · '+kom)
    topn=st.selectbox('Jumlah provinsi dalam grafik peringkat',[5,10,38],index=1,key='crop_topn')
    raw=data(2,'produksi_pembanding_2026.csv');raw=raw[raw.komoditas.eq(kom)&raw.bulan_no.between(*months)&raw.provinsi.str.upper().ne('INDONESIA')]
    r=raw.groupby('provinsi',as_index=False).produksi_ton.sum(min_count=1).dropna(subset=['produksi_ton']);r['peringkat']=r.produksi_ton.rank(ascending=False,method='min').astype(int);r=r.sort_values('peringkat');all_rank=r.copy();peak=d.loc[d.produksi_ton.idxmax()];rank=r[r.provinsi.str.upper().eq('JAWA TIMUR')].iloc[0]
    kpis([('Produksi kumulatif',fmt(d.produksi_ton.sum()/1e6)+' jt ton',period_label,key),('Kontribusi nasional',fmt(100*d.produksi_ton.sum()/d.nasional_ton.sum())+'%',period_label,key),('Peringkat nasional','#'+str(int(rank.peringkat)),fmt(rank.produksi_ton,0)+' ton · '+kom,key)])
    signals([('Bulan dengan Produksi Terbanyak',str(peak.bulan),fmt(peak.produksi_ton,0)+' ton',period_label+' 2026',2),('Produksi bulan terakhir',fmt(d.iloc[-1].produksi_ton,0)+' ton',f'Perubahan dari bulan sebelumnya: {signed(d.iloc[-1].mtm_persen)}',str(d.iloc[-1].bulan)+' 2026',2),('Bagian produksi Indonesia pada bulan terakhir',fmt(d.iloc[-1].kontribusi_persen)+'%','Produksi Jatim / produksi Indonesia',str(d.iloc[-1].bulan)+' 2026',2)])
    insight(f'Pada {period_label}, Jawa Timur berada di peringkat {int(rank.peringkat)} produksi {kom.lower()} nasional. Produksi bulanan tertinggi terjadi pada {peak.bulan}, mencapai {fmt(peak.produksi_ton,0)} ton.')
    section('Produksi Padi dan Jagung','Jumlah panen tiap bulan dan peringkat produksi di Indonesia.')
    a=label_month(d);pair(spec(line(a,'bulan','produksi_ton','Produksi bulanan • ton'),[key]),spec(bar(a,'bulan','kontribusi_persen','Kontribusi terhadap nasional • %'),[key]))
    # Keep the regional story central: other provinces provide a national benchmark.
    r=r.nsmallest(topn,'peringkat').sort_values(['peringkat','provinsi']).assign(wilayah=lambda x:x.provinsi.str.upper().eq('JAWA TIMUR').map({True:'Jawa Timur',False:'Provinsi lain'}))
    if not r.provinsi.str.upper().eq('JAWA TIMUR').any():
        r=pd.concat([r,all_rank[all_rank.provinsi.str.upper().eq('JAWA TIMUR')].assign(wilayah='Jawa Timur')],ignore_index=True)
    ranking_fig=px.bar(r,x='produksi_ton',y='provinsi',color='wilayah',color_discrete_map={'Jawa Timur':THEMES[2][0],'Provinsi lain':THEMES[2][4][1]},orientation='h',title=f'Peringkat Produksi {kom.lower()} dan Posisi Jawa Timur • ton',category_orders={'provinsi':r.provinsi.tolist()},custom_data=['peringkat'])
    ranking_fig.update_yaxes(categoryorder='array',categoryarray=r.provinsi.tolist(),autorange='reversed')
    ranking_fig.update_xaxes(range=[0,float(r.produksi_ton.max())*1.22],tickformat='~s')
    for trace in ranking_fig.data:
        trace.update(text=[fmt(v,0) for v in trace.x],textposition='outside',textfont=dict(size=12,color='#193243'),cliponaxis=False,hovertemplate='%{y}<br>Peringkat: %{customdata[0]}<br>Produksi: %{x:,.0f} ton<extra></extra>')
    contribution=100*d.produksi_ton.sum()/d.nasional_ton.sum()
    runner=all_rank[all_rank.provinsi.str.upper().ne('JAWA TIMUR')].iloc[0]
    reading=f'Jawa Timur menempati peringkat {int(rank.peringkat)} dari {len(all_rank)} provinsi dalam data nasional dengan produksi {fmt(rank.produksi_ton,0)} ton {kom.lower()} pada {period_label} 2026, setara {fmt(contribution)}% dari produksi Indonesia.'
    leader=all_rank.iloc[0]; last=all_rank.iloc[-1]
    reading+=f' Tertinggi: {leader.provinsi.title()} ({fmt(leader.produksi_ton,0)} ton); terendah: {last.provinsi.title()} ({fmt(last.produksi_ton,0)} ton). '
    if int(rank.peringkat)==1:
        reading+=f' Produksinya lebih tinggi {fmt(rank.produksi_ton-runner.produksi_ton,0)} ton dibanding {runner.provinsi.title()}, yang berada di posisi kedua.'
    chart(ranking_fig,key,height=360,reading=reading,question=f'Bagaimana posisi produksi {kom.lower()} Jawa Timur dibandingkan provinsi produsen utama lainnya?')
    chart(donut(['Jawa Timur','Provinsi lainnya'],[contribution,100-contribution],f'Kontribusi produksi {kom.lower()} Jawa Timur terhadap nasional • %',fmt(contribution)+'%',['#168341','#2563EB']),key,reading=f'Jawa Timur: {fmt(contribution)}%; gabungan provinsi lain: {fmt(100-contribution)}%.')
    section('Perubahan dan Total Produksi','Total produksi dihitung dari awal bulan pilihan; perubahan bulanan dibandingkan dengan bulan sebelumnya.')
    z=label_month(d).assign(kumulatif_ton=d.produksi_ton.cumsum().values)
    if z.mtm_persen.notna().any():chart(bar(z.dropna(subset=['mtm_persen']),'bulan','mtm_persen','Perubahan produksi terhadap bulan sebelumnya • %'),key,height=365)
    chart(line(z,'bulan','kumulatif_ton','Produksi kumulatif • ton'),key,height=330)
    analysis_panel(2)
elif page==NAMES[3]:
    header('Inflasi dan harga pangan','Januari–Oktober','03 / STABILITAS HARGA')
    dataset_links(3)
    explain_topic(3)
    st.caption('Inflasi bulanan dibandingkan dengan bulan sebelumnya; IHK menunjukkan tingkat harga (2022=100).')
    d=data(3,'ihk_kelompok_2026.csv');h=data(3,'harga_pangan_2026.csv');all_h=h.copy();h=h[h.level.eq('kelompok')].sort_values('bulan_no');m=data(3,'inflasi_mtm_2026.csv');m=pd.concat([pd.DataFrame([{'bulan':'Januari','inflasi_mtm_persen':-0.20,'tahun':2026}]),m],ignore_index=True);opts=sorted(d.kelompok.unique());fc=st.columns(2)
    with fc[0]:group=st.selectbox('Kelompok pengeluaran IHK',opts,index=next((i for i,v in enumerate(opts) if v.strip().lower()=='umum'),0))
    with fc[1]:choice=st.selectbox('Komoditas pangan',sorted(h.komoditas.unique()),index=next((i for i,v in enumerate(sorted(h.komoditas.unique())) if v.lower()=='beras'),0))
    sub=st.selectbox('Rincian komoditas pangan',['Kelompok (agregat)']+sorted(all_h.loc[all_h.kelompok.eq(choice)&all_h.level.ne('kelompok'),'komoditas'].unique().tolist()),key='pihps_sub')
    s=d[d.kelompok.eq(group)].sort_values('bulan_no');a=h[h.komoditas.eq(choice)] if sub=='Kelompok (agregat)' else all_h[all_h.komoditas.eq(sub)].sort_values('bulan_no');choice=choice if sub=='Kelompok (agregat)' else sub;context('Januari–Oktober');ihk_keys=[k for k in TOPIC_SOURCES[3] if k.startswith('ihk_')];oct_m=m.loc[m.bulan.eq('Oktober'),'inflasi_mtm_persen'].iloc[0];change=(a.harga_rp.iloc[-1]/a.harga_rp.iloc[0]-1)*100
    kpis([('IHK Oktober',fmt(s.ihk.iloc[-1]),'poin indeks · 2022=100 · '+group,'ihk_okt'),('Inflasi Oktober',fmt(oct_m)+'%','Inflasi dibanding bulan sebelumnya','inflasi','ihk_okt'),('Harga '+choice,'Rp '+fmt(a.harga_rp.iloc[-1],0),'Oktober · satuan komoditas','pihps'),('Perubahan harga',fmt(change)+'%','Laporan bulanan Jan → Okt · '+choice,'pihps')])
    signals([('Perubahan IHK pilihan',signed(pct_change(s.ihk.iloc[0],s.ihk.iloc[-1])),'Perubahan dari Januari, bukan inflasi tahun berjalan resmi','Jan–Okt 2026',3),('Inflasi MtM tertinggi',fmt(m.inflasi_mtm_persen.max())+'%',str(m.loc[m.inflasi_mtm_persen.idxmax(),'bulan']),'Jan–Okt 2026',3),('Bulan deflasi',str(int(m.inflasi_mtm_persen.lt(0).sum()))+' bulan','Dari '+str(len(m))+' bulan pengamatan','Jan–Okt 2026',3)])
    insight(f'IHK {group} berubah dari {fmt(s.ihk.iloc[0])} menjadi {fmt(s.ihk.iloc[-1])} poin indeks (2022=100). Harga {choice} berubah {signed(change)} dari Januari ke Oktober.')
    signals([('IHK tertinggi',fmt(s.ihk.max()),'poin indeks · '+str(s.loc[s.ihk.idxmax(),'bulan']),'Jan–Okt 2026 · '+group,3),('IHK terendah',fmt(s.ihk.min()),'poin indeks · '+str(s.loc[s.ihk.idxmin(),'bulan']),'Jan–Okt 2026 · '+group,3),('Inflasi MtM terendah',fmt(m.inflasi_mtm_persen.min())+'%',str(m.loc[m.inflasi_mtm_persen.idxmin(),'bulan']),'Jan–Okt 2026',3)])
    section('IHK dan Inflasi','IHK menunjukkan tingkat harga; inflasi menunjukkan perubahannya.')
    pair(spec(line(label_month(s),'bulan','ihk','Indeks harga konsumen • poin indeks (2022=100)').update_yaxes(range=[80,max(120,float(s.ihk.max())+5)]),ihk_keys),spec(bar(label_month(m),'bulan','inflasi_mtm_persen','Inflasi umum MtM • %',color=m.inflasi_mtm_persen.ge(0).map({True:'Inflasi',False:'Deflasi'}).tolist(),color_discrete_map={'Inflasi':THEMES[3][4][0],'Deflasi':THEMES[3][4][1]}),['inflasi','ihk_okt']))
    section('Harga Bahan Pangan','Harga bahan pangan setiap bulan.')
    delta=h.groupby('komoditas').harga_rp.agg(['first','last']);delta['perubahan']=(delta['last']/delta['first']-1)*100;delta=delta.sort_values('perubahan').reset_index();delta['arah']=delta.perubahan.ge(0).map({True:'Naik',False:'Turun'})
    pair(spec(line(label_month(a),'bulan','harga_rp',f'Harga {choice} • Rp per satuan komoditas'),['pihps'],360),spec(px.bar(delta,x='perubahan',y='komoditas',color='arah',orientation='h',title='Perubahan harga Jan–Okt • %',color_discrete_map={'Naik':THEMES[3][4][0],'Turun':THEMES[3][4][1]}),['pihps'],360))
    section('Perubahan Harga menurut Kelompok Pengeluaran','Perubahan dari Januari sampai Oktober, bukan sumbangan terhadap inflasi.')
    g=d.sort_values('bulan_no').groupby('kelompok').ihk.agg(['first','last']).reset_index();g=g[g.kelompok.str.casefold().ne('umum')].copy();g['perubahan']=(g['last']/g['first']-1)*100;g=g.sort_values('perubahan');g['arah']=g.perubahan.ge(0).map({True:'Naik',False:'Turun'})
    chart(px.bar(g,x='perubahan',y='kelompok',orientation='h',color='arah',color_discrete_map={'Naik':THEMES[3][0],'Turun':THEMES[3][4][1]},title='Perubahan IHK menurut kelompok pengeluaran • %'),*ihk_keys,height=390)
    import plotly.graph_objects as go
    heat=d[d.kelompok.str.casefold().ne('umum')].pivot(index='kelompok',columns='bulan_no',values='ihk').sort_index(axis=1)
    heat=(heat.div(heat.iloc[:,0],axis=0)-1)*100
    f=go.Figure(go.Heatmap(z=heat.values,x=[MONTHS[i-1][:3] for i in heat.columns],y=heat.index.tolist(),colorscale=[[0,'#244A91'],[.5,'#F3F8FB'],[1,'#00847C']],zmid=0,colorbar=dict(title='%'),hovertemplate='%{y}<br>%{x}: %{z:.2f}%<extra></extra>'));f.update_layout(title='Perubahan IHK tiap kelompok terhadap Januari menurut bulan • %',margin=dict(l=190))
    hi=heat.stack().idxmax();lo=heat.stack().idxmin()
    chart(f,*ihk_keys,height=510,reading=f'Tertinggi: {hi[0]}, {MONTHS[hi[1]-1]} ({signed(heat.loc[hi])}); terendah: {lo[0]}, {MONTHS[lo[1]-1]} ({signed(heat.loc[lo])}).')
    care=d[d.kelompok.str.casefold().eq('perawatan pribadi dan jasa lainnya')].sort_values('bulan_no')
    if not care.empty:
        c=care.ihk; moves=c.diff().dropna(); peak=care.loc[c.idxmax()]
        below=int(c.iloc[1:].lt(c.iloc[0]).sum())
        st.markdown(f'<div class="guide-panel"><h3>Kenapa IHK Perawatan Pribadi dan Jasa Lainnya sering minus?</h3><dl>'
            f'<dt>Angka yang dibandingkan</dt><dd>Januari: {fmt(c.iloc[0])}; tertinggi {esc(peak.bulan)}: {fmt(peak.ihk)}; Oktober: {fmt(c.iloc[-1])} poin indeks (2022=100). Perubahan Januari–Oktober {signed(pct_change(c.iloc[0],c.iloc[-1]))}, atau {signed(c.iloc[-1]-c.iloc[0]," poin indeks")}. Sebanyak {below} bulan berada di bawah indeks Januari, tetapi perubahan bulanan hanya turun {int(moves.lt(0).sum())} dari {len(moves)} perbandingan; {int(moves.gt(0).sum())} kali naik.</dd>'
            '<dt>Kenapa bisa turun?</dt><dd>Kelompok ini mencakup barang dan jasa perawatan pribadi serta barang pribadi lain, termasuk emas perhiasan. Pada Juli, BPS Jawa Timur melaporkan harga emas perhiasan turun 4,96% dengan andil deflasi umum 0,11 poin persentase. Hal ini membantu menjelaskan tekanan penurunan saat itu, tetapi bukan bukti bahwa semua penurunan bulanan disebabkan emas.</dd>'
            '<dt>Jangan samakan grafiknya</dt><dd>Grafik terhadap Januari tetap minus apabila indeks masih di bawah Januari, sekalipun indeks naik dari bulan sebelumnya. Ini kelompok pengeluaran IHK, bukan sektor usaha PDRB. Untuk memastikan penyebab setiap bulan, dibutuhkan perubahan harga dan andil per komoditas dari rilis BPS.</dd></dl></div>',unsafe_allow_html=True)
    analysis_panel(3)
elif page==NAMES[4]:
    header('Realisasi dan struktur investasi','Triwulan I–III','04 / INVESTASI')
    dataset_links(4)
    explain_topic(4)
    st.caption('Total investasi seluruh Jawa Timur Januari–September 2026 telah dicocokkan dengan publikasi BI dan BKPM. Rincian filter dihitung dari data LKPM.')
    d=data(4,'investasi_detail_2026.csv');q=st.multiselect('Triwulan (periode tiga bulan)',sorted(d.triwulan.unique()),default=sorted(d.triwulan.unique()),format_func=lambda v:{1:'I · Jan–Mar',2:'II · Apr–Jun',3:'III · Jul–Sep'}.get(v,str(v)),help='Pilih satu atau beberapa triwulan. Nilai investasi dijumlahkan pada periode yang dipilih.')
    d=d[d.triwulan.isin(q)].copy()
    if d.empty:st.warning('Pilih minimal satu triwulan.');analysis_panel(4);st.stop()
    filters=st.columns(2)
    with filters[0]: wilayah=st.selectbox('Kabupaten/kota',['Seluruh Jawa Timur']+sorted(d.kabupaten_kota.unique().tolist()),key='inv_wilayah',help='Pilih wilayah tempat investasi dilaporkan terealisasi.')
    with filters[1]: modal=st.selectbox('Sumber modal (PMA/PMDN)',['Semua']+sorted(d.status_penanaman_modal.unique().tolist()),key='inv_modal',help='PMA: penanaman modal asing; PMDN: penanaman modal dalam negeri.')
    if wilayah!='Seluruh Jawa Timur':d=d[d.kabupaten_kota.eq(wilayah)].copy()
    if modal!='Semua':d=d[d.status_penanaman_modal.eq(modal)].copy()
    sector=st.selectbox('Sektor tujuan investasi',['Semua sektor']+sorted(d.nama_sektor.dropna().unique().tolist()),key='inv_sector',help='Bidang kegiatan ekonomi yang menerima investasi.')
    if sector!='Semua sektor':d=d[d.nama_sektor.eq(sector)].copy()
    if d.empty:st.warning('Tidak ada data untuk kombinasi filter ini.');analysis_panel(4);st.stop()
    context('Triwulan '+', '.join(map(str,q))+' · '+wilayah+' · '+modal+' · '+sector)
    d['nilai_triliun']=d.investasi_rp_juta/1e6;keys=[f'inv{i}' for i in q];a=d.groupby(['triwulan','status_penanaman_modal'],as_index=False).nilai_triliun.sum();status=d.groupby('status_penanaman_modal').nilai_triliun.sum();rank=d.groupby('kabupaten_kota').nilai_triliun.sum().sort_values(ascending=False)
    kpis([('Total investasi','Rp '+fmt(d.nilai_triliun.sum())+' T','Total berdasarkan pilihan',*keys)]+[(str(k),'Rp '+fmt(v)+' T','Periode terpilih',*keys) for k,v in status.items()])
    insight(f'{rank.index[0]} mencatat investasi terbesar pada pilihan ini, yaitu Rp{fmt(rank.iloc[0])} triliun.')
    section('Sumber modal','Jumlah penanaman modal asing (PMA) dan dalam negeri (PMDN).')
    pair(spec(bar(a,'triwulan','nilai_triliun','Investasi per triwulan • triliun Rp',color='status_penanaman_modal',color_discrete_map={'PMA':THEMES[4][4][0],'PMDN':THEMES[4][4][1]},barmode='stack'),keys),spec(donut(status.index.tolist(),status.tolist(),'Komposisi sumber modal','Rp '+fmt(status.sum())+' T',[{'PMA':THEMES[4][4][0],'PMDN':THEMES[4][4][1]}.get(k,THEMES[4][0]) for k in status.index]),keys))
    section('Investasi menurut Daerah dan Sektor','Daerah dan sektor dengan investasi terbesar pada periode pilihan.')
    b=d.groupby('kabupaten_kota',as_index=False).nilai_triliun.sum().nlargest(10,'nilai_triliun').sort_values('nilai_triliun');c=d.groupby('nama_sektor',as_index=False).nilai_triliun.sum().nlargest(10,'nilai_triliun').sort_values('nilai_triliun')
    pair(spec(hbar(b,'nilai_triliun','kabupaten_kota','10 wilayah terbesar • triliun Rp'),keys,390),spec(hbar(c,'nilai_triliun','nama_sektor','10 sektor terbesar • triliun Rp'),keys,390))
    section('Rincian Investasi','Persentase dihitung dari total investasi yang dipilih.')
    total=d.nilai_triliun.sum()
    if total>0:
        signals([('Porsi empat wilayah teratas',fmt(rank.head(4).sum()/total*100)+'%','Dari total investasi yang dipilih','Triwulan & filter terpilih',4),('Jumlah daerah',str(d.kabupaten_kota.nunique()),'Kabupaten/kota dalam pilihan','LKPM 2026',4),('Jumlah sektor',str(d.nama_sektor.nunique()),'Kategori sektor dalam pilihan','LKPM 2026',4)])
    detail=d.groupby(['kabupaten_kota','status_penanaman_modal'],as_index=False).nilai_triliun.sum().sort_values('nilai_triliun',ascending=False)
    chart(px.bar(detail,x='nilai_triliun',y='kabupaten_kota',color='status_penanaman_modal',color_discrete_map={'PMA':THEMES[4][4][0],'PMDN':THEMES[4][4][1]},orientation='h',barmode='stack',title='Komposisi investasi PMA dan PMDN menurut kabupaten/kota • triliun Rp',category_orders={'kabupaten_kota':rank.index.tolist()} ).update_yaxes(categoryorder='array',categoryarray=rank.index.tolist(),autorange='reversed'),*keys,height=420)
    tree=d.groupby(['nama_sektor','status_penanaman_modal'],as_index=False).nilai_triliun.sum();tree=tree[tree.nilai_triliun.gt(0)]
    if not tree.empty:chart(px.treemap(tree,path=['nama_sektor','status_penanaman_modal'],values='nilai_triliun',color='status_penanaman_modal',color_discrete_map={'PMA':THEMES[4][4][0],'PMDN':THEMES[4][4][1],'(?)':'#9CA3AF'},title='Investasi menurut sektor dan jenis modal • triliun Rp'),*keys,height=500,reading=f'Tertinggi: {tree.loc[tree.nilai_triliun.idxmax(),"nama_sektor"]} ({tree.loc[tree.nilai_triliun.idxmax(),"status_penanaman_modal"]}, Rp {fmt(tree.nilai_triliun.max())} triliun); terendah: {tree.loc[tree.nilai_triliun.idxmin(),"nama_sektor"]} ({tree.loc[tree.nilai_triliun.idxmin(),"status_penanaman_modal"]}, Rp {fmt(tree.nilai_triliun.min())} triliun). Nilai positif saja.')
    analysis_panel(4)
elif page==NAMES[5]:
    header('Kinerja perdagangan luar negeri','Januari–Oktober','05 / PERDAGANGAN')
    dataset_links(5)
    explain_topic(5)
    d=data(5,'perdagangan_ringkasan_2026.csv').sort_values('bulan_no');q=st.slider('Rentang bulan',1,10,(1,10));d=d[d.bulan_no.between(*q)].copy();keys=TOPIC_SOURCES[5]
    group=st.selectbox('Cakupan perdagangan',['Total','Migas','Non Migas'],key='trade_group');context(MONTHS[q[0]-1]+'–'+MONTHS[q[1]-1]+' · '+group)
    if group!='Total':
        full=data(5,'perdagangan_struktur_2026.csv').pivot(index='bulan_no',columns='jenis',values=group).sort_index()
        full['ekspor_mtm_persen']=full.Ekspor.pct_change()*100;full['impor_mtm_persen']=full.Impor.pct_change()*100
        d=d[['bulan_no','bulan']].merge(full.reset_index(),on='bulan_no');d['neraca_juta_usd']=d.Ekspor-d.Impor
    balance=d.neraca_juta_usd.sum()
    kpis([(label,'US$ '+fmt(d[k].sum()/1000),'miliar USD · '+(neraca_label(balance) if k=='neraca_juta_usd' else 'periode pilihan'),*keys) for label,k in [('Ekspor','Ekspor'),('Impor','Impor'),('Neraca','neraca_juta_usd')]])
    signals([('Rasio ekspor / impor',fmt(d.Ekspor.sum()/d.Impor.sum()*100 if d.Impor.sum()!=0 else float("nan"))+'%','100% berarti nilai ekspor dan impor sama','Periode terpilih',5),('Bulan defisit',f'{int(d.neraca_juta_usd.lt(0).sum())} / {len(d)}','Bulan ketika impor lebih besar daripada ekspor','Periode terpilih',5),('Neraca bulan terakhir','US$ '+fmt(d.iloc[-1].neraca_juta_usd),neraca_label(d.iloc[-1].neraca_juta_usd)+' · juta USD · '+str(d.iloc[-1].bulan),'Bulan terakhir pilihan',5)])
    insight(f'Pada periode pilihan, neraca perdagangan {neraca_label(balance).lower()} sebesar US$ {fmt(abs(balance))} juta. Sebanyak {int(d.neraca_juta_usd.gt(0).sum())} bulan surplus dan {int(d.neraca_juta_usd.lt(0).sum())} bulan defisit.')
    first=d.iloc[0]
    st.markdown(f'<div class="guide-panel"><h3>Arti angka minus pada ekspor dan impor</h3><dl>'
        '<dt>Neraca perdagangan = ekspor − impor</dt><dd>Angka negatif berarti nilai impor lebih besar daripada ekspor (defisit); positif berarti surplus; nol berarti seimbang. Angka negatif pada neraca bukan berarti nilai ekspor atau impor itu sendiri negatif, bukan utang, dan bukan otomatis kerugian ekonomi.</dd>'
        f'<dt>Contoh pada {esc(first.bulan)} ({esc(group)})</dt><dd>Ekspor US$ {fmt(first.Ekspor)} juta dikurangi impor US$ {fmt(first.Impor)} juta = {fmt(first.neraca_juta_usd)} juta USD ({neraca_label(first.neraca_juta_usd)}).</dd>'
        '<dt>Perubahan nilai dari periode sebelumnya</dt><dd>Minus pada perubahan ekspor/impor berarti nilainya berkurang dibanding periode pembanding. Ini berbeda dari defisit neraca. USD adalah dolar Amerika Serikat; 1 miliar USD = 1.000 juta USD. Tanda — tanpa angka berarti data tidak tersedia, bukan minus.</dd></dl></div>',unsafe_allow_html=True)
    section('Nilai Ekspor dan Impor','Nilai ekspor, impor, dan selisihnya tiap bulan.')
    a=label_month(d);a['status']=a.neraca_juta_usd.map(neraca_label)
    pair(spec(line(a,'bulan',['Ekspor','Impor'],'Ekspor dan impor • juta USD'),keys),spec(bar(a,'bulan','neraca_juta_usd','Neraca bulanan • juta USD',color='status',color_discrete_map={'Surplus':THEMES[5][4][0],'Defisit':THEMES[5][4][1],'Seimbang':'#657983'}),keys))
    section('Perdagangan Migas dan Nonmigas','Bagian migas dan nonmigas pada rentang bulan yang dipilih.')
    s=data(5,'perdagangan_struktur_2026.csv');s=s[s.bulan_no.between(*q)];s=label_month(s)
    saved_period=current_period;context(MONTHS[q[0]-1]+'–'+MONTHS[q[1]-1]+' · seluruh kelompok')
    pair(*[spec(bar(s[s.jenis.eq(k)],'bulan',['Migas','Non Migas'],f'Struktur {k.lower()} • juta USD',barmode='stack'),keys) for k in ['Ekspor','Impor']])
    pair(*[spec(donut(['Migas','Nonmigas'],[s.loc[s.jenis.eq(k),'Migas'].sum(),s.loc[s.jenis.eq(k),'Non Migas'].sum()],f'Komposisi {k.lower()} Jawa Timur menurut kelompok migas dan nonmigas • %','US$ '+fmt(s.loc[s.jenis.eq(k),'Total'].sum()/1000)+' miliar',['#007DB8','#D62F50']),keys,380) for k in ['Ekspor','Impor']])
    context(saved_period)
    section('Perbandingan Ekspor dan Impor','Rasio ekspor/impor 100% berarti nilai ekspor sama dengan impor.')
    z=a.assign(kumulatif=a.neraca_juta_usd.cumsum(),rasio=a.Ekspor/a.Impor.replace(0,float("nan"))*100)
    f=line(z,'bulan','rasio','Rasio ekspor terhadap impor • %');f.add_hline(y=100,line_dash='dash',line_color='#526578',name='Ekspor = impor (100%)',showlegend=True)
    pair(spec(line(z,'bulan','kumulatif','Neraca kumulatif dalam rentang pilihan • juta USD').add_hline(y=0,line_color='#7A8D9A',line_dash='dash',name='Neraca seimbang (0)',showlegend=True),keys),spec(f,keys))
    analysis_panel(5)
elif page==NAMES[6]:
    header('Dinamika dan struktur ketenagakerjaan','Februari, Mei, Agustus','06 / TENAGA KERJA')
    dataset_links(6)
    explain_topic(6)
    st.caption('Data kabupaten/kota hanya tersedia pada Agustus. Angka bertanda * perlu dibaca dengan hati-hati. Diploma dan Universitas digabung pada Februari dan Mei, tetapi dipisah pada Agustus.')
    d=data(6,'ketenagakerjaan_ringkasan_2026.csv').sort_values('bulan_no');keys=TOPIC_SOURCES[6];q=st.selectbox('Periode indikator',d.bulan.tolist(),index=len(d)-1);a=d[d.bulan.eq(q)].iloc[0];key=keys[d.bulan.tolist().index(q)]
    context(q)
    kpis([('Angkatan kerja',fmt(a.angkatan_kerja_juta)+' juta orang',q,key),('TPT',fmt(a.tpt)+'%',q,key),('TPAK',fmt(a.tpak)+'%',q,key),('Penduduk bekerja',fmt(a.bekerja_juta)+' juta',q,key),('Pekerja formal',fmt(a.formal)+'%',q,key)])
    signals([('Perubahan TPT',signed(a.perubahan_tpt_poin,' pp'),'Dibanding periode survei sebelumnya; — bila tidak tersedia',q,6),('Pekerja informal',fmt(a.informal)+'%','Porsi dari penduduk bekerja',q,6),('Selisih TPAK Laki-Laki dan Perempuan',fmt(a.tpak_laki-a.tpak_perempuan)+' pp','Laki-laki dikurangi perempuan',q,6)])
    insight(f'Pada {q}, {fmt(a.bekerja_juta)} juta penduduk bekerja dan tingkat pengangguran sebesar {fmt(a.tpt)}%. Sebagian besar pekerja berada di kegiatan informal ({fmt(a.informal)}%).')
    chart(donut(['Bekerja','Pengangguran'],[a.bekerja_juta,a.pengangguran_juta],'Komposisi angkatan kerja Jawa Timur menurut status kegiatan • juta orang',fmt(a.angkatan_kerja_juta)+' juta',['#2563EB','#D62F50']),key,reading=f'Bekerja: {fmt(a.bekerja_juta)} juta; pengangguran: {fmt(a.pengangguran_juta)} juta orang.')
    section('Pekerjaan dan Jam Kerja','Data tersedia pada Februari, Mei, dan Agustus.')
    def rename(fig,mapping):return fig.for_each_trace(lambda t:t.update(name=mapping.get(t.name,t.name)))
    pair(spec(rename(line(d,'bulan',['tpt','tpt_kota','tpt_desa'],'Pengangguran terbuka • %'),{'tpt':'Jawa Timur','tpt_kota':'Perkotaan','tpt_desa':'Perdesaan'}),keys),spec(rename(bar(d,'bulan',['formal','informal'],'Status formal dan informal • %',barmode='stack'),{'formal':'Formal','informal':'Informal'}),keys))
    pair(spec(rename(bar(d,'bulan',['penuh','paruh_waktu','setengah_pengangguran'],'Struktur jam kerja • %',barmode='stack'),{'penuh':'Penuh','paruh_waktu':'Paruh waktu','setengah_pengangguran':'Setengah pengangguran'}),keys),spec(rename(bar(d,'bulan',['tpak_laki','tpak_perempuan'],'Partisipasi angkatan kerja menurut gender • %',barmode='group'),{'tpak_laki':'Laki-laki','tpak_perempuan':'Perempuan'}),keys))
    section('Pekerja dan Pengangguran menurut Sektor dan Pendidikan','Sektor pekerjaan dan pendidikan pada bulan yang dipilih.')
    s=data(6,'ketenagakerjaan_sektor_2026.csv');s=s[s.bulan.eq(q)].nlargest(10,'persen').sort_values('persen');p=data(6,'tpt_pendidikan_2026.csv');p=p[p.bulan.eq(q)].sort_values('tpt')
    s=s.assign(sektor_label=s.sektor.where(~s.rse_tinggi,s.sektor+' *'));p=p.assign(pendidikan_label=p.pendidikan.where(~p.rse_tinggi,p.pendidikan+' *'))
    edu_key='kerja_mei' if q=='Februari' else key
    pair(spec(hbar(s,'persen','sektor_label','10 sektor penyerap pekerja • %'),[key],370),spec(hbar(p,'tpt','pendidikan_label','TPT menurut pendidikan • %'),[edu_key],370))
    pe=data(6,'pekerja_pendidikan_2026.csv');pe=pe[pe.bulan.eq(q)].sort_values('persen')
    pair(spec(line(d,'bulan','tpak','TPAK Jawa Timur • %'),keys),spec(hbar(pe,'persen','pendidikan','Penduduk bekerja menurut pendidikan • %'),[key],340))
    section('Data menurut Kabupaten/Kota • Agustus 2026');context('Agustus · kabupaten/kota');k=data(6,'tpt_tpak_kab_kota_agustus_2026.csv');measure=st.radio('Indikator',['tpt','tpak'],horizontal=True,format_func=str.upper)
    k=k.assign(wilayah_label=k.kabupaten_kota.where(~k.tpt_rse_tinggi,k.kabupaten_kota+' *') if measure=='tpt' else k.kabupaten_kota)
    pair(spec(hbar(k.nlargest(10,measure).sort_values(measure),measure,'wilayah_label',f'10 {measure.upper()} tertinggi • %'),['kerja_ags'],350),spec(hbar(k.nsmallest(10,measure).sort_values(measure,ascending=False),measure,'wilayah_label',f'10 {measure.upper()} terendah • %'),['kerja_ags'],350))
    section('Perbandingan wilayah','TPT menunjukkan pengangguran, sedangkan TPAK menunjukkan partisipasi kerja. Grafik tidak membuktikan bahwa satu menyebabkan yang lain.')
    k=k.assign(ketelitian=k.tpt_rse_tinggi.map({True:'Ketidakpastian tinggi',False:'Tanpa tanda ketidakpastian tinggi'}))
    f=px.scatter(k,x='tpak',y='tpt',color='ketelitian',symbol='ketelitian',hover_name='kabupaten_kota',title='TPAK dan TPT 38 kabupaten/kota • %',color_discrete_map={'Ketidakpastian tinggi':'#D62F50','Tanpa tanda ketidakpastian tinggi':'#2563EB'})
    chart(f,'kerja_ags',height=400,reading=f'TPT tertinggi: {k.loc[k.tpt.idxmax(),"kabupaten_kota"]} ({fmt(k.tpt.max())}%); terendah: {k.loc[k.tpt.idxmin(),"kabupaten_kota"]} ({fmt(k.tpt.min())}%). {int(k.tpt_rse_tinggi.sum())} angka TPT bertanda * perlu dibaca hati-hati.',question='Sumbu X: TPAK (%). Sumbu Y: TPT (%). Agustus 2026.')
    selected=st.selectbox('Detail kabupaten/kota',['Semua wilayah']+sorted(k.kabupaten_kota.unique().tolist()),key='labor_region')
    if selected!='Semua wilayah':
        row=k[k.kabupaten_kota.eq(selected)].iloc[0];kpis([('TPT '+selected,fmt(row.tpt)+'%','Agustus · '+('Ketidakpastian tinggi' if row.tpt_rse_tinggi else 'Tanpa tanda ketidakpastian tinggi'),'kerja_ags'),('TPAK '+selected,fmt(row.tpak)+'%','Agustus','kerja_ags')])
    analysis_panel(6)
