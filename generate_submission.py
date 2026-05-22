"""
Generates all three Unstop submission files:
  1. DriveLegal_Document.docx
  2. DriveLegal_Presentation.pptx
  3. DriveLegal_Code.zip
Run: python generate_submission.py
"""

import zipfile, os
from pathlib import Path

# ── 1. WORD DOCUMENT ─────────────────────────────────────────────────────────

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_heading_color(para, r, g, b):
    for run in para.runs:
        run.font.color.rgb = RGBColor(r, g, b)

def add_table_row(table, cells, bold_first=False):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        cell.text = text
        if bold_first and i == 0:
            cell.paragraphs[0].runs[0].bold = True

def build_docx(out_path):
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.5)

    # ── Title ──
    title = doc.add_heading("DriveLegal", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_heading_color(title, 22, 163, 74)

    sub = doc.add_paragraph("AI-Powered Traffic Law & Challan Assistant")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].bold = True
    sub.runs[0].font.size = Pt(13)

    sub2 = doc.add_paragraph("National Road Safety Hackathon 2026 | CoERS, IIT Madras | Topic: DriveLegal")
    sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub2.runs[0].font.color.rgb = RGBColor(100, 116, 139)
    sub2.runs[0].font.size = Pt(10)
    doc.add_paragraph()

    # ── Section 1: Project Overview ──
    h1 = doc.add_heading("1. Project Overview", 1)
    set_heading_color(h1, 22, 163, 74)
    doc.add_paragraph(
        "DriveLegal is a full-stack web application that provides location-specific, accurate traffic law "
        "information for India and internationally. It integrates national rules with state and local enforcement "
        "regulations to improve road safety compliance. The tool is built without any paid AI API, making it "
        "completely free and offline-capable."
    )

    # ── Section 2: Problem Statement ──
    h1 = doc.add_heading("2. Problem Statement", 1)
    set_heading_color(h1, 22, 163, 74)
    doc.add_paragraph(
        "India records over 1.5 lakh road accident deaths annually, many of which are caused by traffic violations "
        "such as drunk driving, speeding, no helmet, and wrong-side driving. A key contributor is lack of "
        "awareness: citizens do not know the exact fines, the legal sections, or state-specific variations. "
        "DriveLegal directly addresses this by making traffic law information accessible, accurate, and conversational."
    )

    # ── Section 3: Key Features ──
    h1 = doc.add_heading("3. Key Features", 1)
    set_heading_color(h1, 22, 163, 74)

    features = [
        ("AI Chatbot",          "Natural-language assistant that answers traffic law questions, supports 15+ intents (DUI, speed, helmet, mobile, accident, challan payment, documents), extracts location and vehicle type from the query, and gives state-specific responses."),
        ("Challan Calculator",  "Calculates exact fine based on violation type, Indian state, vehicle category, and whether the offender is a first-time or repeat offender. Includes imprisonment terms and additional penalties where applicable."),
        ("Laws Explorer",       "Searchable database of all 22+ MV Act 2019 violations with section references, fine amounts, imprisonment terms, and speed limit table. Filterable by category and keyword."),
        ("Global Laws",         "Traffic laws for 8 countries: India, USA, UK, UAE, Singapore, Australia, Germany, Canada — including BAC limits, speed units, key rules, emergency numbers, and a visual BAC comparison chart."),
        ("Geo-Fenced Lookup",   "Uses browser GPS and OpenStreetMap Nominatim (free, no API key) to detect the user's city and state, enabling location-aware chatbot and challan responses."),
        ("Offline Support",     "All API responses are cached in browser localStorage. An offline banner is shown when the network is unavailable, and the app continues to function using cached data."),
    ]

    for feat, desc in features:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(f"{feat}: ")
        run.bold = True
        p.add_run(desc)

    # ── Section 4: Architecture ──
    h1 = doc.add_heading("4. Technical Architecture", 1)
    set_heading_color(h1, 22, 163, 74)

    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Layer"
    hdr[1].text = "Technology"
    for cell in hdr:
        cell.paragraphs[0].runs[0].bold = True

    rows = [
        ("Frontend",     "React 18, Vite 5, Tailwind CSS 3, react-markdown, lucide-react"),
        ("Backend",      "Python 3.13, FastAPI 0.111, Uvicorn (ASGI server)"),
        ("AI / NLP",     "Custom rule-based NLP engine — regex intent detection, entity extraction (state, vehicle type, country), keyword matching against MV Act database"),
        ("Data Layer",   "JSON files — violations.json (MV Act 2019), state_fines.json (10 states), global_laws.json (8 countries)"),
        ("Geo-location", "Browser Geolocation API + Nominatim reverse geocoding (free, open-source)"),
        ("Offline",      "localStorage caching, navigator.onLine detection"),
    ]
    for r in rows:
        add_table_row(table, r, bold_first=True)
    doc.add_paragraph()

    # ── Section 5: Data Coverage ──
    h1 = doc.add_heading("5. Data Coverage", 1)
    set_heading_color(h1, 22, 163, 74)

    doc.add_heading("5.1 Indian Violations (MV Amendment Act 2019)", 2)
    viol_table = doc.add_table(rows=1, cols=3)
    viol_table.style = "Table Grid"
    hdr = viol_table.rows[0].cells
    for i, h in enumerate(["Section", "Violation", "Fine (First Offence)"]):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].bold = True

    violations = [
        ("Sec 181",   "Driving without license",            "₹5,000"),
        ("Sec 183",   "Over-speeding (LMV)",                "₹1,000"),
        ("Sec 183",   "Over-speeding (HMV)",                "₹2,000"),
        ("Sec 184",   "Dangerous/reckless driving",         "₹5,000 + 6 months jail"),
        ("Sec 185",   "Drunk driving (DUI)",                "₹10,000 + 6 months jail"),
        ("Sec 192",   "Unregistered vehicle",               "₹5,000"),
        ("Sec 194B",  "No seat belt",                       "₹1,000"),
        ("Sec 194C",  "No helmet",                          "₹1,000 + 3 months suspension"),
        ("Sec 194E",  "Obstructing emergency vehicle",      "₹10,000"),
        ("Sec 194F",  "Mobile phone while driving",         "₹5,000"),
        ("Sec 196",   "Driving without insurance",          "₹2,000 + 3 months jail"),
        ("Sec 199A",  "Juvenile/minor driving",             "₹25,000 + 3 years (guardian)"),
        ("Sec 194",   "Overloading (goods vehicle)",        "₹20,000 + ₹2,000/extra tonne"),
        ("Sec 177",   "Red light/signal jumping",           "₹1,000"),
        ("Sec 190(2)","No PUC certificate",                 "₹10,000 + 6 months jail"),
    ]
    for r in violations:
        add_table_row(viol_table, r)
    doc.add_paragraph()

    doc.add_heading("5.2 State-Specific Fines", 2)
    doc.add_paragraph("The following 10 states have dedicated overrides in the system:")
    states_list = ["Delhi", "Maharashtra", "Karnataka", "Tamil Nadu", "Telangana",
                   "Gujarat", "Rajasthan", "West Bengal", "Punjab", "Kerala"]
    for s in states_list:
        doc.add_paragraph(s, style="List Bullet")

    doc.add_heading("5.3 International Coverage", 2)
    doc.add_paragraph("Traffic laws, BAC limits, speed units, and emergency numbers for:")
    for country in ["India 🇮🇳", "USA 🇺🇸", "United Kingdom 🇬🇧", "UAE 🇦🇪",
                    "Singapore 🇸🇬", "Australia 🇦🇺", "Germany 🇩🇪", "Canada 🇨🇦"]:
        doc.add_paragraph(country, style="List Bullet")
    doc.add_paragraph()

    # ── Section 6: Software Packages ──
    h1 = doc.add_heading("6. Software Packages Used", 1)
    set_heading_color(h1, 22, 163, 74)

    doc.add_heading("6.1 Backend (Python)", 2)
    be_table = doc.add_table(rows=1, cols=3)
    be_table.style = "Table Grid"
    for i, h in enumerate(["Package", "Version", "Purpose"]):
        be_table.rows[0].cells[i].text = h
        be_table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    for r in [
        ("fastapi",          ">=0.111.0",  "REST API framework"),
        ("uvicorn[standard]",">=0.29.0",   "ASGI server to serve FastAPI"),
        ("pydantic",         ">=2.0.0",    "Request/response data validation"),
        ("json (stdlib)",    "built-in",   "Loading and serving JSON data files"),
        ("re (stdlib)",      "built-in",   "Regex-based intent and entity detection"),
        ("pathlib (stdlib)", "built-in",   "Cross-platform file path resolution"),
    ]:
        add_table_row(be_table, r, bold_first=True)
    doc.add_paragraph()

    doc.add_heading("6.2 Frontend (Node.js / npm)", 2)
    fe_table = doc.add_table(rows=1, cols=3)
    fe_table.style = "Table Grid"
    for i, h in enumerate(["Package", "Version", "Purpose"]):
        fe_table.rows[0].cells[i].text = h
        fe_table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    for r in [
        ("react",          "^18.3.1",  "UI component library"),
        ("react-dom",      "^18.3.1",  "DOM rendering for React"),
        ("vite",           "^5.3.1",   "Build tool and dev server"),
        ("tailwindcss",    "^3.4.4",   "Utility-first CSS framework"),
        ("react-markdown", "^9.0.1",   "Render markdown in chat bubbles"),
        ("lucide-react",   "^0.395.0", "Icon set"),
        ("autoprefixer",   "^10.4.19", "CSS vendor prefixing"),
        ("postcss",        "^8.4.38",  "CSS post-processing"),
    ]:
        add_table_row(fe_table, r, bold_first=True)
    doc.add_paragraph()

    # ── Section 7: Assumptions ──
    h1 = doc.add_heading("7. Assumptions", 1)
    set_heading_color(h1, 22, 163, 74)

    assumptions = [
        "Fine amounts are sourced from the Motor Vehicles (Amendment) Act, 2019, as notified by the Ministry of Road Transport and Highways (MORTH). The Act became effective on 1st September 2019.",
        "State-specific fine overrides are based on publicly available state government notifications. States not listed in the system default to the national baseline fine.",
        "The BAC limit for India is quoted as '30mg per 100ml of blood' as per Section 185 of the MV Act. This is approximately 0.03% BAC.",
        "For commercial (professional) drivers in India, zero alcohol tolerance applies, as opposed to the 30mg/100ml limit for private vehicle drivers.",
        "International traffic law data is simplified for awareness purposes. Specific rules within US states, Canadian provinces, or Australian territories may vary from the national summary shown.",
        "Geo-fenced location detection requires the user to grant browser location permission. The feature uses OpenStreetMap Nominatim (a free, open-source reverse geocoding API) and does not send data to any paid third-party service.",
        "The AI chatbot uses a rule-based NLP engine with regex pattern matching and keyword lookup. It does not use any Large Language Model API, ensuring zero API cost and full offline capability once data is loaded.",
        "Offline functionality relies on browser localStorage. Clearing browser data will remove cached responses.",
        "The PUC (Pollution Under Control) fine of ₹10,000 under Section 190(2) applies to vehicles found polluting beyond prescribed norms, not merely for a missing certificate.",
        "The e-challan payment link points to the national government portal (echallan.parivahan.gov.in), which is the official platform for all state traffic challans in India.",
    ]

    for i, assumption in enumerate(assumptions, 1):
        p = doc.add_paragraph(style="List Number")
        p.add_run(assumption)

    # ── Section 8: How to Run ──
    h1 = doc.add_heading("8. How to Run the Project", 1)
    set_heading_color(h1, 22, 163, 74)

    doc.add_heading("8.1 Prerequisites", 2)
    for req in ["Python 3.10 or above", "Node.js 18 or above", "npm 9 or above"]:
        doc.add_paragraph(req, style="List Bullet")

    doc.add_heading("8.2 Backend", 2)
    for step in [
        "Navigate to the /backend folder",
        "Run: pip install -r requirements.txt",
        "Run: uvicorn main:app --reload",
        "Backend runs at http://localhost:8000",
        "API documentation available at http://localhost:8000/docs",
    ]:
        doc.add_paragraph(step, style="List Number")

    doc.add_heading("8.3 Frontend", 2)
    for step in [
        "Navigate to the /frontend folder",
        "Run: npm install",
        "Run: npm run dev",
        "App opens at http://localhost:5173",
    ]:
        doc.add_paragraph(step, style="List Number")

    p = doc.add_paragraph()
    run = p.add_run("Windows shortcut: ")
    run.bold = True
    p.add_run("Double-click start_backend.bat and start_frontend.bat in the root folder.")

    doc.save(out_path)
    print(f"  [OK] Document saved: {out_path}")


