"""
Visual System Working & Architecture Diagrams PDF Generator for Smart Expense Tracker.
Generates a 4-page presentation-ready PDF with crisp vector flowcharts,
architecture diagrams, ER diagrams, and teacher-friendly step-by-step explanations.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.pdfgen import canvas

# Color Palette
NAVY = colors.HexColor("#1E3A8A")
BLUE = colors.HexColor("#2563EB")
LIGHT_BLUE = colors.HexColor("#EFF6FF")
TEAL = colors.HexColor("#0D9488")
LIGHT_TEAL = colors.HexColor("#F0FDFA")
GREEN = colors.HexColor("#059669")
LIGHT_GREEN = colors.HexColor("#ECFDF5")
AMBER = colors.HexColor("#D97706")
LIGHT_AMBER = colors.HexColor("#FFFBEB")
ROSE = colors.HexColor("#E11D48")
LIGHT_ROSE = colors.HexColor("#FFF1F2")
PURPLE = colors.HexColor("#7C3AED")
LIGHT_PURPLE = colors.HexColor("#F5F3FF")
SLATE_DARK = colors.HexColor("#0F172A")
SLATE_TEXT = colors.HexColor("#334155")
SLATE_MUTED = colors.HexColor("#64748B")
SLATE_BORDER = colors.HexColor("#CBD5E1")
SLATE_BG = colors.HexColor("#F8FAFC")


class DiagramCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total)
            super().showPage()
        super().save()

    def _draw_chrome(self, total):
        self.saveState()
        # Header
        self.setFont("Helvetica-Bold", 8.5)
        self.setFillColor(NAVY)
        self.drawString(40, 810, "SMART EXPENSE TRACKER — SYSTEM WORKING & FLOW DIAGRAMS")
        self.setFont("Helvetica", 8)
        self.setFillColor(SLATE_MUTED)
        self.drawRightString(555, 810, "Developed by Disha Prajapati")
        self.setStrokeColor(BLUE)
        self.setLineWidth(1)
        self.line(40, 802, 555, 802)

        # Footer
        self.setStrokeColor(SLATE_BORDER)
        self.setLineWidth(0.7)
        self.line(40, 42, 555, 42)
        self.setFont("Helvetica", 8)
        self.setFillColor(SLATE_MUTED)
        self.drawString(40, 29, "Viva / Teacher Presentation Guide | Visual Architecture & Data Flow")
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(NAVY)
        self.drawRightString(555, 29, f"Page {self._pageNumber} of {total}")
        self.restoreState()


def get_styles():
    return {
        "Title": ParagraphStyle(
            "Title", fontName="Helvetica-Bold", fontSize=15.5, leading=19,
            textColor=NAVY, spaceAfter=3
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle", fontName="Helvetica", fontSize=9.5, leading=13,
            textColor=SLATE_MUTED, spaceAfter=8
        ),
        "Section": ParagraphStyle(
            "Section", fontName="Helvetica-Bold", fontSize=11, leading=15,
            textColor=BLUE, spaceBefore=6, spaceAfter=4
        ),
        "Body": ParagraphStyle(
            "Body", fontName="Helvetica", fontSize=8.7, leading=12.2,
            textColor=SLATE_DARK, spaceAfter=4
        ),
        "BoxTitle": ParagraphStyle(
            "BoxTitle", fontName="Helvetica-Bold", fontSize=9, leading=12,
            textColor=NAVY
        ),
    }


def draw_box(d: Drawing, x, y, w, h, title, subtitle="", fill=LIGHT_BLUE, stroke=BLUE, title_color=NAVY):
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1.3))
    if subtitle:
        d.add(String(x + w / 2, y + h / 2 + 4, title, fontName="Helvetica-Bold", fontSize=8.5, fillColor=title_color, textAnchor="middle"))
        d.add(String(x + w / 2, y + h / 2 - 8, subtitle, fontName="Helvetica", fontSize=7.2, fillColor=SLATE_TEXT, textAnchor="middle"))
    else:
        d.add(String(x + w / 2, y + h / 2 - 3, title, fontName="Helvetica-Bold", fontSize=8.5, fillColor=title_color, textAnchor="middle"))


def draw_arrow(d: Drawing, x1, y1, x2, y2, label="", color=SLATE_TEXT, label_dx=0, label_dy=4):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.3))
    # Arrowhead
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 6
    p1x = x2 - size * math.cos(angle - math.pi / 6)
    p1y = y2 - size * math.sin(angle - math.pi / 6)
    p2x = x2 - size * math.cos(angle + math.pi / 6)
    p2y = y2 - size * math.sin(angle + math.pi / 6)
    d.add(Polygon([x2, y2, p1x, p1y, p2x, p2y], fillColor=color, strokeColor=color))
    if label:
        mx, my = (x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy
        d.add(String(mx, my, label, fontName="Helvetica-Bold", fontSize=7, fillColor=color, textAnchor="middle"))


def make_callout(title, points, bg="#F8FAFC", border="#2563EB"):
    styles = get_styles()
    html = f"<b>{title}</b><br/>" + "<br/>".join(f"• {p}" for p in points)
    p = Paragraph(html, styles["Body"])
    t = Table([[p]], colWidths=[515])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
        ("LINELEFT", (0, 0), (0, -1), 3.5, colors.HexColor(border)),
        ("BOX", (0, 0), (-1, -1), 0.6, SLATE_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


# =============================================================================
# PAGE 1: OVERALL SYSTEM ARCHITECTURE
# =============================================================================
def build_architecture_diagram() -> Drawing:
    d = Drawing(515, 360)
    d.add(Rect(0, 0, 515, 360, rx=8, ry=8, fillColor=SLATE_BG, strokeColor=SLATE_BORDER, strokeWidth=0.8))

    # Layer labels on left
    d.add(String(12, 315, "1. USER /", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))
    d.add(String(12, 305, "PRESENTATION", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))

    d.add(String(12, 225, "2. API /", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))
    d.add(String(12, 215, "CONTROLLER", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))

    d.add(String(12, 135, "3. SMART", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))
    d.add(String(12, 125, "ENGINES", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))

    d.add(String(12, 45, "4. DATA", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))
    d.add(String(12, 35, "STORAGE", fontName="Helvetica-Bold", fontSize=7.5, fillColor=SLATE_MUTED))

    # Layer 1: Clients
    draw_box(d, 95, 290, 185, 50, "Web Browser UI (HTML + JS)", "login.html | register.html | index.html", LIGHT_BLUE, BLUE, NAVY)
    draw_box(d, 305, 290, 185, 50, "Desktop GUI (Tkinter)", "app.py (Charts, Budgets, Insights)", LIGHT_TEAL, TEAL, TEAL)

    # Layer 2: FastAPI Server
    draw_box(d, 95, 198, 220, 48, "FastAPI Web Server (web_app.py)", "REST APIs + Cookie Session Auth + Static HTML", LIGHT_PURPLE, PURPLE, PURPLE)

    # Layer 3: Business Logic Engines
    draw_box(d, 95, 108, 125, 48, "Smart Categorizer", "categorizer.py (AI Rules)", LIGHT_GREEN, GREEN, GREEN)
    draw_box(d, 232, 108, 125, 48, "Analytics Engine", "analytics.py (KPIs & Tips)", LIGHT_AMBER, AMBER, AMBER)
    draw_box(d, 370, 108, 125, 48, "Exporters & PDF", "exporter.py + ReportLab", LIGHT_BLUE, BLUE, NAVY)

    # Layer 4: SQLite Database
    draw_box(d, 95, 20, 400, 46, "SQLite Local Database (expense_tracker.db)", "Tables: users | sessions | categories | transactions | budgets | smart_rules", LIGHT_ROSE, ROSE, ROSE)

    # Arrows
    draw_arrow(d, 188, 290, 188, 246, "HTTP / JSON", BLUE, label_dx=34, label_dy=0)
    draw_arrow(d, 398, 290, 398, 156, "Direct Call", TEAL, label_dx=28, label_dy=35)
    draw_arrow(d, 157, 198, 157, 156, "", PURPLE)
    draw_arrow(d, 250, 198, 290, 156, "", PURPLE)
    draw_arrow(d, 157, 108, 157, 66, "SQL", GREEN, label_dx=14)
    draw_arrow(d, 295, 108, 295, 66, "SQL", AMBER, label_dx=14)
    draw_arrow(d, 432, 108, 432, 66, "Read", BLUE, label_dx=16)

    return d


# =============================================================================
# PAGE 2: REGISTER & LOGIN AUTHENTICATION FLOW
# =============================================================================
def build_auth_diagram() -> Drawing:
    d = Drawing(515, 360)
    d.add(Rect(0, 0, 515, 360, rx=8, ry=8, fillColor=SLATE_BG, strokeColor=SLATE_BORDER, strokeWidth=0.8))

    # Top: User opens app
    draw_box(d, 175, 305, 165, 38, "1. User Opens Website", "http://127.0.0.1:8000/", LIGHT_BLUE, BLUE, NAVY)
    draw_box(d, 160, 240, 195, 40, "2. Check 'session_token' Cookie", "Valid session in SQLite 'sessions'?", LIGHT_PURPLE, PURPLE, PURPLE)

    draw_arrow(d, 257, 305, 257, 280)

    # Yes branch (Right)
    draw_box(d, 375, 165, 125, 45, "Open Dashboard (/)", "Load user's own data", LIGHT_GREEN, GREEN, GREEN)
    draw_arrow(d, 355, 260, 437, 210, "YES (Valid)", GREEN, label_dx=18, label_dy=8)

    # No branch (Left)
    draw_box(d, 20, 170, 150, 40, "Redirect to /login", "Shows Login Page", LIGHT_AMBER, AMBER, AMBER)
    draw_arrow(d, 160, 260, 95, 210, "NO / Expired", ROSE, label_dx=-22, label_dy=8)

    # Register & Login paths
    draw_box(d, 20, 95, 150, 45, "New User: /register", "POST /api/register (Name, Email, Pass)", LIGHT_BLUE, BLUE, NAVY)
    draw_box(d, 195, 95, 150, 45, "Existing User: /login", "POST /api/login (Email, Password)", LIGHT_BLUE, BLUE, NAVY)

    draw_arrow(d, 95, 170, 95, 140, "Click Register", BLUE, label_dx=34)
    draw_arrow(d, 150, 170, 240, 140, "Submit", AMBER, label_dx=18)

    # Security & Session creation
    draw_box(d, 95, 18, 250, 46, "PBKDF2-SHA256 Hash + Create Session", "Verify/Store Hash -> Set 7-Day HTTP-Only Cookie", LIGHT_TEAL, TEAL, TEAL)
    draw_arrow(d, 95, 95, 160, 64, "Hash Pass", TEAL, label_dx=-25)
    draw_arrow(d, 270, 95, 240, 64, "Verify Hash", TEAL, label_dx=28)

    # Arrow from Session back to Dashboard
    draw_arrow(d, 345, 41, 437, 165, "Login Success -> /", GREEN, label_dx=36, label_dy=-10)

    return d


# =============================================================================
# PAGE 3: ADD / REMOVE EXPENSE & SMART AUTO-CATEGORIZATION FLOW
# =============================================================================
def build_expense_flow_diagram() -> Drawing:
    d = Drawing(515, 360)
    d.add(Rect(0, 0, 515, 360, rx=8, ry=8, fillColor=SLATE_BG, strokeColor=SLATE_BORDER, strokeWidth=0.8))

    # Left Column: ADD EXPENSE FLOW
    d.add(String(135, 340, "A. ADD EXPENSE & AI AUTO-CATEGORIZATION", fontName="Helvetica-Bold", fontSize=8.5, fillColor=NAVY, textAnchor="middle"))

    draw_box(d, 25, 288, 220, 38, "1. Click '+ Add Expense' & Type Desc", "e.g., 'Zomato Biryani' or 'Uber cab'", LIGHT_BLUE, BLUE, NAVY)
    draw_box(d, 25, 222, 220, 42, "2. SmartCategorizer (categorizer.py)", "Matches Regex Rules -> History -> Fallback", LIGHT_GREEN, GREEN, GREEN)
    draw_box(d, 25, 156, 220, 40, "3. Auto-Selects Category (95% Conf.)", "Badge: 'Auto-detected: Food & Dining'", LIGHT_TEAL, TEAL, TEAL)
    draw_box(d, 25, 90, 220, 40, "4. Click Save -> POST /api/transactions", "Validates amount > 0 & saves with user_id", LIGHT_PURPLE, PURPLE, PURPLE)
    draw_box(d, 25, 22, 220, 42, "5. Live Dashboard Refresh", "Updates KPI Cards, Donut Chart & Budgets", LIGHT_AMBER, AMBER, AMBER)

    draw_arrow(d, 135, 288, 135, 264, "GET /api/predict-category", BLUE, label_dx=55)
    draw_arrow(d, 135, 222, 135, 196, "", GREEN)
    draw_arrow(d, 135, 156, 135, 130, "Enter Amount", TEAL, label_dx=35)
    draw_arrow(d, 135, 90, 135, 64, "SQL INSERT", PURPLE, label_dx=30)

    # Divider
    d.add(Line(265, 15, 265, 348, strokeColor=SLATE_BORDER, strokeWidth=1, strokeDashArray=[4, 3]))

    # Right Column: REMOVE EXPENSE FLOW
    d.add(String(390, 340, "B. REMOVE (DELETE) EXPENSE FLOW", fontName="Helvetica-Bold", fontSize=8.5, fillColor=ROSE, textAnchor="middle"))

    draw_box(d, 285, 288, 210, 38, "1. Click Trash Icon in Table", "Selects specific transaction row (ID)", LIGHT_ROSE, ROSE, ROSE)
    draw_box(d, 285, 222, 210, 40, "2. Confirmation Popup", "'Are you sure you want to remove?'", LIGHT_AMBER, AMBER, AMBER)
    draw_box(d, 285, 156, 210, 40, "3. DELETE /api/transactions/{id}", "Verifies cookie session + user_id ownership", LIGHT_PURPLE, PURPLE, PURPLE)
    draw_box(d, 285, 90, 210, 40, "4. SQLite Atomic Delete", "DELETE FROM transactions WHERE id & user_id", LIGHT_ROSE, ROSE, ROSE)
    draw_box(d, 285, 22, 210, 42, "5. Instant UI Recalculation", "Row disappears; Balance & Charts update", LIGHT_GREEN, GREEN, GREEN)

    draw_arrow(d, 390, 288, 390, 262, "", ROSE)
    draw_arrow(d, 390, 222, 390, 196, "Confirmed", AMBER, label_dx=28)
    draw_arrow(d, 390, 156, 390, 130, "Auth Check", PURPLE, label_dx=30)
    draw_arrow(d, 390, 90, 390, 64, "200 OK", ROSE, label_dx=22)

    return d


# =============================================================================
# PAGE 4: DATABASE ER DIAGRAM & BUDGET ALERT LOGIC
# =============================================================================
def build_db_er_diagram() -> Drawing:
    d = Drawing(515, 250)
    d.add(Rect(0, 0, 515, 250, rx=8, ry=8, fillColor=SLATE_BG, strokeColor=SLATE_BORDER, strokeWidth=0.8))

    # Tables
    draw_box(d, 20, 175, 140, 55, "users", "PK: id | full_name | email | password_hash", LIGHT_BLUE, BLUE, NAVY)
    draw_box(d, 20, 30, 140, 50, "sessions", "PK: token | FK: user_id | expires_at", LIGHT_PURPLE, PURPLE, PURPLE)

    draw_box(d, 195, 175, 145, 55, "transactions", "PK: id | FK: user_id, category_id | amount", LIGHT_ROSE, ROSE, ROSE)
    draw_box(d, 195, 30, 145, 50, "budgets", "PK: id | FK: user_id, category_id | limit", LIGHT_AMBER, AMBER, AMBER)

    draw_box(d, 375, 175, 125, 55, "categories", "PK: id | name | type | icon", LIGHT_GREEN, GREEN, GREEN)
    draw_box(d, 375, 30, 125, 50, "smart_rules", "PK: id | keyword -> category", LIGHT_TEAL, TEAL, TEAL)

    # Relationships
    draw_arrow(d, 90, 175, 90, 80, "1 : N", PURPLE, label_dx=16)
    draw_arrow(d, 160, 202, 195, 202, "1 : N", BLUE, label_dy=7)
    draw_arrow(d, 140, 175, 195, 65, "1 : N", AMBER, label_dx=-10, label_dy=8)
    draw_arrow(d, 375, 202, 340, 202, "1 : N", GREEN, label_dy=7)
    draw_arrow(d, 375, 55, 340, 55, "1 : N", GREEN, label_dy=7)
    draw_arrow(d, 437, 80, 437, 175, "Maps To", TEAL, label_dx=22)

    return d


def build_diagrams_pdf(output_filename: str = None) -> str:
    if not output_filename:
        docs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
        os.makedirs(docs_dir, exist_ok=True)
        output_filename = os.path.join(docs_dir, "Smart_Expense_Tracker_Working_Diagrams.pdf")

    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=50,
        bottomMargin=46
    )

    styles = get_styles()
    story = []

    # --- PAGE 1 ---
    story.append(Paragraph("1. OVERALL SYSTEM ARCHITECTURE (MVC PATTERN)", styles["Title"]))
    story.append(Paragraph("How the Website, Desktop App, Smart Engines, and Database talk to each other.", styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=10))
    story.append(build_architecture_diagram())
    story.append(Spacer(1, 12))
    story.append(make_callout(
        "How to Explain This to Your Teacher (4-Layer Architecture):",
        [
            "<b>Layer 1 (Presentation / View):</b> Users interact either via the <b>Web Browser</b> (HTML/Tailwind/Chart.js) or the <b>Desktop GUI</b> (Python Tkinter).",
            "<b>Layer 2 (Controller / API):</b> <b>FastAPI (web_app.py)</b> handles HTTP requests, validates input using Pydantic, and checks user login sessions.",
            "<b>Layer 3 (Smart Business Logic):</b> <b>categorizer.py</b> predicts categories automatically, <b>analytics.py</b> calculates savings & insights, and <b>ReportLab</b> generates PDFs.",
            "<b>Layer 4 (Data Storage / Model):</b> <b>SQLite (expense_tracker.db)</b> stores all users, sessions, transactions, and budgets locally with 100% privacy."
        ],
        bg="#EFF6FF", border="#2563EB"
    ))
    story.append(PageBreak())

    # --- PAGE 2 ---
    story.append(Paragraph("2. USER REGISTRATION, LOGIN & SESSION FLOW", styles["Title"]))
    story.append(Paragraph("How user accounts, password security, and multi-user data isolation work.", styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=10))
    story.append(build_auth_diagram())
    story.append(Spacer(1, 12))
    story.append(make_callout(
        "How to Explain Authentication to Your Teacher:",
        [
            "<b>Route Protection:</b> When anyone opens <code>/</code>, the server checks for a valid <code>session_token</code> cookie. Without login, they are redirected to <code>/login</code>.",
            "<b>Password Security:</b> Passwords are <b>never stored in plain text</b>. We hash them with a random 16-byte salt using <b>PBKDF2-HMAC-SHA256 (100,000 iterations)</b>.",
            "<b>Persistent Sessions:</b> Upon login or registration, a random token is stored in the SQLite <code>sessions</code> table and sent as an <b>HTTP-only cookie</b> (valid 7 days).",
            "<b>Multi-User Isolation:</b> Every SQL query filters by <code>user_id</code>, so each registered user only sees and modifies their own transactions and budgets."
        ],
        bg="#F0FDFA", border="#0D9488"
    ))
    story.append(PageBreak())

    # --- PAGE 3 ---
    story.append(Paragraph("3. ADD / REMOVE EXPENSE & SMART CATEGORIZATION FLOW", styles["Title"]))
    story.append(Paragraph("Step-by-step live data flow when a user adds or deletes an expense on the website.", styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=10))
    story.append(build_expense_flow_diagram())
    story.append(Spacer(1, 12))
    story.append(make_callout(
        "How to Explain the 'Smart' Part to Your Teacher:",
        [
            "<b>3-Step Prediction Pipeline:</b> As the user types a description (like <i>'Zomato'</i> or <i>'Uber'</i>), JavaScript calls <code>/api/predict-category</code>.",
            "<b>Priority 1 (Keyword Rules):</b> Checks regex word boundaries against 70+ built-in & user-trained rules in <code>smart_rules</code> (95% confidence).",
            "<b>Priority 2 (Historical Learning):</b> If no rule matches, checks the user's past transactions for similar descriptions (80% confidence).",
            "<b>Priority 3 (Heuristic Fallback):</b> Uses fallback keywords (e.g., 'tea', 'cab', 'recharge') or defaults to Miscellaneous."
        ],
        bg="#ECFDF5", border="#059669"
    ))
    story.append(PageBreak())

    # --- PAGE 4 ---
    story.append(Paragraph("4. DATABASE ER DIAGRAM & BUDGET ALERT ENGINE", styles["Title"]))
    story.append(Paragraph("Relational SQLite schema (6 tables) and real-time budget threshold monitoring.", styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=10))
    story.append(build_db_er_diagram())
    story.append(Spacer(1, 12))

    # Budget Alert Threshold Table
    story.append(Paragraph("Budget Threshold & Smart Insights Logic", styles["Section"]))
    alert_data = [
        [
            Paragraph("<b>Budget Usage %</b>", styles["BoxTitle"]),
            Paragraph("<b>Status</b>", styles["BoxTitle"]),
            Paragraph("<b>Visual Color & System Action</b>", styles["BoxTitle"])
        ],
        [
            Paragraph("0% to 79.9%", styles["Body"]),
            Paragraph("<b>Normal (Safe)</b>", styles["Body"]),
            Paragraph("Green progress bar; shows healthy status banner on dashboard.", styles["Body"])
        ],
        [
            Paragraph("80.0% to 100%", styles["Body"]),
            Paragraph("<b>Warning</b>", styles["Body"]),
            Paragraph("Amber/Yellow progress bar; triggers 'Approaching Limit' warning alert.", styles["Body"])
        ],
        [
            Paragraph("Above 100%", styles["Body"]),
            Paragraph("<b>Exceeded (Critical)</b>", styles["Body"]),
            Paragraph("Red progress bar; triggers Critical Overrun Alert with exact excess amount.", styles["Body"])
        ]
    ]
    t = Table(alert_data, colWidths=[110, 115, 290])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BLUE),
        ("GRID", (0, 0), (-1, -1), 0.6, SLATE_BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SLATE_BG]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))
    story.append(make_callout(
        "Quick Viva Summary for Your Teacher:",
        [
            "<b>Why SQLite?</b> Zero-configuration, serverless, ACID-compliant, and keeps financial data 100% private on the user's own device.",
            "<b>Why FastAPI?</b> High-speed async Python backend with automatic Pydantic data validation and clean REST endpoints.",
            "<b>Exports & Reports:</b> Users can export data to CSV/JSON and generate this documentation + 7-page Synopsis PDF directly in Python."
        ],
        bg="#FFFBEB", border="#D97706"
    ))

    doc.build(story, canvasmaker=DiagramCanvas)
    return output_filename


if __name__ == "__main__":
    pdf_path = build_diagrams_pdf()
    print(f"[SUCCESS] Diagrams PDF generated at: {pdf_path}")