# ── 2. POWERPOINT ─────────────────────────────────────────────────────────────

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.text import PP_ALIGN

BG_DARK   = PptxRGB(0x0F, 0x17, 0x2A)
BG_PANEL  = PptxRGB(0x1E, 0x29, 0x3B)
GREEN     = PptxRGB(0x16, 0xA3, 0x4A)
GREEN_LT  = PptxRGB(0x4A, 0xDE, 0x80)
WHITE     = PptxRGB(0xFF, 0xFF, 0xFF)
GRAY      = PptxRGB(0x94, 0xA3, 0xB8)
YELLOW    = PptxRGB(0xFA, 0xCC, 0x15)
RED       = PptxRGB(0xEF, 0x44, 0x44)
ORANGE    = PptxRGB(0xFB, 0x92, 0x3C)

W = Inches(13.33)
H = Inches(7.5)

def add_bg(slide, color=BG_DARK):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def txb(slide, text, left, top, width, height, size=18, bold=False, color=WHITE,
        align=PP_ALIGN.LEFT, italic=False, wrap=True):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf  = box.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size     = Pt(size)
    run.font.bold     = bold
    run.font.italic   = italic
    run.font.color.rgb = color
    return box

def rect(slide, left, top, width, height, fill_color, alpha=None):
    shape = slide.shapes.add_shape(1, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape

def pill(slide, text, left, top, width=Inches(2), height=Inches(0.45),
         bg=GREEN, txt_color=WHITE, size=14, bold=True):
    r = rect(slide, left, top, width, height, bg)
    txb(slide, text, left, top, width, height, size=size, bold=bold,
        color=txt_color, align=PP_ALIGN.CENTER)

def build_pptx(out_path):
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H

    blank = prs.slide_layouts[6]  # completely blank

    # ── Slide 1: Welcome ──────────────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank)
    add_bg(s1)
    rect(s1, 0, 0, W, Inches(0.08), GREEN)                           # top accent bar
    rect(s1, 0, H - Inches(0.08), W, Inches(0.08), GREEN)            # bottom bar

    # Road graphic accent
    rect(s1, Inches(9.5), Inches(1.5), Inches(3.5), Inches(4.5), BG_PANEL)
    txb(s1, "🚦", Inches(9.8), Inches(2), Inches(3), Inches(1.5),
        size=80, align=PP_ALIGN.CENTER)
    txb(s1, "🛣️", Inches(9.8), Inches(4), Inches(3), Inches(1.5),
        size=60, align=PP_ALIGN.CENTER)

    txb(s1, "DriveLegal", Inches(0.8), Inches(1.8), Inches(8), Inches(1.5),
        size=64, bold=True, color=GREEN_LT)
    txb(s1, "AI-Powered Traffic Law & Challan Assistant",
        Inches(0.8), Inches(3.4), Inches(8.5), Inches(0.8),
        size=24, bold=True, color=WHITE)
    txb(s1, "Know your rights. Know your fines. Drive safe.",
        Inches(0.8), Inches(4.2), Inches(8.5), Inches(0.6),
        size=16, italic=True, color=GRAY)

    txb(s1, "National Road Safety Hackathon 2026",
        Inches(0.8), Inches(5.5), Inches(8), Inches(0.5),
        size=13, color=GRAY)
    txb(s1, "CoERS · RBG Labs · IIT Madras",
        Inches(0.8), Inches(6.0), Inches(8), Inches(0.5),
        size=13, color=GRAY)
    txb(s1, "Topic: DriveLegal",
        Inches(0.8), Inches(6.5), Inches(3), Inches(0.4),
        size=13, bold=True, color=GREEN_LT)

    # ── Slide 2: The Problem ──────────────────────────────────────────────────
    s2 = prs.slides.add_slide(blank)
    add_bg(s2)
    rect(s2, 0, 0, W, Inches(0.08), RED)

    txb(s2, "The Problem", Inches(0.8), Inches(0.3), Inches(10), Inches(0.8),
        size=36, bold=True, color=RED)
    txb(s2, "India's road accident crisis demands smarter compliance tools",
        Inches(0.8), Inches(1.1), Inches(11), Inches(0.5),
        size=16, italic=True, color=GRAY)

    stats = [
        ("1.5 Lakh+", "Deaths/year on Indian roads", RED),
        ("4.5 Lakh+", "Serious injuries annually",   ORANGE),
        ("~40%",      "Caused by traffic violations", YELLOW),
        ("Millions",  "Unaware of exact fine amounts", GRAY),
    ]
    for i, (num, label, color) in enumerate(stats):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + col * 5.8)
        y = Inches(1.9 + row * 1.9)
        rect(s2, x, y, Inches(5.2), Inches(1.6), BG_PANEL)
        txb(s2, num, x + Inches(0.15), y + Inches(0.1), Inches(4.8), Inches(0.8),
            size=40, bold=True, color=color)
        txb(s2, label, x + Inches(0.15), y + Inches(0.85), Inches(4.8), Inches(0.6),
            size=14, color=GRAY)

    txb(s2, "Root Cause: Citizens don't know traffic laws, exact fines, or state-specific rules.",
        Inches(0.8), Inches(5.9), Inches(11), Inches(0.7),
        size=16, bold=True, color=WHITE)

    # ── Slide 3: Our Solution ─────────────────────────────────────────────────
    s3 = prs.slides.add_slide(blank)
    add_bg(s3)
    rect(s3, 0, 0, W, Inches(0.08), GREEN)

    txb(s3, "Our Solution — DriveLegal", Inches(0.8), Inches(0.3), Inches(12), Inches(0.8),
        size=36, bold=True, color=GREEN_LT)
    txb(s3, "A single platform that makes traffic law accessible, accurate, and conversational",
        Inches(0.8), Inches(1.1), Inches(11), Inches(0.5),
        size=16, italic=True, color=GRAY)

    features = [
        ("🤖", "AI Chatbot",          "Ask any traffic law question in plain language.\nGet instant answers with fine amounts and legal sections."),
        ("🧮", "Challan Calculator",  "Select violation + state + vehicle type.\nGet exact fine, imprisonment terms, and payment link."),
        ("📚", "Laws Explorer",       "Browse all 22+ MV Act 2019 violations.\nFilter by category, search by keyword."),
        ("🌍", "Global Coverage",     "Traffic laws for 8 countries.\nBAC limits, speed rules, emergency numbers."),
    ]
    for i, (icon, title, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        x = Inches(0.7 + col * 6.2)
        y = Inches(1.9 + row * 2.3)
        rect(s3, x, y, Inches(5.8), Inches(2.0), BG_PANEL)
        txb(s3, icon, x + Inches(0.2), y + Inches(0.2), Inches(0.8), Inches(0.8), size=30)
        txb(s3, title, x + Inches(1.1), y + Inches(0.15), Inches(4.4), Inches(0.55),
            size=18, bold=True, color=GREEN_LT)
        txb(s3, desc, x + Inches(1.1), y + Inches(0.7), Inches(4.4), Inches(1.1),
            size=12, color=GRAY)

    # ── Slide 4: Key Technical Features ──────────────────────────────────────
    s4 = prs.slides.add_slide(blank)
    add_bg(s4)
    rect(s4, 0, 0, W, Inches(0.08), GREEN)

    txb(s4, "Key Technical Features", Inches(0.8), Inches(0.3), Inches(12), Inches(0.8),
        size=36, bold=True, color=WHITE)

    items = [
        ("📍 Geo-Fenced Lookup",     "Browser GPS + OpenStreetMap Nominatim → detects city & state automatically → context-aware responses"),
        ("🔌 Offline First",         "All API responses cached in localStorage · Offline banner · Works in low-network conditions"),
        ("🧠 Rule-Based NLP Engine", "Regex intent detection · Entity extraction (state, vehicle type, country) · 15+ intents · Zero API cost"),
        ("📊 State-Specific Fines",  "10 Indian states with fine overrides: Delhi, Maharashtra, Karnataka, TN, Telangana, Gujarat, Rajasthan, WB, Punjab, Kerala"),
        ("🌐 Global BAC Comparison", "Visual bar chart comparing Blood Alcohol Limits across 8 countries — unique feature for global compliance awareness"),
        ("💳 E-Challan Integration", "Direct link to parivahan.gov.in · State helpline numbers · Step-by-step payment guide in chatbot"),
    ]
    for i, (title, desc) in enumerate(items):
        y = Inches(1.3 + i * 0.98)
        rect(s4, Inches(0.6), y, Inches(11.8), Inches(0.85), BG_PANEL)
        txb(s4, title, Inches(0.85), y + Inches(0.08), Inches(3.5), Inches(0.7),
            size=14, bold=True, color=GREEN_LT)
        txb(s4, desc, Inches(4.4), y + Inches(0.08), Inches(8.2), Inches(0.7),
            size=12, color=GRAY)

    # ── Slide 5: Tech Architecture ────────────────────────────────────────────
    s5 = prs.slides.add_slide(blank)
    add_bg(s5)
    rect(s5, 0, 0, W, Inches(0.08), GREEN)

    txb(s5, "Technical Architecture", Inches(0.8), Inches(0.3), Inches(12), Inches(0.8),
        size=36, bold=True, color=WHITE)

    # Architecture diagram
    layers = [
        (Inches(0.5),  BG_PANEL,  "🖥️  FRONTEND",  "React 18 · Vite · Tailwind CSS · react-markdown · Lucide Icons", "Port 5173"),
        (Inches(2.4),  PptxRGB(0x14, 0x53, 0x2D), "⚡  API LAYER", "FastAPI (Python) · Pydantic v2 · Uvicorn ASGI · CORS Middleware", "Port 8000"),
        (Inches(4.3),  PptxRGB(0x1E, 0x3A, 0x5F), "🧠  NLP ENGINE", "Regex Intent Detection · Entity Extraction · Response Builder", "Runs in backend"),
        (Inches(6.2),  PptxRGB(0x2D, 0x1B, 0x69), "💾  DATA LAYER", "violations.json · state_fines.json · global_laws.json", "~50KB, offline"),
    ]
    for lx, lc, lt, ld, ls in layers:
        rect(s5, Inches(0.5), lx, Inches(12.3), Inches(1.6), lc)
        txb(s5, lt, Inches(0.7), lx + Inches(0.1), Inches(3.5), Inches(0.55),
            size=15, bold=True, color=GREEN_LT)
        txb(s5, ld, Inches(0.7), lx + Inches(0.65), Inches(9), Inches(0.7),
            size=12, color=GRAY)
        txb(s5, ls, Inches(10.5), lx + Inches(0.35), Inches(2.2), Inches(0.5),
            size=11, italic=True, color=PptxRGB(0x60, 0x80, 0xA0), align=PP_ALIGN.RIGHT)

    txb(s5, "No paid API keys required. 100% open-source stack. Works offline.",
        Inches(0.8), Inches(6.8), Inches(11), Inches(0.5),
        size=14, bold=True, color=GREEN_LT, align=PP_ALIGN.CENTER)

    # ── Slide 6: Demo & Evaluation Criteria ───────────────────────────────────
    s6 = prs.slides.add_slide(blank)
    add_bg(s6)
    rect(s6, 0, 0, W, Inches(0.08), GREEN)

    txb(s6, "How We Meet Evaluation Criteria", Inches(0.8), Inches(0.3), Inches(12), Inches(0.8),
        size=32, bold=True, color=WHITE)

    criteria = [
        ("✅", "Legal accuracy &\nregulatory coverage",       GREEN,    "MV Amendment Act 2019 — all sections, correct amounts.\n10 Indian states with overrides. 8 countries."),
        ("✅", "Challan calculator\nfunctionality",            GREEN,    "Exact fine by: violation + state + vehicle type + repeat offender\nIncludes imprisonment, additional penalties, payment link."),
        ("✅", "Information integration\nacross countries",    GREEN,    "8 countries: India, USA, UK, UAE, Singapore, Australia, Germany, Canada\nBAC comparison chart. Emergency numbers per country."),
        ("✅", "User interface &\naccessibility",              GREEN,    "Dark-mode React app. Mobile-responsive. Keyboard-accessible.\nOffline banner. Location detection. Typing indicators."),
    ]
    for i, (chk, crit, color, detail) in enumerate(criteria):
        col = i % 2
        row = i // 2
        x = Inches(0.6 + col * 6.3)
        y = Inches(1.4 + row * 2.6)
        rect(s6, x, y, Inches(5.9), Inches(2.3), BG_PANEL)
        txb(s6, chk, x + Inches(0.15), y + Inches(0.15), Inches(0.6), Inches(0.6),
            size=24, color=GREEN_LT)
        txb(s6, crit, x + Inches(0.8), y + Inches(0.1), Inches(4.8), Inches(0.8),
            size=15, bold=True, color=WHITE)
        txb(s6, detail, x + Inches(0.15), y + Inches(1.1), Inches(5.5), Inches(1.0),
            size=11, color=GRAY)

    # ── Slide 7: Thank You ────────────────────────────────────────────────────
    s7 = prs.slides.add_slide(blank)
    add_bg(s7)
    rect(s7, 0, 0, W, Inches(0.08), GREEN)
    rect(s7, 0, H - Inches(0.08), W, Inches(0.08), GREEN)

    txb(s7, "🚦", Inches(5.6), Inches(0.8), Inches(2), Inches(1.5),
        size=72, align=PP_ALIGN.CENTER)
    txb(s7, "Thank You!", Inches(2), Inches(2.1), Inches(9.5), Inches(1.4),
        size=60, bold=True, color=GREEN_LT, align=PP_ALIGN.CENTER)
    txb(s7, "DriveLegal — Making every road a safer road",
        Inches(2), Inches(3.5), Inches(9.5), Inches(0.7),
        size=20, italic=True, color=WHITE, align=PP_ALIGN.CENTER)

    txb(s7, "📁 Code: /DriveLegal  |  🐍 Python + FastAPI  |  ⚛️ React + Vite  |  📊 MV Act 2019 Data",
        Inches(1), Inches(4.6), Inches(11.5), Inches(0.6),
        size=13, color=GRAY, align=PP_ALIGN.CENTER)

    txb(s7, "National Road Safety Hackathon 2026  ·  CoERS, RBG Labs, IIT Madras",
        Inches(1), Inches(5.5), Inches(11.5), Inches(0.5),
        size=13, color=GRAY, align=PP_ALIGN.CENTER)

    txb(s7, '"Know your traffic laws. Know your rights. Drive legal."',
        Inches(1.5), Inches(6.3), Inches(10), Inches(0.6),
        size=15, bold=True, color=GREEN_LT, align=PP_ALIGN.CENTER)

    prs.save(out_path)
    print(f"  [OK] Presentation saved: {out_path}")


# ── 3. CODE ZIP ───────────────────────────────────────────────────────────────

def build_zip(project_root, out_path):
    EXCLUDE_DIRS  = {'.git', 'node_modules', '__pycache__', 'dist', '.venv', 'venv', 'submission'}
    EXCLUDE_FILES = {'generate_submission.py', '.DS_Store', 'Thumbs.db'}

    with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(project_root):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for file in files:
                if file in EXCLUDE_FILES or file.endswith('.pyc'):
                    continue
                abs_path = Path(root) / file
                arc_path = abs_path.relative_to(project_root.parent)
                zf.write(abs_path, arc_path)

    size_kb = Path(out_path).stat().st_size // 1024
    print(f"  [OK] Code ZIP saved: {out_path} ({size_kb} KB)")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = Path(__file__).parent
    out  = root / "submission"
    out.mkdir(exist_ok=True)

    print("\n=== Generating Unstop submission files ===\n")

    build_docx(out / "DriveLegal_Document.docx")
    build_pptx(out / "DriveLegal_Presentation.pptx")
    build_zip(root, out / "DriveLegal_Code.zip")

    print("\nAll files ready in:", out)
    print("   DriveLegal_Document.docx     -> Upload as 'Detailed Document'")
    print("   DriveLegal_Presentation.pptx -> Upload as 'Presentation PPT'")
    print("   DriveLegal_Code.zip          -> Upload as 'Code (Entire Product)'")
