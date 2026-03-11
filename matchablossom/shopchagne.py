import sys, os, sqlite3, re
import os, tempfile
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
    QLineEdit, QScrollArea, QGridLayout, QFrame, QStackedWidget, QFileDialog, QGraphicsDropShadowEffect
)
from PyQt6.QtGui import QPixmap, QFont, QColor, QPainter, QPainterPath, QTextDocument
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtWidgets import QDialog, QTextEdit
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from datetime import datetime
from PyQt6.QtCore import QRectF
from PyQt6.QtWidgets import QSizePolicy
from PyQt6.QtGui import QFontMetrics
import random
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtWidgets import (
    QDialog, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QRubberBand, QScrollArea,
    QComboBox, QTabWidget
)
from PyQt6.QtCore import QRect, QPoint
from PyQt6.QtWidgets import QComboBox, QTabWidget, QDateEdit, QSpinBox
from PyQt6.QtCore import QRect, QPoint, QDate
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import QFileDialog
from PyQt6.QtWidgets import QMenu
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QDialog, QGridLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialogButtonBox, QFileDialog
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QLocale
QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))
from PyQt6.QtCore import QLocale
import calendar, sqlite3
from datetime import date, datetime
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QComboBox, QDateEdit, QFrame, QLabel, QHBoxLayout, QVBoxLayout, QSpinBox, QScrollArea, QWidget, QPushButton
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPageSize 
from PyQt6.QtGui import QTextDocument, QPageSize
import tempfile, webbrowser
from PyQt6.QtCore import QUrl
from PyQt6.QtCore import QTimer
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtCore import QTimer, QMarginsF
from PyQt6.QtCore import QTimer, QMarginsF, QUrl
from PyQt6.QtGui import QPageSize, QPageLayout, QDesktopServices
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtCore import QSizeF
# ===== THEME (Green UI) =====
THEME = {
    "primary": "#0a7b50",
    "primary_hover": "#009d5c",
    "pill_bg": "#eaf7eb",
    "muted": "#8aa099",
    "text": "#0b3d2e",
    "border": "#e0e0e0",
    "card_bg": "#ffffff",
    "chip_on": "#00cc66",
}
STATUS_COLORS = {
    "pending":  ("#b08900", "rgba(255, 223, 128, .30)"),    # เหลืองอ่อน
    "dispatch": ("#0b5ea8", "rgba(102, 178, 255, .25)"),    # น้ำเงิน (เทียบกับ shipped)
    "completed":("#0f7a4f", "rgba(0, 204, 102, .20)"),      # เขียว
    "cancel":   ("#b1063a", "rgba(255, 102, 153, .18)"),
    "paid":     ("#0b7350", "rgba(0, 204, 153, .18)"),
    "shipped":  ("#0b5ea8", "rgba(102, 178, 255, .25)"),
    "done":     ("#0f7a4f", "rgba(0, 204, 102, .20)"),
}
def make_status_pill(text: str) -> QLabel:
    key = (text or "pending").lower()
    # map ให้ตรงคำในภาพ
    if key == "shipped": key = "dispatch"
    if key == "done":    key = "completed"
    fg, bg = STATUS_COLORS.get(key, ("#3a4a42", "rgba(0,0,0,.07)"))
    lab = QLabel(key.capitalize())
    lab.setStyleSheet(f"""
        QLabel {{ padding: 4px 10px; border-radius: 999px; color:{fg}; background:{bg}; font-weight:700; }}
    """)
    return lab

def make_thumb(img_path: str | None, size: int = 48, radius: int = 10) -> QPixmap:
    # ถ้าไม่มีไฟล์ ให้ใช้ Placeholder
    if not img_path or not os.path.exists(img_path):
        base = QPixmap(size, size); base.fill(QColor("#e8efe9"))
        p = QPainter(base); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor("#cfe6d6"))
        p.drawRoundedRect(0, 0, size, size, radius, radius)
        p.setPen(QColor("#0a7b50"))
        f = QFont(); f.setBold(True); f.setPointSize(int(size * 0.36))
        p.setFont(f)
        p.drawText(base.rect(), Qt.AlignmentFlag.AlignCenter, "MB")
        p.end()
        return base

    src = QPixmap(img_path)
    if src.isNull():
        return make_thumb(None, size, radius)

    # ครอบเต็มกรอบ + มุมโค้ง
    src = src.scaled(size, size,
                     Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                     Qt.TransformationMode.SmoothTransformation)
    rounded = QPixmap(size, size); rounded.fill(Qt.GlobalColor.transparent)
    p = QPainter(rounded); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath(); path.addRoundedRect(0, 0, size, size, radius, radius)
    p.setClipPath(path); p.drawPixmap(0, 0, src); p.end()
    return rounded
def gen_receipt_no() -> str:
    # รูปแบบ: MB-YYYYMMDD-สุ่ม4หลัก
    return f"MB-{datetime.now():%Y%m%d}-{random.randint(1000,9999)}"

def now_human() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def fmt_thb(x) -> str:
    try:
        return f"฿{float(x):,.2f}"
    except Exception:
        return "฿0.00"

def add_vat(amount: float) -> float:
    """คืนค่า amount ที่บวก VAT แล้ว"""
    try:
        return round(float(amount) * (1.0 + VAT_RATE), 2)
    except Exception:
        return 0.0

def calc_totals_incl_vat(order_id: int):
    """
    คำนวณยอดรวมของออเดอร์ (ก่อน VAT, VAT, และรวม VAT)
    ใช้ order_items: qty, price
    """
    import sqlite3
    sub_ex = 0.0
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("SELECT COALESCE(qty,0), COALESCE(price,0) FROM order_items WHERE order_id=?", (order_id,))
    for qty, price in c.fetchall():
        sub_ex += float(qty) * float(price)
    conn.close()
    vat = round(sub_ex * VAT_RATE, 2)
    grand = round(sub_ex + vat, 2)
    return sub_ex, vat, grand


DB_NAME = "matcha.db"
# ===== RECEIPT CONFIG =====
RECEIPT_WIDTH_PX = 360          # ความกว้างสลิป (px) ทั้ง HTML และภาพพรีวิว
RECEIPT_MIN_HEIGHT_PX = 600     # ความสูงขั้นต่ำ (px) ถ้าเนื้อหาสั้น จะดันให้ยาวอย่างน้อยเท่านี้
RECEIPT_EXTRA_BOTTOM_PX = 0     # เผื่อเพิ่มช่องว่างท้ายสลิป (px) ถ้าอยากให้ “ยาวขึ้น” เฉย ๆ
VAT_RATE = 0.07  # 7% VAT
# ===== PAYMENT CONFIG (PromptPay แบบคงที่) =====
# ===== PAYMENT CONFIG (PromptPay แบบคงที่) =====
PROMPTPAY_ID = "0625658927"   # เบอร์/พร้อมเพย์ ของร้าน (ตัวอย่าง)
PROMPTPAY_QR_PATH = r"C:\Users\ADMINS\Desktop\python\project\assets\prompay.jpg"

# ===== PATH พื้นหลัง/โลโก้/ไอคอน =====
BG_WELCOME_A = r"C:\Users\ADMINS\Desktop\python\project\assets\assetsbg.png"   # หน้าตระกูล Login/Register
BG_WELCOME_B = r"C:\Users\ADMINS\Desktop\python\project\assets\bgmenu.png"     # Landing/Shop
BG_FORM      = r"C:\Users\ADMINS\Desktop\python\project\assets\register2.png"
LOGO_A       = r"C:\Users\ADMINS\Desktop\python\project\assets\assetslogo.png"
LOGO_B       = r"C:\Users\ADMINS\Desktop\python\project\assets\iconlogo.png"
CONTACT_BG = r"C:\Users\ADMINS\Desktop\python\project\assets\add.png"

def pick_logo():
    if os.path.exists(LOGO_B): return LOGO_B
    return LOGO_A

LOGO = pick_logo()

ICONS = [
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon1.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon2.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon3.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon4.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon5.png"
]

ICON_ALL   = r"C:\Users\ADMINS\Desktop\python\project\assets\iconall.png"
ICON_TOOL  = r"C:\Users\ADMINS\Desktop\python\project\assets\icontool.png"
ICON_SWEET = r"C:\Users\ADMINS\Desktop\python\project\assets\iconsweet.png"

BAR_H = 50# ความสูงของแท็บ
def make_topbar(owner, on_home, on_shop, on_contact, on_search):
    """สร้างแถบ topbar ขนาดเท่ากันทุกหน้า"""
    topBar = QFrame()
    topBar.setStyleSheet("QFrame{background:rgba(255,255,255,0.85);border-radius:20px;}")
    topBar.setFixedHeight(BAR_H)
    tb = QHBoxLayout(topBar)
    tb.setContentsMargins(12, 0, 12, 0)
    tb.setSpacing(12)

    # โลโก้
    logoPill = QFrame()
    logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:20px;}")
    lp = QHBoxLayout(logoPill)
    lp.setContentsMargins(10, 10, 10, 10)
    icon = QLabel()
    icon.setPixmap(QPixmap(LOGO).scaled(36, 36, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    brand = QLabel("matcha\nblossom")
    brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:14px;")
    lp.addWidget(icon)
    lp.addSpacing(6)
    lp.addWidget(brand)
    tb.addWidget(logoPill, 0)

    # เมนู
    navPill = QFrame()
    navPill.setStyleSheet("QFrame{background:#ffffff;border-radius:20px;}")
    navPill.setFixedHeight(BAR_H)
    nv = QHBoxLayout(navPill)
    nv.setContentsMargins(30, 0, 30, 0)
    nv.setSpacing(96)

    def nav_btn(title, cb=None):
        b = QPushButton(title)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setFixedHeight(45)
        b.setStyleSheet("""
            QPushButton{
                background:transparent;
                border:none;
                font-weight:700;
                color:#0a2b1d;
                font-size:18px;
                padding:6px 16px;
            }
            QPushButton:hover{color:#007a46;}
        """)
        if cb: b.clicked.connect(cb)
        return b

    nv.addWidget(nav_btn("หน้าแรก", on_home))
    nv.addWidget(nav_btn("สินค้า", on_shop))
    nv.addWidget(nav_btn("ติดต่อ", on_contact))
    tb.addWidget(navPill, 0)
    tb.addStretch()

    # ช่องค้นหา
    searchPill = QFrame()
    searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:20px;}")
    searchPill.setFixedSize(380, BAR_H)
    sv = QHBoxLayout(searchPill)
    sv.setContentsMargins(12, 0, 12, 0)
    search_box = QLineEdit()
    search_box.setPlaceholderText("ค้นหา")
    search_box.setStyleSheet("QLineEdit{border:none;font-size:16px;}")
    btnSearch = QPushButton("🔍")
    btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
    btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
    btnSearch.clicked.connect(lambda: on_search(search_box.text().strip()))
    sv.addWidget(search_box)
    sv.addWidget(btnSearch)
    tb.addWidget(searchPill, 0)

    # ตะกร้า
    cart_badge = CartBadge(parent=owner)
    cart_badge.btn.setFixedHeight(BAR_H - 6)
    tb.addWidget(cart_badge)

    # ผู้ใช้
    user_badge = UserBadge(owner)
    tb.addWidget(user_badge)

    return topBar, search_box, cart_badge, user_badge

# -------- MARGIN / SPACING CONFIG --------
LOGO_ICON_MARGIN = 50
ICON_TITLE_MARGIN = 30
TITLE_FIELD_MARGIN = 30
BOTTOM_STRETCH = 2

# ===== สินค้าตัวอย่างเพื่อ seed DB =====
NEW_PRODUCTS = [
    ("Matcha Blossom Gold (Ceremonial 50g)", 315,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Gold.png", "drink",
     "สีเขียวทองละมุน กลิ่นหอมอ่อนนุ่ม รสนุ่มลึก | เหมาะ: ชงร้อนแบบพิธีชา"),

    ("Uji Ceremonial Matcha Premium (50g)", 290,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Uji Ceremonial Matcha Premium.png", "drink",
     "คัดใบอ่อนจาก Uji หอมหวานธรรมชาติ | เหมาะ: ชงร้อน/ดื่มตรง"),

    ("Okumidori Matcha Supreme (50g)", 260,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Okumidori Matcha Supreme.png", "drink",
     "พันธุ์เดี่ยวเข้มข้น ครีมมี่ ไม่ขม | เหมาะ: ดื่มตรง/ชาเย็น"),

    ("Matcha Blossom Pure Ritual (50g)", 240,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Pure Ritual.png", "drink",
     "เขียวเข้มสด กลมกล่อมแบบญี่ปุ่นแท้ | เหมาะ: ชงร้อนดั้งเดิม"),

    ("Matcha Blossom Café Blend (50g)", 210,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Café Blend.png", "drink",
     "เข้ม หอมละมุน คาเฟ่สไตล์ญี่ปุ่น | เหมาะ: ลาเต้/เฟรปเป้"),

    ("Matcha Everyday Blend (50g)", 200,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Everyday Blend.png", "drink",
     "รสนุ่ม สีสด ดื่มง่ายทุกวัน | เหมาะ: มัทฉะลาเต้/เย็น"),

    ("Matcha Sweet Green (50g)", 180,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Sweet Green.png", "drink",
     "สีพาสเทลหวานละมุน ดื่มง่าย | เหมาะ: เครื่องดื่มเย็น"),

    ("Hojicha Latte Powder (50g)", 160,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Hojicha Latte Powder.png", "drink",
     "ชาเขียวคั่วหอม นุ่ม ไม่ขม | เหมาะ: ลาเต้ร้อน/เย็น"),

    ("Matcha Blossom Culinary (50g)", 140,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Culinary.png", "drink",
     "เข้มข้น เหมาะงานเบเกอรี่/ไอศกรีม | เหมาะ: ขนม/ไอศกรีม"),

    ("Matcha Cooking Blend (50g)", 135,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Cooking Blend.png", "drink",
     "เข้มดี ราคาคุ้ม สีเขียวสด | เหมาะ: เค้ก/คุกกี้"),

    ("Matcha Mix for Smoothie (50g)", 125,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Mix for Smoothie.png", "drink",
     "ผงมัทฉะสดสำหรับเมนูปั่น | เหมาะ: โยเกิร์ต/สมูทตี้"),

    ("Matcha Dessert Mix (50g)", 115,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Dessert Mix.png", "drink",
     "สีพิสตาชิโออ่อน | เหมาะ: เค้ก/ครีม/มูส"),

    ("Matcha Almond Cookie (100g)", 80,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Almond Cookie.png", "dessert",
     "คุกกี้ชาเขียวผสมอัลมอนด์อบกรอบ หอมเนยชา "),

    ("Matcha White Chocolate Cookie ", 90,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha White Chocolate Cookie.png", "dessert",
     "มัทฉะผสมไวท์ช็อก หวานละมุน หอมชา&ครีม "),

    ("Matcha Butter Shortbread", 85,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Butter Shortbread.png", "dessert",
     "คุกกี้เนยเนื้อละลาย กลิ่นมัทฉะแท้ "),

    ("Matcha Biscotti", 75,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Biscotti.png", "dessert",
     "บิสคอตตี้ชาเขียวผสมอัลมอนด์ กรอบทนนาน"),

    ("Matcha Brownie Bar ", 80,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Brownie Bar.png", "dessert",
     "บราวนี่ชาเขียวเข้ม เนื้อแน่น "),

    ("Matcha White Fudge Bar (ชุด)", 85,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha White Fudge Bar.png", "dessert",
     "บราวนี่หนึบชาเขียวไวท์ช็อก หอมครีม "),

    ("Matcha Granola Bar ", 70,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Granola Bar.png", "dessert",
     "แท่งธัญพืชชาเขียว หวานน้อยเพื่อสุขภาพ"),

    ("Matcha White Chocolate Bar (Premium)", 99,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Kit Bar.png", "dessert",
     "บาร์มัทฉะเคลือบไวท์ช็อกโกแลต พรีเมียม "),

    ("Matcha Warabi Mochi (Original)", 70,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Warabi Mochi.png", "dessert",
     "วาราบิโมจิชาเขียวเคลือบผงมัทฉะเข้ม + Kuromitsu"),

    ("Warabi Mochi  Brown Sugar Syrup", 80,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Warabi Mochi with Brown Sugar Syrup.png", "dessert",
     "วาราบิโมจิชาเขียวราดน้ำผึ้งดำญี่ปุ่น  + ซองน้ำเชื่อม"),

    ("Nama Matcha Chocolate ", 115,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Nama Matcha Chocolate.png", "dessert",
     "ช็อกโกแลตสดมัทฉะเกรดพิธีชง เนื้อนุ่มละลายในปาก "),

    ("Chasen (ไม้ตีฟองชาไผ่แท้)", 225,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chasen (ไม้ตีฟองชาไผ่แท้).png", "tool",
     "Handcrafted bamboo whisk "),

    ("Chashaku (ช้อนตักมัทฉะไม้ไผ่)", 110,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chashaku (ช้อนตักมัทฉะไม้ไผ่).png", "tool",
     "Handcrafted bamboo"),

    ("Chawan (ถ้วยชงมัทฉะเซรามิก)", 350,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chawan.png", "tool",
     "ถ้วยเซรามิก Handmade "),

    ("Matcha Blossom Signature Set", 620,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Signature Set.png", "tool",
     "Chasen + Chashaku + Mini Matcha Tin 30g  "),

    ("Matcha Blossom Artisan Set", 1070,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Artisan Set.png", "tool",
     "Chawan + Chasen + Chashaku + Premium Matcha Tin 50g (Uji)"),

    ("Matcha Blossom Master Set ", 2250,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Master Set.png", "tool",
     "Chawan (Handmade JP) + Chasen + Chashaku+ Sifter + Matcha Tin 50g Uji "),
]

# ===== Grade rules (match ชื่อ → เกรด) =====
GRADE_RULES = [
    # Ceremonial
    (r"\b(Blossom Gold|Uji.*Ceremonial|Okumidori.*Supreme|Pure Ritual)\b", "Ceremonial Grade", "เกรดพิธีชง"),
    # Latte (ดื่มกับนม/ทุกวัน)
    (r"\b(Café Blend|Everyday Blend|Sweet Green|Hojicha Latte)\b", "Latte Grade", "ลาเต้/ดื่มประจำวัน"),
    # Culinary (ทำขนม/อาหาร)
    (r"\b(Culinary|Cooking Blend|Smoothie|Dessert Mix)\b", "Culinary Grade", "เบเกอรี่/อาหาร"),
]

def infer_grade_from_name(name: str) -> tuple[str, str] | None:
    """คืนค่า (en, th) ของเกรด ถ้าระบุได้จากชื่อสินค้า มิฉะนั้น None"""
    if not name:
        return None
    for pattern, en, th in GRADE_RULES:
        if re.search(pattern, name, flags=re.IGNORECASE):
            return en, th
    return None

# ========== Database ==========
def init_db(reset: bool = False, products: list[tuple] | None = None):
    conn = sqlite3.connect(DB_NAME)
    try:
        c = conn.cursor()

        # ---------- สร้างตารางหลัก ----------
        # users
        c.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            image TEXT
        )
        """)

        # products
        c.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            image_path TEXT,
            category TEXT,
            detail TEXT
        )
        """)

        # orders (หัวบิล)
        c.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_no TEXT UNIQUE,
            created_at TEXT,
            customer_name TEXT,
            customer_email TEXT,
            total REAL,
            vat REAL,
            subtotal REAL,
            address_full TEXT,
            phone TEXT,
            province TEXT,
            postcode TEXT,
            note TEXT,
            pay_method TEXT,
            promptpay_id TEXT,
            slip_path TEXT,
            status TEXT
        )
        """)

        # order_items (รายการ)
        c.execute("""
        CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            name TEXT,
            price REAL,
            qty INTEGER,
            subtotal REAL,
            FOREIGN KEY(order_id) REFERENCES orders(id)
        )
        """)

        # ---------- Index ช่วยค้นหา ----------
        c.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_products_cat  ON products(category)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_orders_receipt ON orders(receipt_no)")

        conn.commit()

        # ---------- Reset/Seed ----------
        if reset:
            c.execute("DELETE FROM products")
            if products:
                c.executemany(
                    "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)",
                    products
                )
            conn.commit()
        else:
            # seed ครั้งแรกถ้าตารางว่าง
            c.execute("SELECT COUNT(*) FROM products")
            if c.fetchone()[0] == 0 and products:
                c.executemany(
                    "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)",
                    products
                )
                conn.commit()

        # ---------- Migration แบบปลอดภัย ----------
        # (กรณี DB เก่าที่เคยใช้ category = ceremonial/latte/culinary)
        try:
            c.execute("UPDATE products SET category='drink' WHERE category IN ('ceremonial','latte','culinary')")
            conn.commit()
        except Exception:
            pass

        # Normalize detail -> แสดง "เกรด:" สำหรับหมวด drink ถ้ายังไม่ได้แปลง
        try:
            c.execute("SELECT id, name, COALESCE(detail,''), COALESCE(category,'') FROM products WHERE category='drink'")
            rows = c.fetchall()
            changed = 0
            for pid, name, old_detail, cat in rows:
                if not old_detail.strip().startswith("เกรด:"):
                    g = infer_grade_from_name(name)
                    if g:
                        en, th = g
                        new_detail = f"เกรด: {en} ({th})"
                        c.execute("UPDATE products SET detail=? WHERE id=?", (new_detail, pid))
                        changed += 1
            if changed:
                conn.commit()
        except Exception:
            pass
                    # ----- Migration: add role column to users (default 'user') -----
        try:
            c.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
            conn.commit()
        except Exception:
            pass  # มีคอลัมน์แล้ว
                # ----- Migration: add stock column to products -----
        try:
            c.execute("ALTER TABLE products ADD COLUMN stock INTEGER DEFAULT 0")
            conn.commit()
        except Exception:
            pass  # มีแล้ว

        # ตั้งค่าเริ่มต้นให้มีสต็อก ถ้าค่าว่าง/NULL (จะไม่ทับของเดิม)
        try:
            c.execute("UPDATE products SET stock=50 WHERE stock IS NULL OR stock<0")
            conn.commit()
        except Exception:
            pass

    finally:
        conn.close()

def labeled_field(title: str, field_widget: QWidget) -> QWidget:
        """คืน QWidget ที่มีหัวข้อเล็กๆ อยู่เหนือช่องกรอก"""
        w = QWidget()
        v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(6)
        lab = QLabel(title)
        lab.setStyleSheet("color:#1b3b2b;font-size:12px;font-weight:700;margin-left:4px;")
        v.addWidget(lab)
        v.addWidget(field_widget)
        return w

class UserBadge(QWidget):
    """แสดงรูปโปรไฟล์กลม + ชื่อผู้ใช้ (คลิกเพื่อเปิดโปรไฟล์)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._on_click = None
        self.setObjectName("UserBadge")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(8)

        self.avatar = QLabel()
        self.avatar.setFixedSize(36, 36)
        self.avatar.setStyleSheet("border-radius:18px; background:#e8f5ea; color:#0a2b1d;")
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar.setText("🙂")
        lay.addWidget(self.avatar)

        self.name_lbl = QLabel("ผู้ใช้")
        self.name_lbl.setStyleSheet("font-weight:600;color:#0a2b1d;")
        lay.addWidget(self.name_lbl)

        self.setStyleSheet("QWidget#UserBadge { background:#e8f5ea; border-radius:20px; }")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_on_click(self, cb):
        self._on_click = cb

    def mousePressEvent(self, e):
        if self._on_click:
            self._on_click()
        return super().mousePressEvent(e)

    def _circle_pixmap(self, path: str, size: int = 36) -> QPixmap | None:
        if not path or not os.path.exists(path):
            return None
        pm = QPixmap(path)
        if pm.isNull():
            return None
        pm = pm.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                       Qt.TransformationMode.SmoothTransformation)
        result = QPixmap(size, size)
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath(); clip.addEllipse(0, 0, size, size)
        painter.setClipPath(clip); painter.drawPixmap(0, 0, pm); painter.end()
        return result

    def set_user(self, user: dict | None):
        if not user:
            self.name_lbl.setText("ผู้ใช้")
            self.avatar.setPixmap(QPixmap()); self.avatar.setText("🙂")
            return
        self.name_lbl.setText(user.get("name") or "ผู้ใช้")
        pix = self._circle_pixmap(user.get("image", ""))
        if pix:
            self.avatar.setText(""); self.avatar.setPixmap(pix)
        else:
            self.avatar.setPixmap(QPixmap()); self.avatar.setText("🙂")

class WelcomePage(QWidget):
    def __init__(self, parent: QStackedWidget):
        super().__init__()
        self.parent = parent
        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        self.btn = QPushButton("Let's Shop", self)
        self.btn.setFixedSize(300, 60)
        self.btn.setFont(QFont("Comic Sans MS", 20, QFont.Weight.Bold))
        self.btn.setStyleSheet("""
            QPushButton { background-color: #D9D9D9; border-radius: 30px; }
            QPushButton:hover { background-color: #8cde88; }
        """)
        self.btn.clicked.connect(self.go_login)

    def resizeEvent(self, e):
        bg_src = BG_WELCOME_A if os.path.exists(BG_WELCOME_A) else BG_WELCOME_B
        self.bg.setPixmap(QPixmap(bg_src).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())
        bw, bh = self.btn.width(), self.btn.height()
        x = (self.width() - bw) // 2
        y = self.height() - bh - 80
        self.btn.setGeometry(x, y, bw, bh)
        super().resizeEvent(e)

    def go_login(self):
        self.parent.setCurrentWidget(self.parent.login_page)
    


class LoginPage(QWidget):
    def __init__(self, parent: QStackedWidget):
        super().__init__()
        self.parent = parent
        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        self.form_widget = QWidget(self); self.form_widget.setFixedSize(700, 750)
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40); shadow.setXOffset(5); shadow.setYOffset(5)
        shadow.setColor(QColor(100, 200, 150, 160))
        self.form_widget.setGraphicsEffect(shadow)

        form_layout = QVBoxLayout(self.form_widget)
        form_layout.setContentsMargins(40, 20, 40, 20)
       

        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        form_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        form_layout.addSpacing(30)   # ⬇️ เพิ่มช่องว่างหลังโลโก้ให้ “Sign In” ลงมา


        form_layout.addSpacing(20)   # ก่อนปุ่ม Sign In เพื่อให้ฟอร์มดูโปร่งขึ้น
        form_layout.addSpacing(ICON_TITLE_MARGIN)
        title = QLabel("Sign In")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(title)

        form_layout.addSpacing(TITLE_FIELD_MARGIN)
        self.username_or_email = QLineEdit()
        self.username_or_email.setPlaceholderText("Enter your email or username")
        self.username_or_email.setFixedSize(400, 50)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedSize(400, 50)

        field_style = """
            QLineEdit { border: 1px solid gray; border-radius: 25px; padding-left: 15px; font-size: 14px; }
        """
        self.username_or_email.setStyleSheet(field_style)
        self.password.setStyleSheet(field_style)

        form_layout.addWidget(labeled_field("Email or Username", self.username_or_email),
                      alignment=Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(labeled_field("Password", self.password),
                            alignment=Qt.AlignmentFlag.AlignHCenter)



        login_btn = QPushButton("Sign In")
        login_btn.setFixedSize(400, 50)
        login_btn.setStyleSheet("""
            QPushButton { background-color: #00cc66; color: white; font-size: 16px; border-radius: 25px; font-weight: bold; }
            QPushButton:hover { background-color: #00994d; }
        """)
        login_btn.clicked.connect(self.check_login)
        form_layout.addWidget(login_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        
        register_link = QPushButton("Don’t have an account? Create one")
        register_link.setStyleSheet("color: blue; background: none; border: none; text-decoration: underline;")
        register_link.clicked.connect(lambda: self.parent.setCurrentWidget(self.parent.register_page))
        form_layout.addWidget(register_link, alignment=Qt.AlignmentFlag.AlignHCenter)

        form_layout.addStretch(BOTTOM_STRETCH)
        form_layout.addSpacing(LOGO_ICON_MARGIN)
        icon_row = QHBoxLayout()
        for path in ICONS:
            icon = QLabel()
            pm = QPixmap(path)
            if pm.isNull():
                icon.setText("icon")
                icon.setStyleSheet("color:#888;")
            else:
                icon.setPixmap(pm.scaled(90, 90, Qt.AspectRatioMode.KeepAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation))
            icon_row.addWidget(icon, alignment=Qt.AlignmentFlag.AlignCenter)
        form_layout.addLayout(icon_row)
        form_layout.addSpacing(80)  
    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_FORM if os.path.exists(BG_FORM) else BG_WELCOME_A).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())

        w, h = self.form_widget.width(), self.form_widget.height()
        x = self.width() - w - 60
        y = (self.height() - h) // 2
        self.form_widget.setGeometry(x, y, w, h)
        super().resizeEvent(e)

    def check_login(self):
        u = self.username_or_email.text().strip()
        p = self.password.text().strip()

        if not u or not p:
            QMessageBox.warning(self, "Error", "Please fill in all fields")
            return

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""
            SELECT id, username, email, password, image, COALESCE(role,'user')
            FROM users
            WHERE (username=? OR email=?) AND password=?
        """, (u, u, p))
        user = c.fetchone()
        conn.close()

        if user:
            QMessageBox.information(self, "Success", f"Welcome {user[1]}")
            self.parent.set_user(user)  # ← ส่ง tuple ที่มี role ไปเลย
            self.parent.setCurrentWidget(self.parent.menu_landing_page)
        else:
            QMessageBox.warning(self, "Error", "Invalid username/email or password")

class RegisterPage(QWidget):
    def __init__(self, parent: QStackedWidget):
        super().__init__()
        self.parent = parent
        self.selected_image = None
        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        self.form_widget = QWidget(self); self.form_widget.setFixedSize(700, 750)
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40); shadow.setXOffset(5); shadow.setYOffset(5)
        shadow.setColor(QColor(100, 200, 150, 160))
        self.form_widget.setGraphicsEffect(shadow)

        form_layout = QVBoxLayout(self.form_widget)
        form_layout.setContentsMargins(40, 20, 40, 20)

        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        form_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Create Account")
        title.setFont(QFont("Cormorant Garamond", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(title)

        # ---------- สร้างช่องกรอกก่อน ----------
        # พรีวิวโปรไฟล์ (เล็กลง เป็นวงกลม เส้นทึบ)
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(96, 96)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("""
            QLabel{
                border:2px solid #9fc7b0;
                border-radius:48px;
                background:#f3f7f4;
                color:#5b6d63;
                font-size:11pt;
            }
        """)
        self.image_preview.setText("Upload\nImage")
        form_layout.addWidget(
            labeled_field("Upload Profile Image", self.image_preview),
            alignment=Qt.AlignmentFlag.AlignHCenter   # <<< จัดกลางแนวนอน
        )
        self.image_preview.mousePressEvent = lambda e: self.upload_image()



        field_style = "QLineEdit { border: 1px solid gray; border-radius: 25px; padding-left: 15px; font-size: 14px; }"

        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter your full name (A-Z only)")
        self.username.setFixedSize(400, 50)
        self.username.setStyleSheet(field_style)

        self.email = QLineEdit()
        self.email.setPlaceholderText("Enter your email")
        self.email.setFixedSize(400, 50)
        self.email.setStyleSheet(field_style)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter password (min. 8 characters)")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedSize(400, 50)
        self.password.setStyleSheet(field_style)

        self.confirm = QLineEdit()
        self.confirm.setPlaceholderText("Confirm your password")
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setFixedSize(400, 50)
        self.confirm.setStyleSheet(field_style)

        # ---------- ใส่ลงฟอร์มแบบมีหัวข้อ (ครั้งเดียว ไม่ซ้ำ) ----------
        form_layout.addWidget(labeled_field("Full name (A–Z only)", self.username),
                              alignment=Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(labeled_field("Email", self.email),
                              alignment=Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(labeled_field("Password (min. 8)", self.password),
                              alignment=Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(labeled_field("Confirm password", self.confirm),
                              alignment=Qt.AlignmentFlag.AlignHCenter)

        # ---------- อัปโหลดรูป ----------
       
        # ---------- ปุ่มสมัคร ----------
        reg_btn = QPushButton("Create Account")
        reg_btn.setFixedSize(400, 50)
        reg_btn.setStyleSheet("""
            QPushButton { background-color: #00cc66; color: white; font-size: 16px; border-radius: 25px; font-weight: bold; }
            QPushButton:hover { background-color: #00994d; }
        """)
        reg_btn.clicked.connect(self.register_user)
        form_layout.addWidget(reg_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        login_link = QPushButton("Already have an account? Sign In")
        login_link.setStyleSheet("color: blue; background: none; border: none; text-decoration: underline;")
        login_link.clicked.connect(lambda: self.parent.setCurrentWidget(self.parent.login_page))
        form_layout.addWidget(login_link, alignment=Qt.AlignmentFlag.AlignHCenter)


    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_FORM if os.path.exists(BG_FORM) else BG_WELCOME_A).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())

        w, h = self.form_widget.width(), self.form_widget.height()
        x = self.width() - w - 60
        y = (self.height() - h) // 2
        self.form_widget.setGeometry(x, y, w, h)
        super().resizeEvent(e)

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if not file_path:
            return

        orig = QPixmap(file_path)
        if orig.isNull():
            QMessageBox.warning(self, "รูปภาพไม่ถูกต้อง", "ไม่สามารถเปิดไฟล์รูปนี้ได้")
            return

        # เปิด dialog ให้ครอบ
        dlg = ImageCropDialog(orig, self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        cropped = dlg.cropped_pixmap()

        # แสดงพรีวิวเป็นวงกลม 140x140
        # ใช้ขนาดตามกรอบพรีวิวจริง
        S = min(self.image_preview.width(), self.image_preview.height())
        pm = cropped.scaled(S, S, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                            Qt.TransformationMode.SmoothTransformation)

        result = QPixmap(S, S)
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath(); path.addEllipse(0, 0, S, S)
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, pm)
        painter.end()
        self.image_preview.setPixmap(result)


        # เก็บ path ต้นฉบับไว้ และถ้าต้องการเก็บรูปที่ครอบ ให้บันทึกเป็นไฟล์ชั่วคราว
        # (ตัวอย่าง: เซฟข้าง DB ชื่อเดียวกันเติม _crop.png)
        cropped_path = os.path.splitext(file_path)[0] + "_crop.png"
        cropped.save(cropped_path, "PNG")
        self.selected_image = cropped_path


    def _valid_username_en(self, name: str) -> bool:
        """ อนุญาตเฉพาะ A–Z, a–z, ช่องว่าง, -, . และยาว 2–50 """
        return bool(re.fullmatch(r"[A-Za-z][A-Za-z .-]{1,49}", name))

    def _valid_password_strong(self, p: str) -> tuple[bool, str]:
        if len(p) < 8:
            return False, "รหัสผ่านต้องยาวอย่างน้อย 8 ตัวอักษร"
        if not re.search(r"[A-Z]", p):
            return False, "ต้องมีตัวอักษรภาษาอังกฤษพิมพ์ใหญ่ อย่างน้อย 1 ตัว (A–Z)"
        if not re.search(r"[a-z]", p):
            return False, "ต้องมีตัวอักษรภาษาอังกฤษพิมพ์เล็ก อย่างน้อย 1 ตัว (a–z)"
        if not re.search(r"\d", p):
            return False, "ต้องมีตัวเลข อย่างน้อย 1 ตัว (0–9)"
        return True, ""

    def register_user(self):
        u = self.username.text().strip()
        e = self.email.text().strip()
        p = self.password.text().strip()
        cp = self.confirm.text().strip()
        img = self.selected_image if self.selected_image else ""

        if not u or not e or not p or not cp:
            QMessageBox.warning(self, "Error", "กรุณากรอกข้อมูลให้ครบ")
            return
        if not self._valid_username_en(u):
            QMessageBox.warning(self, "Error",
                "ชื่อผู้ใช้ต้องเป็นภาษาอังกฤษเท่านั้น (A–Z, a–z, เว้นวรรค, จุด, ขีดกลาง) และยาว 2–50 ตัวอักษร")
            return
        if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", e):
            QMessageBox.warning(self, "Error", "อีเมลไม่ถูกต้อง")
            return

        ok, msg = self._valid_password_strong(p)
        if not ok:
            QMessageBox.warning(self, "Error", msg)
            return
        if p != cp:
            QMessageBox.warning(self, "Error", "ยืนยันรหัสผ่านไม่ตรงกัน")
            return

        try:
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("INSERT INTO users(username, email, password, image) VALUES (?, ?, ?, ?)", (u, e, p, img))
            conn.commit()
            QMessageBox.information(self, "Success", "Account created successfully!")
            self.parent.setCurrentWidget(self.parent.login_page)
        except Exception as ex:
            QMessageBox.critical(self, "Database Error", str(ex))
        finally:
            conn.close()

class ImageCropDialog(QDialog):
        """เปิดรูปให้ครอบสี่เหลี่ยมด้วยเมาส์ แล้วคืน QPixmap ที่ถูกครอบ"""
        def __init__(self, pixmap: QPixmap, parent=None):
            super().__init__(parent)
            self.setWindowTitle("ครอบรูป")
            self._orig = pixmap
            self._start = QPoint()
            self._rubber = None

            v = QVBoxLayout(self)
            self.view = QLabel()
            self.view.setPixmap(self._orig)
            self.view.setAlignment(Qt.AlignmentFlag.AlignCenter)

            # ให้เลื่อนรูปได้ถ้าใหญ่
            sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.Shape.NoFrame)
            sc.setWidget(self.view)
            v.addWidget(sc)

            row = QHBoxLayout()
            self.btn_cancel = QPushButton("ยกเลิก")
            self.btn_ok = QPushButton("ใช้รูปนี้")
            self.btn_ok.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:8px;padding:6px 10px;font-weight:700;}")
            row.addStretch(); row.addWidget(self.btn_cancel); row.addWidget(self.btn_ok)
            v.addLayout(row)

            self.btn_cancel.clicked.connect(self.reject)
            self.btn_ok.clicked.connect(self.accept)

            # ติดตั้ง event ที่ label เพื่อใช้ rubber band
            self.view.mousePressEvent = self._mouse_press
            self.view.mouseMoveEvent  = self._mouse_move
            self.view.mouseReleaseEvent = self._mouse_release
            self._crop_rect = QRect()

        def _mouse_press(self, e):
            self._start = e.pos()
            if self._rubber:
                self._rubber.hide()
            self._rubber = QRubberBand(QRubberBand.Shape.Rectangle, self.view)
            self._rubber.setGeometry(QRect(self._start, QSize()))
            self._rubber.show()

        def _mouse_move(self, e):
            if self._rubber:
                rect = QRect(self._start, e.pos()).normalized()
                self._rubber.setGeometry(rect)

        def _mouse_release(self, e):
            if self._rubber:
                self._crop_rect = self._rubber.geometry()

        def cropped_pixmap(self) -> QPixmap:
            """คืน QPixmap ที่ถูกครอบ (mapping จากตำแหน่งบน label -> ต้นฉบับ)"""
            if self._crop_rect.isNull():
                return self._orig

            # คำนวณสเกลระหว่าง pixmap ที่แสดงบน label กับขนาดจริง
            shown = self.view.pixmap()
            if shown is None or shown.isNull():
                return self._orig

            disp_w = shown.width()
            disp_h = shown.height()

            # label อาจยืด/หดรูปให้เท่ากับ self._orig (เราใส่แบบไม่ scale), ง่ายสุดใช้ขนาดจริง
            # ถ้า label ไป scale รูป: ให้ใช้ factor จาก self._orig.size()/shown.size()
            if (disp_w, disp_h) != (self._orig.width(), self._orig.height()):
                sx = self._orig.width() / disp_w
                sy = self._orig.height() / disp_h
            else:
                sx = sy = 1.0

            rx = int(self._crop_rect.x() * sx)
            ry = int(self._crop_rect.y() * sy)
            rw = int(self._crop_rect.width() * sx)
            rh = int(self._crop_rect.height() * sy)

            src = QRect(rx, ry, rw, rh).intersected(self._orig.rect())
            if src.isNull():
                return self._orig
            return self._orig.copy(src)
    
class CartBadge(QWidget):
    """ปุ่มตะกร้า + badge วงกลมมุมขวาบน"""
    def __init__(self, text="🛒 ", parent=None):
        super().__init__(parent)
        self._base_text = text
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.btn = QPushButton(self._base_text)
        self.btn.setStyleSheet(
            "QPushButton{background:#e8f5ea;border-radius:20px;padding:6px 18px;"
            "font-size:18px;font-weight:600;color:#0a2b1d;}"
        )
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lay.addWidget(self.btn)

        self.badge = QLabel("0", self)
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setFixedSize(16, 16)
        self.badge.setStyleSheet("""
            background:#ff4d4f;
            color:white;
            border-radius:8px;
            font-weight:700;
            font-size:11px;
            padding:0;
            border:2px solid white;
        """)
        self.badge.hide()

    def set_count(self, n: int):
        if n <= 0:
            self.badge.hide()
            self.btn.setText(self._base_text)
        else:
            self.badge.setText(str(n) if n < 100 else "99+")
            self.badge.show()

    def resizeEvent(self, e):
        g = self.btn.geometry()
        x = g.x() + g.width() - 14
        y = g.y() - 6
        self.badge.move(max(0, x), max(0, y))
        super().resizeEvent(e)

class CartDialog(QDialog):
    """แสดงรายการตะกร้า + ปรับจำนวน + ลบ + สรุปราคา"""
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app  # MainApp
        self.setWindowTitle("ตะกร้าสินค้า")
        self.setModal(True)
        self.setMinimumWidth(640)

        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(16,16,16,16)
        self.root.setSpacing(10)

        self.list_wrap = QVBoxLayout()
        self.list_wrap.setSpacing(8)
        self.root.addLayout(self.list_wrap)

        line = QFrame(); line.setFrameShape(QFrame.Shape.HLine); line.setStyleSheet("color:#e5e5e5;")
        self.root.addWidget(line)

        self.total_lbl = QLabel("รวม: 0.00 บาท")
        self.total_lbl.setStyleSheet("font-size:16px;font-weight:700;color:#0b3d2e;")
        self.root.addWidget(self.total_lbl, 0, Qt.AlignmentFlag.AlignRight)

        row = QHBoxLayout()
        self.btn_clear = QPushButton("ล้างตะกร้า")
        self.btn_clear.setStyleSheet("QPushButton{color:#b00020;}")
        self.btn_close = QPushButton("ปิด")
        self.btn_checkout = QPushButton("ชำระเงิน")
        self.btn_checkout.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:10px;padding:8px 14px;font-weight:700;}")

        row.addWidget(self.btn_clear)
        row.addStretch()
        row.addWidget(self.btn_close)
        row.addWidget(self.btn_checkout)
        self.root.addLayout(row)

        self.btn_close.clicked.connect(self.reject)
        self.btn_clear.clicked.connect(self._clear_cart)
        self.btn_checkout.clicked.connect(self._checkout)

        self.refresh()

    def refresh(self):
        while True:
            item = self.list_wrap.takeAt(0)
            if not item: break
            w = item.widget()
            if w: w.deleteLater()

        summary = self.app._cart_summary()
        total = 0.0

        if not summary:
            empty = QLabel("ตะกร้าของคุณยังว่างอยู่")
            empty.setStyleSheet("color:#777;")
            self.list_wrap.addWidget(empty)
        else:
            for pid, name, price, image, qty, subtotal in summary:
                total += subtotal
                row = QFrame(); row.setStyleSheet("QFrame{background:#ffffff;border-radius:10px;}")
                h = QHBoxLayout(row); h.setContentsMargins(10,8,10,8); h.setSpacing(10)

                pic = QLabel(); pic.setFixedSize(64,48); pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
                if image and os.path.exists(image) and not QPixmap(image).isNull():
                    pic.setPixmap(QPixmap(image).scaled(64,48, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation))
                else:
                    pic.setText("ไม่มีรูป"); pic.setStyleSheet("color:#999;")
                h.addWidget(pic)

                name_lbl = QLabel(name); name_lbl.setStyleSheet("font-weight:700;")
                name_lbl.setMinimumWidth(220)
                h.addWidget(name_lbl, 1)

                price_lbl = QLabel(f"{price:,.2f} บาท/ชิ้น"); price_lbl.setStyleSheet("color:#0c5d2a;")
                h.addWidget(price_lbl)

                qty_wrap = QHBoxLayout(); qty_wrap.setSpacing(6)
                btn_minus = QPushButton("–"); btn_minus.setFixedSize(28,28)
                btn_plus  = QPushButton("+"); btn_plus.setFixedSize(28,28)
                qty_lbl = QLabel(str(qty)); qty_lbl.setMinimumWidth(24); qty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                for b in (btn_minus, btn_plus):
                    b.setStyleSheet("QPushButton{background:#edf7f1;border:1px solid #bcd9c8;border-radius:6px;}")
                qty_wrap.addWidget(btn_minus); qty_wrap.addWidget(qty_lbl); qty_wrap.addWidget(btn_plus)
                h.addLayout(qty_wrap)

                sub_lbl = QLabel(f"{subtotal:,.2f} บาท"); sub_lbl.setStyleSheet("font-weight:700;")
                sub_lbl.setMinimumWidth(120)
                sub_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
                h.addWidget(sub_lbl)

                btn_del = QPushButton("ลบ")
                btn_del.setStyleSheet("QPushButton{color:#b00020;}")
                h.addWidget(btn_del)

                btn_plus.clicked.connect(lambda _, x=pid: self._inc(x))
                btn_minus.clicked.connect(lambda _, x=pid: self._dec(x))
                btn_del.clicked.connect(lambda _, x=pid: self._remove(x))

                self.list_wrap.addWidget(row)

        # 👉 คำนวณ/ตั้งข้อความตรงนี้ครั้งเดียว
        vat = round(total * VAT_RATE, 2)
        grand = round(total + vat, 2)
        self.total_lbl.setText(
            f"สินค้า: {total:,.2f} บาท   |   VAT {int(VAT_RATE*100)}%: {vat:,.2f}   |   รวมสุทธิ: {grand:,.2f} บาท"
        )


       
    def _inc(self, pid:int):
        self.app._cart_add(pid)
        self.refresh()

    def _dec(self, pid:int):
        self.app._cart_dec_one(pid)
        self.refresh()

    def _remove(self, pid:int):
        self.app._cart_remove_all(pid)
        self.refresh()

    def _clear_cart(self):
        self.app._cart_clear()
        self.refresh()

    def _checkout(self):
        summary = self.app._cart_summary()
        if not summary:
            QMessageBox.information(self, "ชำระเงิน", "ตะกร้ายังว่างอยู่")
            return
        self.app.start_checkout()
        self.accept()
class CheckoutDialog(QDialog):
    """ขั้นตอนชำระเงิน: กรอกที่อยู่ + แสดงคิวอาร์พร้อมเพย์ (คงที่) + แนบสลิป"""
    def __init__(self, parent, app, order_preview: dict):
        super().__init__(parent)
        self.app = app
        self.order_preview = order_preview  # dict จาก _calc_totals() + receipt_no + user
        self.setWindowTitle("ชำระเงินและที่อยู่จัดส่ง")
        self.setModal(True)
        self.setMinimumWidth(720)

        v = QVBoxLayout(self)
        v.setContentsMargins(16,16,16,16)
        v.setSpacing(10)

        # สรุปยอด
        head = QLabel(
            f"<b>ยอดรวมสุทธิ:</b> {order_preview['total']:,.2f} บาท "
            f"(Subtotal {order_preview['subtotal']:,.2f} + VAT {int(order_preview['vat_rate']*100)}% = {order_preview['vat']:,.2f})"
        )
        v.addWidget(head)

        # ฟอร์มที่อยู่
        form = QGridLayout()
        form.setHorizontalSpacing(10); form.setVerticalSpacing(8)

        self.name = QLineEdit(order_preview.get("customer",""))
        self.email = QLineEdit(self.app.current_user["email"] if self.app.current_user else "")
        self.phone = QLineEdit()
        self.addr  = QTextEdit(); self.addr.setFixedHeight(70)
        self.prov  = QLineEdit()
        self.post  = QLineEdit()
        self.note  = QLineEdit()

        def sty(w):
            if isinstance(w, QTextEdit):
                w.setStyleSheet("QTextEdit{border:1px solid #cfd8dc;border-radius:10px;padding:6px;}")
            else:
                w.setStyleSheet("QLineEdit{border:1px solid #cfd8dc;border-radius:10px;padding:0 10px;height:36px;}")
        for w in [self.name,self.email,self.phone,self.addr,self.prov,self.post,self.note]:
            sty(w)

        row = 0
        form.addWidget(QLabel("ชื่อผู้รับ"), row,0); form.addWidget(self.name, row,1,1,3); row+=1
        form.addWidget(QLabel("อีเมล"), row,0);  form.addWidget(self.email,row,1)
        form.addWidget(QLabel("โทรศัพท์"),row,2); form.addWidget(self.phone,row,3); row+=1
        form.addWidget(QLabel("ที่อยู่จัดส่ง"), row,0); form.addWidget(self.addr,row,1,1,3); row+=1
        form.addWidget(QLabel("จังหวัด"), row,0);  form.addWidget(self.prov,row,1)
        form.addWidget(QLabel("รหัสไปรษณีย์"),row,2); form.addWidget(self.post,row,3); row+=1
        form.addWidget(QLabel("หมายเหตุ (ถ้ามี)"),row,0); form.addWidget(self.note,row,1,1,3); row+=1
        v.addLayout(form)

        # โซนชำระเงิน (PromptPay)
        pay_box = QFrame(); pay_box.setStyleSheet("QFrame{background:#f6fbf7;border:1px solid #d7e7dd;border-radius:12px;}")
        pv = QHBoxLayout(pay_box); pv.setContentsMargins(12,12,12,12); pv.setSpacing(12)

        left = QVBoxLayout(); right = QVBoxLayout()
        pv.addLayout(left,1); pv.addLayout(right,1)

        left.addWidget(QLabel("<b>โอนเงินผ่าน PromptPay</b> (คงที่ ไม่ผูกยอด)"))
        self.pp_id_lbl = QLabel(f"PromptPay ID: <b>{PROMPTPAY_ID}</b>")
        left.addWidget(self.pp_id_lbl)

        # โหลด/สร้างภาพ QR
        self.qr_label = QLabel(); self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setFixedSize(220,220)
        self._ensure_qr_image()
        right.addWidget(self.qr_label, 1, Qt.AlignmentFlag.AlignCenter)

        # แนบสลิป
        self.slip_path = ""
        btn_slip = QPushButton("แนบสลิปการโอน…")
        btn_slip.clicked.connect(self._pick_slip)
        left.addWidget(btn_slip)
        self.slip_info = QLabel("ยังไม่เลือกไฟล์สลิป"); self.slip_info.setStyleSheet("color:#5b6d63;")
        left.addWidget(self.slip_info)

        v.addWidget(pay_box)

        # ปุ่มล่าง
        rowb = QHBoxLayout()
        self.btn_cancel = QPushButton("ยกเลิก")
        self.btn_ok = QPushButton("ยืนยันชำระเงิน")
        self.btn_ok.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:10px;padding:8px 16px;font-weight:700;}")
        rowb.addStretch(); rowb.addWidget(self.btn_cancel); rowb.addWidget(self.btn_ok)
        v.addLayout(rowb)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_ok.clicked.connect(self._confirm)

    def _ensure_qr_image(self):
        """โหลดภาพ QR PromptPay จากไฟล์ที่กำหนดไว้"""
        if PROMPTPAY_QR_PATH and os.path.exists(PROMPTPAY_QR_PATH):
            pm = QPixmap(PROMPTPAY_QR_PATH)
            if not pm.isNull():
                pm = pm.scaled(220, 220,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation)
                self.qr_label.setPixmap(pm)
                return

        # ถ้าหาไฟล์ไม่เจอ ให้ขึ้นข้อความแทน
        self.qr_label.setText("ไม่พบภาพคิวอาร์โค้ด\nกรุณาตรวจสอบไฟล์ prompay.jpg")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setStyleSheet(
            "color:#2e5743;border:2px dashed #9fc7b0;border-radius:8px;padding:10px;"
        )

    def _pick_slip(self):
        p, _ = QFileDialog.getOpenFileName(self, "เลือกสลิปโอนเงิน", "", "Images (*.png *.jpg *.jpeg)")
        if p:
            self.slip_path = p
            self.slip_info.setText(f"สลิป: {os.path.basename(p)}")

    def _confirm(self):
        # ตรวจฟอร์มเบื้องต้น
        if not self.name.text().strip() or not self.addr.toPlainText().strip() or not self.post.text().strip():
            QMessageBox.warning(self, "ข้อมูลไม่ครบ", "กรุณากรอก ชื่อผู้รับ / ที่อยู่ / รหัสไปรษณีย์ ให้ครบ")
            return

        # รวมข้อมูลคำสั่งซื้อ
        ship = {
            "name": self.name.text().strip(),
            "email": self.email.text().strip(),
            "phone": self.phone.text().strip(),
            "addr":  self.addr.toPlainText().strip(),
            "province": self.prov.text().strip(),
            "postcode": self.post.text().strip(),
            "note": self.note.text().strip(),
        }
        pay = {
            "method": "PromptPay",
            "promptpay_id": PROMPTPAY_ID,
            "slip_path": self.slip_path,
        }

        # บันทึกลงฐานข้อมูล
        order_id = self.app._save_order(self.order_preview, ship, pay)
        if not order_id:
            QMessageBox.critical(self, "ผิดพลาด", "บันทึกคำสั่งซื้อไม่สำเร็จ")
            return

        # เปิดใบเสร็จ (รวมที่อยู่ + ชำระเงิน)
        self.order_preview["shipping"] = ship
        self.order_preview["payment"] = pay
        self.accept()

# ========================= หน้า SHOP =========================
class ProductListPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__()
        self.parent = parent
        self.current_keyword = ""
        self.current_category = ""

        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        self.bg.hide()                             # ไม่ใช้รูปพื้นหลังแล้ว
        self.setStyleSheet("background:#ffffff;")  # พื้นหลังทั้งหน้าเป็นสีขาวล้วน
        self.container = QWidget(self)
        root = QVBoxLayout(self.container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        BAR_H = 50
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:#ffffff;border:1px solid #e0e0e0;border-radius:20px;}")
          # เดิม rgba(255,255,255,0.85)
        topBar.setFixedHeight(BAR_H)

        tb = QHBoxLayout(topBar)
        tb.setContentsMargins(12, 0, 12, 0)
        tb.setSpacing(12)

        logoPill = QFrame()
        logoPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        lp = QHBoxLayout(logoPill)
        lp.setContentsMargins(10, 10, 10, 10)
        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom")
        brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:12px;")
        lp.addWidget(icon)
        lp.addSpacing(6)
        lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        navPill = QFrame()
        navPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        nv = QHBoxLayout(navPill)

        nv.setContentsMargins(30, 0, 30, 0)
        nv.setSpacing(96)
        
        def nav_btn(title, cb=None):
            b = QPushButton(title)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(45)
            b.setStyleSheet("""
                QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;font-size:18px;padding:6px 16px;}
                QPushButton:hover{color:#007a46;}
            """)
            if cb: b.clicked.connect(cb)
            return b
        nv.addWidget(nav_btn("หน้าแรก", lambda: self._go_home()))
        nv.addWidget(nav_btn("สินค้า", lambda: self._go_shop("", "")))
        nv.addWidget(nav_btn("ติดต่อ", lambda: self._go_contact()))

        tb.addWidget(navPill, 0)
        tb.addStretch()

        # --- ช่องค้นหา ---
        searchPill = QFrame()
        searchPill.setStyleSheet("""
            QFrame {
                background:#ffffff;
                border:1px solid #cfd8dc;
                border-radius:18px;
            }
        """)
        searchPill.setFixedSize(380, 40)
        
        # ... ใน ProductListPage.__init__ ตรง searchPill
        sv = QHBoxLayout(searchPill)
        sv.setContentsMargins(12, 0, 12, 0)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("ค้นหา")
        self.search_box.setStyleSheet("""
            QLineEdit { border:none; font-size:14px; color:#0b3d2e; background:transparent; }
            QLineEdit::placeholder { color:#8aa099; }
        """)

        btnSearch = QPushButton("🔍")
        btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self._go_shop(self.search_box.text().strip(), ""))

        # ✅ เพิ่มบรรทัดนี้ที่หายไป
        sv.addWidget(self.search_box)
        sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)



        # ตะกร้า / ผู้ใช้
        self.cart_badge = CartBadge(parent=self)
        self.cart_badge.btn.clicked.connect(lambda: self.parent.open_cart_dialog())
        self.cart_badge.btn.setFixedHeight(BAR_H - 6)
        tb.addWidget(self.cart_badge)

        self.user_badge = UserBadge(self)
        self.user_badge.set_on_click(lambda: self.parent.open_profile_dialog())
        tb.addWidget(self.user_badge)

        self.admin_btn = QPushButton("Admin")
        self.admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.admin_btn.setStyleSheet("QPushButton{background:#0a7b50;color:#fff;border-radius:16px;padding:8px 14px;font-weight:700;}")
        self.admin_btn.clicked.connect(lambda: self.parent.open_admin())
        self.admin_btn.hide()
        tb.addWidget(self.admin_btn)

        root.addWidget(topBar)

                # --- หมวดสินค้า (Chips) ---
        cats = QHBoxLayout()
        cats.setSpacing(12)
        cats.setContentsMargins(12, 6, 12, 6)
        root.addLayout(cats)
        
        def chip(text: str, code: str, bg_css: str) -> QPushButton:
            b = QPushButton(text)
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(44)
            # ใช้ Expanding เพื่อให้กว้างเท่ากันทุกปุ่ม
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            b.setStyleSheet(f"""
                QPushButton {{
                    background:{bg_css};
                    border-radius:18px;
                    padding:10px 0px;   /* คุมเฉพาะแนวตั้ง ให้ความกว้างมาจาก layout */
                    font-weight:700;
                    color:#0b1320;
                    border:1px solid rgba(0,0,0,0.04);
                }}
                /* Qt ไม่รองรับ filter:brightness(); ใช้สี hover แทน */
                QPushButton:hover {{
                    background: rgba(0, 204, 102, 0.12);
                }}
                QPushButton:checked {{
                    background:#00cc66;
                    color:white;
                    border:none;
                }}
            """)
            b.clicked.connect(lambda: self.apply_filters(self.search_box.text().strip(), code))
            return b

        # สร้างปุ่มทั้ง 4 (สังเกตว่าตอนนี้อยู่นอกฟังก์ชัน chip แล้ว)
        self.btn_all   = chip("ทั้งหมด",           "",        "rgba(235,250,236,.98)")
        self.btn_drink = chip("ผงชาและชาเขียว",   "drink",   "rgba(225,247,240,.98)")
        self.btn_tool  = chip("อุปกรณ์ชงชา",      "tool",    "rgba(240,248,232,.98)")
        self.btn_des   = chip("ขนม",               "dessert", "rgba(250,245,235,.98)")

        # ใส่ลง layout โดยให้แต่ละปุ่มมี stretch เท่ากัน -> กว้างเท่ากันเสมอ
        cats.addWidget(self.btn_all,   1)
        cats.addWidget(self.btn_drink, 1)
        cats.addWidget(self.btn_tool,  1)
        cats.addWidget(self.btn_des,   1)

        # --- ส่วนรายการสินค้า (รายการการ์ดใน Grid) ---
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("QScrollArea{border:1px solid #e0e0e0;background:#ffffff;border-radius:12px;}")

        # padding รอบ viewport กันชิดขอบ
        self.scroll.setViewportMargins(24, 0, 24, 0)

        outer = QWidget()
        outer_layout = QHBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        # คอนเทนต์จริง (ใส่ Grid ลงใน self.content)
        self.content = QWidget()
        self.content.setMaximumWidth(1360)  # จำกัดความกว้างรวมของตาราง (ปรับเลขได้)

        self.grid = QGridLayout(self.content)          # <<-- เปลี่ยนเป็น self.content
        self.grid.setContentsMargins(20, 20, 20, 20)
        self.grid.setHorizontalSpacing(25)
        self.grid.setVerticalSpacing(30)
        self.grid.setSpacing(20)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop)


        # ค้ำซ้าย-ขวาให้เหลือพื้นที่เท่ากันเสมอ
        outer_layout.addStretch()
        outer_layout.addWidget(self.content)
        outer_layout.addStretch()

        self.scroll.setWidget(outer)
        root.addWidget(self.scroll)
        # หลังจาก root.addWidget(self.scroll)
        self.apply_filters("", "")   # โหลดสินค้าเริ่มต้น


    def _go_home(self):
        if self.parent:
            self.parent.setCurrentWidget(self.parent.menu_landing_page)

    def _go_shop(self, keyword="", category=""):
        self.search_box.setText(keyword)
        self.apply_filters(keyword, category)

    def _go_contact(self):
        if self.parent:
            self.parent.setCurrentWidget(self.parent.contact_page)
    def refresh_user_badge(self, user_dict: dict | None):
        if hasattr(self, "user_badge") and self.user_badge:
            self.user_badge.set_user(user_dict)
        if hasattr(self, "admin_btn"):
            is_admin = bool(user_dict and user_dict.get("role") == "admin")
            self.admin_btn.setVisible(is_admin)

    def _card(self, pid, name, price, image_path, detail):
        card = QFrame()
        card.setObjectName("productCard")
        card.setStyleSheet("""
        #productCard {
            background:#fcfcf9;
            border:1px solid #e0e0d8;
            border-radius:22px;
        }
        #productCard:hover {
            background:#f5f9f2;
            border:1px solid #b8d6b0;
        }
        """)
        card.setFixedSize(QSize(330, 360))  # ขนาดคงที่ทุกใบ


        v = QVBoxLayout(card)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(8)

        # --- รูปสินค้า ---
        img = QLabel()
        img.setFixedSize(306, 170)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if image_path and os.path.exists(image_path):
            pix = QPixmap(image_path)
            if not pix.isNull():
                img.setPixmap(pix.scaled(306, 170, Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation))
        else:
            img.setText("ไม่พบรูป")
            img.setStyleSheet("color:#777;")
        v.addWidget(img)

        # --- ชื่อสินค้า ---
        name_lbl = QLabel(name)
        name_lbl.setStyleSheet("""
            font-weight:700;
            font-size:15px;
            color:#1a1a1a;
            background:transparent;
            border:none;
        """)
        name_lbl.setWordWrap(True)
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        v.addWidget(name_lbl)

        # --- ราคา ---
        price_lbl = QLabel(f"{price:,.2f} บาท")
        price_lbl.setStyleSheet("""
            color:#0c5d2a;
            font-weight:800;
            font-size:14px;
            background:transparent;
            border:none;
        """)
        v.addWidget(price_lbl)

        # --- รายละเอียดสินค้า ---
        det = QLabel(self._clip_chars(detail or "-", 90))
        det.setStyleSheet("""
            color:#2d4938;
            background:transparent;
            border:none;
            font-size:13px;
        """)
        det.setWordWrap(True)
        det.setAlignment(Qt.AlignmentFlag.AlignTop)
        det.setFixedHeight(44)  # หรือ 48
        det.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        # หลังจากสร้าง det แล้ว ให้เพิ่มบรรทัดนี้
        v.addWidget(det)
        v.addStretch()

        # --- ปุ่มต่าง ๆ ---
        row = QHBoxLayout()
        btn_add = QPushButton("เพิ่มลงตะกร้า")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet("""
            QPushButton {
                background:#00b56a;
                color:#fff;
                border:none;
                border-radius:16px;
                padding:6px 12px;
                font-weight:700;
            }
            QPushButton:hover { background:#009d5c; }
        """)
        btn_add.clicked.connect(lambda: (
            self.parent._cart_add(pid),
            QMessageBox.information(self, "ตะกร้า", "เพิ่มลงตะกร้าแล้ว ✅")
        ))

        btn_more = QPushButton("รายละเอียด")
        btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_more.setStyleSheet("""
            QPushButton {
                background:#edf7f1;
                border:1px solid #bcd9c8;
                border-radius:16px;
                padding:6px 12px;
            }
            QPushButton:hover { background:#e0f3e8; }
        """)
        btn_more.clicked.connect(lambda: self.parent.show_product_detail(pid))

        row.addWidget(btn_add)
        row.addStretch()
        row.addWidget(btn_more)
        v.addLayout(row)

        return card



    def _fetch(self, keyword: str, category: str):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        sql = """
            SELECT id, name, price, image_path, COALESCE(category,''), COALESCE(detail,'')
            FROM products
        """
        where, params = [], []
        if keyword:
            kw = f"%{keyword.lower()}%"
            where.append("(LOWER(name) LIKE ? OR LOWER(category) LIKE ? OR LOWER(detail) LIKE ?)")
            params += [kw, kw, kw]
        if category:
            where.append("category = ?")
            params.append(category)
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY id DESC"
        c.execute(sql, params)
        rows = c.fetchall()
        conn.close()
        return rows

    def apply_filters(self, keyword, category):
        self.current_keyword, self.current_category = keyword, category
        self.btn_all.setChecked(category == "")
        self.btn_drink.setChecked(category == "drink")
        self.btn_tool.setChecked(category == "tool")
        self.btn_des.setChecked(category == "dessert")

        while self.grid.count():
            it = self.grid.takeAt(0)
            w = it.widget()
            if w:
                w.deleteLater()

        rows = self._fetch(keyword, category)
        if not rows:
            self.grid.addWidget(QLabel("ไม่พบสินค้า"), 0, 0)
            return
        cols = 4
        for i, (pid, name, price, img, _, detail) in enumerate(rows):
            r, c = divmod(i, cols)
            self.grid.addWidget(self._card(pid, name, price, img, detail), r, c)

    def set_cart_count(self, n: int):
        if hasattr(self, "cart_badge") and self.cart_badge:
            self.cart_badge.set_count(n)
    def _elide(self, text: str, font, px_width: int) -> str:
        fm = QFontMetrics(font)
        return fm.elidedText(text, Qt.TextElideMode.ElideRight, px_width)

    def _clip_chars(self, s: str, max_chars: int) -> str:
        s = s.strip()
        return s if len(s) <= max_chars else (s[:max_chars-1] + "…")
    
    def resizeEvent(self, e):
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(e)

# ========================= หน้า LANDING =========================
class MenuLandingPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__()
        self.parent = parent

        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        root = QVBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        BAR_H = 50
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:#ffffff;border:1px solid #e0e0e0;border-radius:20px;}")
          # เดิม rgba(255,255,255,0.85)
        topBar.setFixedHeight(BAR_H)

        tb = QHBoxLayout(topBar)
        tb.setContentsMargins(12, 0, 12, 0)
        tb.setSpacing(12)

        logoPill = QFrame()
        logoPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        lp = QHBoxLayout(logoPill)
        lp.setContentsMargins(10, 10, 10, 10)
        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom")
        brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:12px;")
        lp.addWidget(icon)
        lp.addSpacing(6)
        lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        navPill = QFrame()
        navPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        nv = QHBoxLayout(navPill)

        nv.setContentsMargins(30, 0, 30, 0)
        nv.setSpacing(96)

        def nav_btn(title, cb=None):
            b = QPushButton(title)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(45)
            b.setStyleSheet("""
                QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;font-size:18px;padding:6px 16px;}
                QPushButton:hover{color:#007a46;}
            """)
            if cb: b.clicked.connect(cb)
            return b
        nv.addWidget(nav_btn("หน้าแรก", lambda: self._go_home()))
        nv.addWidget(nav_btn("สินค้า", lambda: self._go_shop("", "")))
        nv.addWidget(nav_btn("ติดต่อ", lambda: self.parent.setCurrentWidget(self.parent.contact_page)))
        tb.addWidget(navPill, 0)
        tb.addStretch()

        # --- ช่องค้นหา ---
        searchPill = QFrame()
        searchPill.setStyleSheet("""
            QFrame {
                background:#ffffff;
                border:1px solid #cfd8dc;
                border-radius:18px;
            }
        """)
        searchPill.setFixedSize(380, 40)
        
        sv = QHBoxLayout(searchPill)            # ← เหลือแค่ layout เดียว
        sv.setContentsMargins(12, 0, 12, 0)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("ค้นหา")
        self.search_box.setStyleSheet("""
            QLineEdit {
                border:none;
                font-size:14px;
                color:#0b3d2e;                 /* สีตัวอักษรชัด ๆ */
                background:transparent;
            }
            QLineEdit::placeholder {
                color:#8aa099;                 /* สีข้อความจางของ placeholder */
            }
        """)

        btnSearch = QPushButton("🔍")
        btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self._go_shop(self.search_box.text().strip(), ""))

        sv.addWidget(self.search_box)
        sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)


        # ตะกร้า / ผู้ใช้
        self.cart_badge = CartBadge(parent=self)
        self.cart_badge.btn.clicked.connect(lambda: self.parent.open_cart_dialog())
        self.cart_badge.btn.setFixedHeight(BAR_H - 6)
        tb.addWidget(self.cart_badge)

        self.user_badge = UserBadge(self)
        self.user_badge.set_on_click(lambda: self.parent.open_profile_dialog())
        tb.addWidget(self.user_badge)

                # ปุ่ม Admin (ซ่อนไว้ก่อน จะแสดงเมื่อ role=admin)
        self.admin_btn = QPushButton("Admin")
        self.admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.admin_btn.setStyleSheet("QPushButton{background:#0a7b50;color:#fff;border-radius:16px;padding:8px 14px;font-weight:700;}")
        self.admin_btn.clicked.connect(lambda: self.parent.open_admin())
        self.admin_btn.hide()
        tb.addWidget(self.admin_btn)

        root.addWidget(topBar)


        self.hero_gap = 500
        gap = QWidget(); gap.setFixedHeight(self.hero_gap)
        gap.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        root.addWidget(gap)

        self.shop_float = QPushButton("shop  →", self)
        self.shop_float.setCursor(Qt.CursorShape.PointingHandCursor)
        self.shop_float.setStyleSheet("""
            QPushButton{background:#fff;color:#00a15a;font-weight:800;border-radius:24px;padding:10px 18px;font-size:18px;}
            QPushButton:hover{background:#e8ffee;}
        """)
        self.shop_float.clicked.connect(lambda: self._go_shop("", ""))

        spacer = QWidget(); spacer.setFixedHeight(8)
        root.addWidget(spacer)

        cats_wrap = QHBoxLayout(); cats_wrap.setSpacing(14); cats_wrap.setContentsMargins(12, 6, 12, 12)
        root.addLayout(cats_wrap)

        def cat_card(icon_path, title, hint, code, bg_css):
            card = QFrame(); card.setFixedSize(360, 220)
            card.setStyleSheet(f"QFrame{{background:{bg_css};border-radius:18px;}}")
            v = QVBoxLayout(card); v.setContentsMargins(10,12,10,12); v.setSpacing(6)

            top = QHBoxLayout()
            name = QLabel(title); name.setStyleSheet("font-size:16px;font-weight:700;color:#0b1320;")
            ic = QLabel()
            pm = QPixmap(icon_path)
            if pm.isNull(): ic.setText("icon"); ic.setStyleSheet("color:#888;")
            else: ic.setPixmap(pm.scaled(60,60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            top.addWidget(name); top.addStretch(); top.addWidget(ic)
            v.addLayout(top)

            sub = QLabel(hint); sub.setStyleSheet("color:#3b5d4a;")
            v.addWidget(sub); v.addStretch()

            b = QPushButton("shop"); b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton{background:#fff;border:2px solid #b7d8c0;border-radius:16px;color:#294b33;padding:2px 12px;}
                QPushButton:hover{background:#f6fff8;}
            """)
            b.clicked.connect(lambda: self._go_shop("", "" if code=="__all__" else code))
            v.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
            return card

        cats_wrap.addWidget(cat_card(ICON_ALL,   "สินค้าทั้งหมด",    "ดูทั้งหมด",          "__all__", "rgba(235,250,236,.98)"))
        cats_wrap.addWidget(cat_card(LOGO,       "ผงชาและชาเขียว",   "พิธีชง / ดื่มตรง",   "drink",   "rgba(225,247,240,.98)"))
        cats_wrap.addWidget(cat_card(ICON_TOOL,  "อุปกรณ์ชงชา",      "อุปกรณ์ชงชา",        "tool",    "rgba(240,248,232,.98)"))
        cats_wrap.addWidget(cat_card(ICON_SWEET, "ขนม",               "ขนม / เบเกอรี่",     "dessert", "rgba(250,245,235,.98)"))

    def _go_shop(self, keyword: str, category: str):
        if not self.parent:
            return
        self.parent.product_list_page.apply_filters(keyword, category)
        self.parent.setCurrentWidget(self.parent.product_list_page)

    def resizeEvent(self, e):
        bg_src = BG_WELCOME_B if os.path.exists(BG_WELCOME_B) else BG_WELCOME_A
        self.bg.setPixmap(QPixmap(bg_src).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())
        self.shop_float.setGeometry(40, max(450, int(self.hero_gap * 0.6)), 120, 48)
        super().resizeEvent(e)

    def set_cart_count(self, n: int):
        if hasattr(self, "cart_badge") and self.cart_badge:
            self.cart_badge.set_count(n)

    def refresh_user_badge(self, user_dict: dict | None):
        if hasattr(self, "user_badge") and self.user_badge:
            self.user_badge.set_user(user_dict)
        if hasattr(self, "admin_btn"):
            is_admin = bool(user_dict and user_dict.get("role") == "admin")
            self.admin_btn.setVisible(is_admin)

class ProductEditDialog(QDialog):
    """ฟอร์มเพิ่ม/แก้สินค้า"""
    def __init__(self, parent, data: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("แก้ไขสินค้า" if data else "เพิ่มสินค้า")
        self.setModal(True)
        self.setMinimumWidth(520)
        self.data = data or {}

        v = QVBoxLayout(self)
        v.setContentsMargins(16,16,16,16); v.setSpacing(10)

        def L(text):
            lab = QLabel(text); lab.setStyleSheet("font-weight:700;")
            return lab

        # ---- fields ----
        self.stock = QLineEdit()
        self.name  = QLineEdit()
        self.price = QLineEdit()
        self.image = QLineEdit()                # << ใช้ตัวนี้เท่านั้นสำหรับพาธรูป
        self.cat   = QLineEdit()
        self.det   = QTextEdit(); self.det.setFixedHeight(90)

        # ---- styles ----
        for w in (self.stock,self.name,self.price,self.image,self.cat):
            w.setStyleSheet("QLineEdit{border:1px solid #cfd8dc;border-radius:8px;padding:6px;}")
        self.det.setStyleSheet("QTextEdit{border:1px solid #cfd8dc;border-radius:8px;padding:6px;}")

        # ---- layout ----
        v.addWidget(L("สต็อกคงเหลือ")); v.addWidget(self.stock)
        v.addWidget(L("ชื่อสินค้า"));    v.addWidget(self.name)
        v.addWidget(L("ราคา"));        v.addWidget(self.price)

        v.addWidget(L("พาธรูปภาพ"))
        row = QHBoxLayout(); 
        btn_pick = QPushButton("เลือกรูป…")
        btn_pick.clicked.connect(self._pick_img)
        row.addWidget(self.image); row.addWidget(btn_pick)
        v.addLayout(row)

        v.addWidget(L("พรีวิวรูปภาพ"))
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(120, 120)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("QLabel{background:#f3f7f4;border:1px solid #dfe7e1;border-radius:14px;}")
        v.addWidget(self.image_preview)

        v.addWidget(L("หมวด (drink / dessert / tool)")); v.addWidget(self.cat)
        v.addWidget(L("รายละเอียด"));                    v.addWidget(self.det)

        # ปุ่ม
        rowb = QHBoxLayout()
        b_cancel = QPushButton("ยกเลิก")
        b_ok     = QPushButton("บันทึก")
        b_ok.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:8px;padding:8px 14px;font-weight:700;}")
        rowb.addStretch(); rowb.addWidget(b_cancel); rowb.addWidget(b_ok)
        v.addLayout(rowb)
        b_cancel.clicked.connect(self.reject)
        b_ok.clicked.connect(self._ok)

        # ---- ใส่ค่าเริ่มต้นเมื่อเป็นโหมด Edit ----
        self.stock.setText(str(self.data.get("stock","0")))
        self.name.setText(self.data.get("name",""))
        self.price.setText(str(self.data.get("price","")))
        self.image.setText(self.data.get("image_path",""))
        self.cat.setText(self.data.get("category",""))
        self.det.setPlainText(self.data.get("detail",""))

        # อัปเดตพรีวิวครั้งแรก + เมื่อพาธเปลี่ยน
        self._update_image_preview()
        self.image.textChanged.connect(self._update_image_preview)

    def _pick_img(self):
        p, _ = QFileDialog.getOpenFileName(self, "เลือกรูป", "", "Images (*.png *.jpg *.jpeg *.webp)")
        if p:
            self.image.setText(p)            # << อัปเดตช่องเดียวนี้พอ

    def _update_image_preview(self):
        path = (self.image.text() or "").strip()
        self.image_preview.setPixmap(make_thumb(path, size=120, radius=14))

    def _ok(self):
        # แปลงค่าจากช่องกรอกกลับเป็น dict ให้ AdminPage ใช้
        try:
            price_val = float((self.price.text() or "0").strip())
        except Exception:
            QMessageBox.warning(self, "ผิดพลาด", "ราคาไม่ถูกต้อง"); return
        try:
            stock_val = int((self.stock.text() or "0").strip())
            if stock_val < 0: stock_val = 0
        except Exception:
            QMessageBox.warning(self, "ผิดพลาด", "สต็อกต้องเป็นจำนวนเต็ม"); return

        d = {
            "name": self.name.text().strip(),
            "price": price_val,
            "image_path": self.image.text().strip(),
            "category": self.cat.text().strip(),
            "detail": self.det.toPlainText().strip(),
            "stock": stock_val,
        }
        if not d["name"]:
            QMessageBox.warning(self, "ผิดพลาด", "กรุณากรอกชื่อสินค้า"); return
        self.data = d
        self.accept()

class ContactPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__()
        self.parent = parent

        # ===== พื้นหลัง =====
        self._CONTACT_BG = r"C:\Users\ADMINS\Desktop\python\project\assets\add.png"
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        # ===== โครงหน้า =====
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        BAR_H = 50
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:#ffffff;border:1px solid #e0e0e0;border-radius:20px;}")
        topBar.setFixedHeight(BAR_H)

        tb = QHBoxLayout(topBar)
        tb.setContentsMargins(12, 0, 12, 0)
        tb.setSpacing(12)

        # ===== โลโก้ซ้ายบน =====
        logoPill = QFrame()
        logoPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        lp = QHBoxLayout(logoPill)
        lp.setContentsMargins(10, 10, 10, 10)

        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom")
        brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:12px;")

        lp.addWidget(icon)
        lp.addSpacing(6)
        lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        # ===== เมนูบน =====
        navPill = QFrame()
        navPill.setStyleSheet("QFrame{background:transparent;border:none;}")
        nv = QHBoxLayout(navPill)
        nv.setContentsMargins(30, 0, 30, 0)
        nv.setSpacing(96)

        def nav_btn(title, cb=None):
            b = QPushButton(title)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(45)
            b.setStyleSheet("""
                QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;font-size:18px;padding:6px 16px;}
                QPushButton:hover{color:#007a46;}
            """)
            if cb:
                b.clicked.connect(cb)
            return b

        nv.addWidget(nav_btn("หน้าแรก", lambda: self._go_home()))
        nv.addWidget(nav_btn("สินค้า", lambda: self._go_shop("", "")))
        nv.addWidget(nav_btn("ติดต่อ", lambda: self._go_contact()))
        tb.addWidget(navPill, 0)
        tb.addStretch()

        # ===== ช่องค้นหา =====
        searchPill = QFrame()
        searchPill.setStyleSheet("""
            QFrame {
                background:#ffffff;
                border:1px solid #cfd8dc;
                border-radius:18px;
            }
        """)
        searchPill.setFixedSize(380, 40)
        sv = QHBoxLayout(searchPill)
        sv.setContentsMargins(12, 0, 12, 0)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("ค้นหา")
        self.search_box.setStyleSheet("""
            QLineEdit { border:none; font-size:14px; color:#0b3d2e; background:transparent; }
            QLineEdit::placeholder { color:#8aa099; }
        """)

        btnSearch = QPushButton("🔍")
        btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self._go_shop(self.search_box.text().strip(), ""))

        sv.addWidget(self.search_box)
        sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)

        # ===== ปุ่มตะกร้า / ผู้ใช้ / แอดมิน =====
        self.cart_badge = CartBadge(parent=self)
        self.cart_badge.btn.clicked.connect(lambda: self.parent.open_cart_dialog())
        self.cart_badge.btn.setFixedHeight(BAR_H - 6)
        tb.addWidget(self.cart_badge)

        self.user_badge = UserBadge(self)
        self.user_badge.set_on_click(lambda: self.parent.open_profile_dialog())
        tb.addWidget(self.user_badge)

        self.admin_btn = QPushButton("Admin")
        self.admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.admin_btn.setStyleSheet("QPushButton{background:#0a7b50;color:#fff;border-radius:16px;padding:8px 14px;font-weight:700;}")
        self.admin_btn.clicked.connect(lambda: self.parent.open_admin())
        self.admin_btn.hide()
        tb.addWidget(self.admin_btn)

        root.addWidget(topBar)
        root.addStretch(1)

        # ตั้งพื้นหลังครั้งแรก
        self._apply_bg()

    # ===== Helper: ไปหน้าอื่น =====
    def _go_home(self):
        if self.parent:
            self.parent.setCurrentWidget(self.parent.menu_landing_page)

    def _go_shop(self, keyword="", category=""):
        if self.parent:
            self.parent.product_list_page.apply_filters(keyword, category)
            self.parent.setCurrentWidget(self.parent.product_list_page)

    def _go_contact(self):
        # อยู่หน้าติดต่ออยู่แล้ว ไม่ต้องทำอะไร หรือ refresh หน้า
        pass
    # ===== ตั้งภาพพื้นหลัง =====
    def _apply_bg(self):
        pm = QPixmap(self._CONTACT_BG)
        if pm.isNull():
            self.bg.setStyleSheet("background:#eaf5e7;")
            self.bg.setPixmap(QPixmap())
        else:
            self.bg.setStyleSheet("")
            self.bg.setPixmap(pm.scaled(
                self.size(),
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        self.bg.resize(self.size())

    def resizeEvent(self, e):
        self._apply_bg()
        super().resizeEvent(e)

    def set_cart_count(self, n: int):
        if hasattr(self, "cart_badge") and self.cart_badge:
            self.cart_badge.set_count(n)

    def refresh_user_badge(self, user_dict: dict | None):
        if hasattr(self, "user_badge") and self.user_badge:
            self.user_badge.set_user(user_dict)
        if hasattr(self, "admin_btn"):
            is_admin = bool(user_dict and user_dict.get("role") == "admin")
            self.admin_btn.setVisible(is_admin)


class AdminPage(QWidget):
    """แดชบอร์ดแอดมินแบบมี Sidebar (Dashboard / Products / Stock / Order History)."""
    def __init__(self, parent: QStackedWidget):
        super().__init__()

        self.parent = parent
        self.order_page_size = 6
        self.order_page = 0

        # ====== โครงสร้าง 2 คอลัมน์: Sidebar | Content ======
        root = QHBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        # ----- Sidebar -----
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet(f"QFrame{{background:#f8faf9;border:1px solid {THEME['border']};border-radius:12px;}}")
        sb = QVBoxLayout(self.sidebar); sb.setContentsMargins(12,12,12,12); sb.setSpacing(8)

        def side_btn(text, cb):
            b = QPushButton(text); b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"""
                QPushButton {{
                    text-align:left; padding:10px 12px; border-radius:10px;
                    background:#ffffff; border:1px solid {THEME['border']}; color:{THEME['text']}; font-weight:700;
                }}
                QPushButton:hover {{ background:#f2fbf6; border-color:#cde4d5; }}
            """)
            b.clicked.connect(cb); return b

        sb.addWidget(QLabel("<b>Admin</b>"))
        # ยังไม่ผูกไปเลข index เดี๋ยวไปผูกกับวิดเจ็ตจริงทีหลัง
        self.btn_dash  = side_btn("📊  Dashboard",  lambda: None)
        self.btn_prod  = side_btn("📦  Products",   lambda: None)
        self.btn_stock = side_btn("📈  Stock",      lambda: None)
        self.btn_order = side_btn("🧾  Order History", lambda: None)
        self.btn_stats = side_btn("📋  Statistics", lambda: None)

        for b in (self.btn_dash, self.btn_prod, self.btn_stock, self.btn_order, self.btn_stats):
            sb.addWidget(b)

        sb.addStretch()
        back = QPushButton("← กลับหน้า Shop")
        back.setStyleSheet(f"QPushButton{{background:#e8fff1;border:1px solid #b7e4c7;border-radius:10px;padding:8px;font-weight:700;color:{THEME['text']};}}")
        back.clicked.connect(lambda: self.parent.setCurrentWidget(self.parent.menu_landing_page))
        sb.addWidget(back)

        # ----- Content (Header + Stacked tabs) -----
        content = QVBoxLayout(); content.setContentsMargins(0,0,0,0); content.setSpacing(8)

    
        # แท็บคอนเทนต์จริง (ใช้ QStackedWidget เพื่อความอิสระ)
        self.stack = QStackedWidget()

        # ====== TAB 0: Dashboard ======
        self.tab_dash = QWidget()
        dv = QVBoxLayout(self.tab_dash); dv.setContentsMargins(0,0,0,0); dv.setSpacing(8)

        # KPI cards (วันนี้ / เดือนนี้ / รวมทั้งหมด) — ใช้ orders.total ที่ "รวม VAT" แล้ว
        kpis = QHBoxLayout()
        self.kpi_today  = self._kpi_card("วันนี้")
        self.kpi_month  = self._kpi_card("เดือนนี้")
        self.kpi_total  = self._kpi_card("รวมทั้งหมด")
        for k in (self.kpi_today, self.kpi_month, self.kpi_total):
            kpis.addWidget(k)
        dv.addLayout(kpis)

        # กล่อง Breakdown ตามประเภทสินค้า (ผลรวมต้องตรงกับ KPI ช่วงที่เลือก)
        self.cat_box = self._table_box("ยอดขายตามประเภทสินค้า", ("ประเภท", "ยอด (บาท)"))
        dv.addWidget(self.cat_box["frame"])

        # กล่องสรุปตามช่วงเวลา (Day/Month/Year)
        self.period_box = self._table_box("สรุปตามช่วงเวลา", ("ช่วง", "ยอด (บาท)"))
        dv.addWidget(self.period_box["frame"])

        # แถบควบคุมช่วงเวลา
        ctrl = QHBoxLayout()
        self.mode_combo = QComboBox(); self.mode_combo.addItems(["Day","Month","Year"])
        self.mode_combo.currentIndexChanged.connect(self._refresh_summary)

        self.day_picker = QDateEdit(QDate.currentDate())
        self.day_picker.setCalendarPopup(True)
        self.day_picker.setDisplayFormat("dd/MM/yyyy")
        self.day_picker.setLocale(QLocale("en_US"))
        self.day_picker.dateChanged.connect(self._refresh_summary)
        self.day_picker.calendarWidget().setFirstDayOfWeek(Qt.DayOfWeek.Monday)

        self.month_combo = QComboBox(); self.month_combo.addItems([f"{i:02d}" for i in range(1,13)])
        self.month_combo.setCurrentIndex(QDate.currentDate().month()-1)
        self.month_combo.currentIndexChanged.connect(self._refresh_summary)

        self.year_spin = QSpinBox(); self.year_spin.setRange(2000, 2100); self.year_spin.setValue(QDate.currentDate().year())
        self.year_spin.valueChanged.connect(self._refresh_summary)

        ctrl.addWidget(QLabel("Mode:"));  ctrl.addWidget(self.mode_combo)
        ctrl.addSpacing(8)
        ctrl.addWidget(QLabel("Date:"));  ctrl.addWidget(self.day_picker)
        ctrl.addSpacing(8)
        ctrl.addWidget(QLabel("Month:")); ctrl.addWidget(self.month_combo)
        ctrl.addWidget(QLabel("Year:"));  ctrl.addWidget(self.year_spin)
        ctrl.addStretch()
        dv.addLayout(ctrl)

        # ใส่แท็บลง stack (ส่วนแท็บอื่น Products/Stock/Order/Statistics ไม่ต้องแตะ)
        self.stack.addWidget(self.tab_dash)


        # ====== TAB 1: Products ======
        self.tab_prod = QWidget(); pv = QVBoxLayout(self.tab_prod); pv.setContentsMargins(0,0,0,0)
        btn_add = QPushButton("＋ Add Product")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet(f"QPushButton{{background:{THEME['primary']};color:#fff;border-radius:10px;padding:8px 14px;font-weight:700;}}"
                              f"QPushButton:hover{{background:{THEME['primary_hover']};}}")
        btn_add.clicked.connect(self._add_product)
        pv.addWidget(btn_add, 0, Qt.AlignmentFlag.AlignLeft)
        self.prod_list = QScrollArea(); self.prod_list.setWidgetResizable(True); self.prod_list.setFrameShape(QFrame.Shape.NoFrame)
        pv.addWidget(self.prod_list, 1)

        # ====== TAB 2: Stock ======
        self.tab_stock = QWidget(); sv = QVBoxLayout(self.tab_stock); sv.setContentsMargins(0,0,0,0)
        self.stock_list = QScrollArea(); self.stock_list.setWidgetResizable(True); self.stock_list.setFrameShape(QFrame.Shape.NoFrame)
        sv.addWidget(self.stock_list, 1)

        # ====== TAB 3: Order History ======
        self.tab_order = QWidget()
        ov = QVBoxLayout(self.tab_order); ov.setContentsMargins(0,0,0,0); ov.setSpacing(8)
        # ====== TAB 4: Statistics ======
        self.tab_stats = QWidget()
        stv = QVBoxLayout(self.tab_stats)
        stv.setContentsMargins(24, 24, 24, 24)
        stv.setSpacing(20)

        # --- 1. กล่อง Top 5 สินค้า ---
        self.stat_top = self._table_box("Top 5 สินค้าตามยอดขาย", ("สินค้า","ยอด (บาท)"))
        # ใช้ Expanding ในแนวนอน และ Maximum ในแนวตั้ง เพื่อให้สูงเท่าเนื้อหา
        self.stat_top["frame"].setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        self.stat_top["frame"].setMinimumWidth(800)
        
        _top_title = self.stat_top["frame"].findChildren(QLabel)[0] 
        _top_title.setText("<b>Top 5 สินค้าตามยอดขาย</b>")
        _top_title.setStyleSheet("font-size:18px; font-weight:800; color:#0b3d2e;") 
        stv.addWidget(self.stat_top["frame"]) 


        # ใส่ Stretch ไว้ล่างสุดอันเดียวพอ เพื่อดันกล่องทั้งหมดขึ้นข้างบน
        stv.addStretch(1)
        # 1. สร้างกล่องสำหรับยอดขายตามประเภทสินค้า
        self.stat_cat = self._table_box("ยอดขายตามประเภทสินค้า", ("ประเภท", "ยอด (บาท)"))
        self.stat_cat["frame"].setMinimumWidth(800)
        self.stat_cat["frame"].setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

        # 2. ตั้งค่าหัวข้อให้สวยเหมือนอันบน
        _cat_title = self.stat_cat["frame"].findChildren(QLabel)[0]
        _cat_title.setText("<b>ยอดขายตามหมวดสินค้า</b>")
        _cat_title.setStyleSheet("font-size:18px; font-weight:800; color:#0b3d2e;")

        # 3. เพิ่มกล่องนี้ลงในหน้า Statistics (stv)
        stv.addWidget(self.stat_cat["frame"])

        # 4. สั่งให้ดันพื้นที่ขึ้นข้างบน (ย้าย stv.addStretch มาไว้ล่างสุดแทน)
        stv.addStretch(1)
        # ผูกแท็บเข้ากับ stack แล้วค่อยไปต่อส่วน Order controls ด้านล่าง
        self.stack.addWidget(self.tab_dash)
        self.stack.addWidget(self.tab_prod)
        self.stack.addWidget(self.tab_stock)
        self.stack.addWidget(self.tab_order)
        self.stack.addWidget(self.tab_stats)

   
        # เคลียร์คอนเทนต์เดิม
        self._clear_v(self.stat_top["wrap"])

        # หัวตาราง
        hdr = QFrame(); hh = QHBoxLayout(hdr); hh.setContentsMargins(8,6,8,6)
        h1 = QLabel("<b>สินค้า</b>"); h1.setStyleSheet("color:#60756c;")
        h2 = QLabel("<b>ยอด (บาท)</b>"); h2.setStyleSheet("color:#60756c;")
        hh.addWidget(h1, 1); hh.addStretch(); hh.addWidget(h2, 0)
        self.stat_top["wrap"].addWidget(hdr)

        top_rows = []
        if top_rows:
            for nm, units, rev, img in top_rows:
                row = QFrame()
                row.setStyleSheet("""
                    QFrame { background: transparent; border: none; }
                    QFrame:hover { background: rgba(10,123,80,0.05); border-radius: 8px; }
                """)
                h = QHBoxLayout(row); h.setContentsMargins(10,8,10,8); h.setSpacing(12)

                # รูปสินค้า (44px มุมโค้ง 10) — ถ้ารูปหายจะได้ placeholder อัตโนมัติจาก make_thumb
                pic = QLabel(); pic.setFixedSize(44,44); pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
                try:
                    pm = make_thumb(img, size=44, radius=10)
                    pic.setPixmap(pm)
                except Exception:
                    pass
                h.addWidget(pic)

                # ชื่อ + "ขายไป X ชิ้น"
                box = QVBoxLayout(); box.setSpacing(2)
                name_lbl = QLabel(nm or "-"); name_lbl.setStyleSheet("font-weight:700;")
                sold_lbl = QLabel(f"ขายไป {int(units)} ชิ้น"); sold_lbl.setStyleSheet("color:#60756c;")
                box.addWidget(name_lbl)
                box.addWidget(sold_lbl)
                wrap_left = QWidget(); wrap_left.setLayout(box)
                h.addWidget(wrap_left, 1)

                # ยอดขาย (ขวา)
                val_lbl = QLabel(f"{float(rev):,.2f}")
                val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                val_lbl.setStyleSheet("font-weight:800;")
                h.addWidget(val_lbl, 0)

                self.stat_top["wrap"].addWidget(row)
        else:
            self.stat_top["wrap"].addWidget(QLabel("— ไม่มีข้อมูล —"))

       
           
        # ---- map ปุ่ม sidebar -> วิดเจ็ตแท็บ (ไม่ใช้เลข index) ----
        def _orders_seg_items(self):
            # ใช้ฟังก์ชันนี้เป็นแหล่งเดียวของรายการแท็บ
            return [
                ("all", "All orders"),
                ("pending", "Pending"),
                ("dispatch", "Dispatch"),
                ("completed", "Completed"),
                ("cancel", "Cancel"),
            ]

        def _build_orders_segbar(self):
            """แถบแท็บสำหรับกรองคำสั่งซื้อ"""
            bar = QFrame(); bar.setObjectName("segbar")
            bar.setStyleSheet("""
                QFrame#segbar { background:#f0f5f3; border-radius:14px; }
                QPushButton[seg="1"] {
                    background:transparent; border:none; padding:10px 14px; font-weight:700; color:#2a3d33;
                }
                QPushButton[active="1"] {
                    background:white; border:1px solid #d6e4dd; border-radius:12px; color:#0a2b1d;
                }
            """)
            h = QHBoxLayout(bar); h.setContentsMargins(8,8,8,8); h.setSpacing(6)

            self._order_seg_active = getattr(self, "_order_seg_active", "all")
            self._order_seg_btns = {}

            def make_btn(key, label):
                b = QPushButton(label); b.setProperty("seg", "1")
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setProperty("active", "1" if key == self._order_seg_active else "0")
                b.clicked.connect(lambda: self._on_click_order_seg(key))
                self._order_seg_btns[key] = b
                h.addWidget(b)

            for key, label in self._orders_seg_items():
                make_btn(key, label)

            h.addStretch(1)
            return bar

        def _on_click_order_seg(self, key: str):
            self._order_seg_active = key
            # อัปเดตสถานะ active ของปุ่ม
            for k, b in self._order_seg_btns.items():
                b.setProperty("active", "1" if k == key else "0")
                b.style().unpolish(b); b.style().polish(b); b.update()
            # โหลดรายการใหม่ตามแท็บ
            self._refresh_orders()

        def _active_seg_status(self):
            """ให้ _refresh_orders() ใช้แปลงแท็บปัจจุบันเป็นค่ากรองสถานะ"""
            return None if getattr(self, "_order_seg_active", "all") == "all" else self._order_seg_active

        def _bind_sidebar():
            # กันซ้ำถ้าเคย connect มาก่อน
            for btn in (self.btn_dash, self.btn_prod, self.btn_stock, self.btn_order, self.btn_stats):
                try: btn.clicked.disconnect()
                except Exception: pass

            self.btn_dash.clicked.connect(lambda: self.stack.setCurrentWidget(self.tab_dash))
            self.btn_prod.clicked.connect(lambda: self.stack.setCurrentWidget(self.tab_prod))
            self.btn_stock.clicked.connect(lambda: self.stack.setCurrentWidget(self.tab_stock))
            self.btn_order.clicked.connect(lambda: self.stack.setCurrentWidget(self.tab_order))
            self.btn_stats.clicked.connect(lambda: self.stack.setCurrentWidget(self.tab_stats))

        _bind_sidebar()

        


        # แถบควบคุมบนสุด (เหมือนภาพตัวอย่าง)
        ctrl = QFrame(); ctrl.setStyleSheet(f"QFrame{{background:#ffffff;border:1px solid {THEME['border']};border-radius:12px;}}")
        ch = QHBoxLayout(ctrl); ch.setContentsMargins(12,8,12,8); ch.setSpacing(8)

        # segmented tabs (All / Pending / Paid / Shipped / Completed / Cancelled)
        # segmented tabs (All / Pending / Paid / Dispatch / Completed / Cancelled)
        # ====== Segmented Tabs (All / Pending / Dispatch / Completed / Cancel) ======
        def seg_btn(text, key):
            b = QPushButton(text)
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton {
                    background:transparent; border:none; padding:6px 10px; color:#50645b; font-weight:700;
                }
                QPushButton:hover { color:#2c3f36; }
                QPushButton:checked { color:#0a7b50; border-bottom:2px solid #0a7b50; }
            """)
            b.status_key = key
            b.clicked.connect(self._refresh_orders)
            return b

        # ✅ แค่ 5 ปุ่มตามที่ต้องการ
        self.seg_all     = seg_btn("All orders", "all")
        self.seg_pending = seg_btn("Pending",    "pending")
        self.seg_ship    = seg_btn("Dispatch",   "dispatch")
        self.seg_done    = seg_btn("Completed",  "completed")
        self.seg_cancel  = seg_btn("Cancelled",  "cancel")

        self.seg_all.setChecked(True)

        for b in (self.seg_all, self.seg_pending, self.seg_ship, self.seg_done, self.seg_cancel):
            ch.addWidget(b)

        ch.addStretch()



        # date range (From – To)
        # date range (From – To)
        self.date_from = QDateEdit(); self.date_from.setCalendarPopup(True)
        self.date_to   = QDateEdit(); self.date_to.setCalendarPopup(True)

        today = QDate.currentDate()
        self.date_from.setDate(today.addMonths(-1))
        self.date_to.setDate(today)

        # ✅ รูปแบบวัน/เดือน/ปี + เลขอารบิก (PyQt6 ใช้ "en_US" ได้เลย)
        for d in (self.date_from, self.date_to):
            d.setDisplayFormat("dd/MM/yyyy")
            d.setLocale(QLocale("en_US"))                # <-- แทน QLocale(QLocale.English)
            d.setFixedWidth(130)
            d.dateChanged.connect(self._refresh_orders)
            d.dateChanged.connect(self._refresh_statistics)
            cal = d.calendarWidget()
            cal.setFirstDayOfWeek(Qt.DayOfWeek.Monday)


        # ค้นหา (ใช้ self.order_search เดิมถ้ามี)
        self.order_search = QLineEdit(); self.order_search.setPlaceholderText("Search order / name / email")
        self.order_search.setFixedWidth(260)
        self.order_search.setStyleSheet("QLineEdit{border:1px solid #cfd8dc;border-radius:10px;padding:0 10px;height:36px;}")
        self.order_search.textChanged.connect(self._refresh_orders)
        ch.addWidget(self.order_search)

        ov.addWidget(ctrl)

        # รายการ
        self.order_list = QScrollArea(); self.order_list.setWidgetResizable(True); self.order_list.setFrameShape(QFrame.Shape.NoFrame)
        ov.addWidget(self.order_list, 1)

        # ผูกทั้งหมดเข้ากับ content
        content.addWidget(self.stack, 1)

        # ใส่ Sidebar + Content ลง root
        root.addWidget(self.sidebar)
        root.addLayout(content, 1)

        # init
        self._toggle_date_controls()
        self._refresh_summary()
        self._refresh_products()
        self._refresh_stock()
        self._refresh_orders()
        self._refresh_statistics()

    def _toggle_date_controls(self):
        mode = self.mode_combo.currentText()
        self.day_picker.setVisible(mode == "Day")
        self.month_combo.setVisible(mode == "Month")
        self.year_spin.setVisible(mode in ("Month", "Year"))

    # ---------- Helpers UI ----------
    def _switch_tab(self, idx:int):
        self.stack.setCurrentIndex(idx)

    def _kpi_card(self, title_text:str) -> QFrame:
        card = QFrame(); card.setStyleSheet(f"QFrame{{background:#ffffff;border:1px solid {THEME['border']};border-radius:12px;}}")
        v = QVBoxLayout(card); v.setContentsMargins(12,10,12,10)
        t = QLabel(title_text); t.setStyleSheet(f"color:{THEME['muted']};font-weight:700;")
        val = QLabel("0.00 บาท"); val.setStyleSheet(f"font-size:18px;font-weight:800;color:{THEME['text']};")
        v.addWidget(t); v.addWidget(val)
        card.value_label = val
        return card

    def _table_box(self, title, headers=("หัวข้อ","ค่า")):
        frame = QFrame(); frame.setStyleSheet(f"QFrame{{background:#ffffff;border:1px solid {THEME['border']};border-radius:12px;}}")
        box = {"frame": frame}
        v = QVBoxLayout(frame); v.setContentsMargins(10,10,10,10)
        # เดิม: v.addWidget(QLabel(f"<b>{title}</b>"))
        title_lbl = QLabel(f"<span style='font-weight:800; font-size:18px'>{title}</span>")
        title_lbl.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(title_lbl)
        wrap = QVBoxLayout(); v.addLayout(wrap)
        box["wrap"] = wrap
        box["headers"] = headers
        return box


    def _clear_v(self, layout):
        while True:
            it = layout.takeAt(0)
            if not it: break
            w = it.widget()
            if w: w.deleteLater()

    def _row2(self, left, right) -> QWidget:
        row = QFrame(); row.setStyleSheet("QFrame{background:#fafafa;border:1px solid #ececec;border-radius:8px;}")
        h = QHBoxLayout(row); h.setContentsMargins(8,6,8,6)
        a = QLabel(str(left)); b = QLabel(str(right)); b.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        h.addWidget(a); h.addStretch(); h.addWidget(b)
        return row

    
    def _toggle_date_controls(self):
        mode = self.mode_combo.currentText()
        self.day_picker.setVisible(mode=="Day")
        self.month_combo.setVisible(mode=="Month")
        self.year_spin.setVisible(mode in ("Month","Year"))
        # --- หลังสร้าง day_picker / month_combo / year_spin เสร็จแล้ว ---
        self.mode_combo.currentIndexChanged.connect(self._refresh_statistics)
        self.day_picker.dateChanged.connect(self._refresh_statistics)
        self.month_combo.currentIndexChanged.connect(self._refresh_statistics)
        self.year_spin.valueChanged.connect(self._refresh_statistics)

    # ---------- SUMMARY ----------
    def _iter_orders(self):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("SELECT id, COALESCE(created_at,''), COALESCE(total,0), COALESCE(status,'pending') FROM orders")
        rows = c.fetchall(); conn.close()
        return rows  # id, created_at(str), total(gross), status


    def _status_allowed(self):
        # ถ้ายังมีคอมโบฯ อยู่ (เผื่ออนาคต) ก็ใช้, ถ้าไม่มีก็คืน None = ไม่กรอง
        if hasattr(self, "order_status_filter"):
            s = self.order_status_filter.currentText()
            if s == "all":
                return None
            if s == "dispatch":
                return {"dispatch", "shipped"}
            if s == "completed":
                return {"completed", "done"}
            return {s}
        return None


    def _orders_in_period(self):
        mode = self.mode_combo.currentText()
        chosen_date = self.day_picker.date().toPyDate()
        m = self.month_combo.currentIndex() + 1
        y = self.year_spin.value()

        res = []
        for oid, created, total, status in self._iter_orders():
            # แปลงเวลาแบบยืดหยุ่น
            dt = None
            try:
                dt = datetime.strptime(created, "%d/%m/%Y %H:%M")
            except Exception:
                try:
                    dt = datetime.fromisoformat(created)
                except Exception:
                    continue

            if mode == "Day"   and dt.date() == chosen_date: res.append((oid, dt, float(total)))
            if mode == "Month" and (dt.year == y and dt.month == m): res.append((oid, dt, float(total)))
            if mode == "Year"  and dt.year == y: res.append((oid, dt, float(total)))
        return res  # [(id, dt, total_gross), ...]


    def _category_sum(self, order_ids):
        if not order_ids: return {}
        q = ",".join(["?"]*len(order_ids))
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()

        # subtotal ต่อไอเท็ม + ประเภทจาก products (ถ้าไม่มีให้ '-')
        c.execute(f"""
            SELECT 
                oi.order_id,
                COALESCE(NULLIF(p.category,''), '-') AS cat,
                COALESCE(oi.qty,0) * COALESCE(oi.price,0) AS sub
            FROM order_items oi
            LEFT JOIN products p ON p.id = oi.product_id
            WHERE oi.order_id IN ({q})
        """, order_ids)
        rows = c.fetchall()

        # total รวม VAT ต่อออเดอร์ (ใช้ตรง ๆ จาก orders.total)
        c.execute(f"SELECT id, COALESCE(total,0) FROM orders WHERE id IN ({q})", order_ids)
        order_totals = dict(c.fetchall())
        conn.close()

        per_order_cat, per_order_sum = {}, {}
        for oid, cat, sub in rows:
            cat = cat or "-"
            per_order_cat.setdefault(oid, {}).setdefault(cat, 0.0)
            per_order_cat[oid][cat] += float(sub or 0.0)
            per_order_sum[oid] = per_order_sum.get(oid, 0.0) + float(sub or 0.0)

        cat_gross = {}
        for oid, cat_map in per_order_cat.items():
            S = per_order_sum.get(oid, 0.0)
            T = float(order_totals.get(oid, 0.0))  # รวม VAT แล้ว
            if S <= 0: 
                continue
            for cat, s in cat_map.items():
                part = T * (s / S)  # กระจายตามสัดส่วน
                cat_gross[cat] = cat_gross.get(cat, 0.0) + part

        # ปัด 2 ตำแหน่ง
        for k in list(cat_gross.keys()):
            cat_gross[k] = round(cat_gross[k] + 1e-8, 2)
        return cat_gross  # dict[category] = gross (VAT included)


    def _refresh_summary(self):
        # 1) KPI: วันนี้ / เดือนนี้ / รวมทั้งหมด (ใช้ orders.total ซึ่งรวม VAT แล้ว)
        today_key = date.today().strftime("%Y-%m-%d")
        month_key = date.today().strftime("%Y-%m")
        sum_all = sum_today = sum_month = 0.0

        for _, created, total, _ in self._iter_orders():
            # แปลงวันที่แบบยืดหยุ่น
            dt = None
            try:
                dt = datetime.strptime(created, "%d/%m/%Y %H:%M")
            except Exception:
                try:
                    dt = datetime.fromisoformat(created)
                except Exception:
                    continue

            t = float(total or 0.0)
            sum_all += t
            if dt.strftime("%Y-%m-%d") == today_key: sum_today += t
            if dt.strftime("%Y-%m")    == month_key: sum_month += t

        self.kpi_today.value_label.setText(f"{sum_today:,.2f} บาท")
        self.kpi_month.value_label.setText(f"{sum_month:,.2f} บาท")
        self.kpi_total.value_label.setText(f"{sum_all:,.2f} บาท")

        # 2) เลือกช่วงปัจจุบัน
        selected = self._orders_in_period()
        order_ids = [x[0] for x in selected]

        # 3) Breakdown ตามประเภท (ผลรวมควรใกล้/เท่ากับผลรวมใน selected)
        cat_sums = self._category_sum(order_ids)
        self._clear_v(self.cat_box["wrap"])
        self.cat_box["wrap"].addWidget(self._row2("ประเภท","ยอด (บาท)"))
        if cat_sums:
            for k, v in sorted(cat_sums.items(), key=lambda x: x[0].lower()):
                self.cat_box["wrap"].addWidget(self._row2(k, f"{v:,.2f}"))
        else:
            lab = QLabel("— ไม่มีข้อมูล —"); lab.setStyleSheet("color:#777;")
            self.cat_box["wrap"].addWidget(lab)

        # 4) สรุปตามช่วงเวลา
        self._clear_v(self.period_box["wrap"])
        mode = self.mode_combo.currentText()
        if mode == "Day":
            rows = sorted([(dt.strftime("%H:%M"), total) for _, dt, total in selected], key=lambda x:x[0])
        elif mode == "Month":
            dsum = {}
            for _, dt, total in selected:
                key = dt.strftime("%Y-%m-%d"); dsum[key] = dsum.get(key, 0.0) + float(total)
            rows = sorted(dsum.items(), key=lambda x:x[0], reverse=True)
        else:  # Year
            msum = {}
            for _, dt, total in selected:
                key = dt.strftime("%Y-%m"); msum[key] = msum.get(key, 0.0) + float(total)
            rows = sorted(msum.items(), key=lambda x:x[0], reverse=True)

        self.period_box["wrap"].addWidget(self._row2(self.period_box["headers"][0], self.period_box["headers"][1]))
        if rows:
            for a, b in rows:
                self.period_box["wrap"].addWidget(self._row2(a, f"{float(b):,.2f}"))
        else:
            lab = QLabel("— ไม่มีข้อมูล —"); lab.setStyleSheet("color:#777;")
            self.period_box["wrap"].addWidget(lab)

    
    # ===== Helper: รวมยอดขายตามประเภทสินค้า (รวม VAT) =====
    def _sum_by_category_vat(self, dfrom, dto):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""
            SELECT COALESCE(p.category, '-') AS cat,
                   SUM(oi.qty * oi.price) AS net_sum
            FROM order_items oi
            JOIN products p ON p.id = oi.product_id
            JOIN orders   o ON o.id = oi.order_id
            WHERE DATE(o.created_at) BETWEEN ? AND ?
              AND o.status IN ('paid','completed','shipped')   -- ปรับได้ตามสถานะที่นับยอด
            GROUP BY cat
            ORDER BY cat
        """, (dfrom.strftime("%Y-%m-%d"), dto.strftime("%Y-%m-%d")))
        rows = c.fetchall()
        conn.close()

        # แปลงเป็นยอด (รวม VAT) ให้ตรงกับการ์ดด้านบน
        result = []
        for cat, net in rows:
            net = net or 0.0
            gross = round(net * (1.0 + VAT_RATE), 2)
            result.append((cat or '-', gross))
        return result
   
    # ---------- PRODUCTS ----------
    def _refresh_products(self):
        cont = QWidget(); lay = QVBoxLayout(cont); lay.setContentsMargins(0,0,0,0); lay.setSpacing(8)
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""SELECT id,name,price,COALESCE(category,''),COALESCE(stock,0) FROM products ORDER BY id DESC""")
        rows = c.fetchall(); conn.close()

        header = self._row2("สินค้า", "ราคา / สต็อก"); lay.addWidget(header)
        if not rows:
            lab = QLabel("ยังไม่มีสินค้า"); lab.setStyleSheet("color:#777;")
            lay.addWidget(lab)
        else:
            for pid, name, price, cat, stock in rows:
                row = QFrame()
                row.setStyleSheet("""
                    QFrame {
                        background: transparent;
                        border: none;
                    }
                    QFrame:hover {
                        background: rgba(10,123,80,0.05);
                        border-radius: 8px;
                    }
                """)

                h = QHBoxLayout(row)
                h.setContentsMargins(6, 4, 6, 4)
                h.setSpacing(12)

                # ====== รูปภาพสินค้า ======
                conn2 = sqlite3.connect(DB_NAME); c2 = conn2.cursor()
                c2.execute("SELECT COALESCE(image_path,'') FROM products WHERE id=?", (pid,))
                img_path = (c2.fetchone() or [""])[0]
                conn2.close()

                pic = QLabel(); pic.setFixedSize(44, 44); pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
                pic.setPixmap(make_thumb(img_path, size=44, radius=10))
                h.addWidget(pic)

                # ====== ชื่อ + หมวด ======
                name_lbl = QLabel(f"{name}  <span style='color:#6c7b75'>[{cat or '-'}]</span>")
                name_lbl.setTextFormat(Qt.TextFormat.RichText)
                h.addWidget(name_lbl, 1)

                # ====== ราคา/สต็อก ======
                h.addWidget(QLabel(f"{price:,.2f} บาท / คงเหลือ {int(stock)}"))

                # ====== ปุ่ม ======
                b_edit = QPushButton("Edit"); b_del = QPushButton("Delete")
                for b in (b_edit, b_del):
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.setStyleSheet("QPushButton{background:#edf7f1;border:1px solid #bcd9c8;border-radius:10px;padding:4px 10px;font-weight:700;}QPushButton:hover{background:#e0f3e8;}")
                b_edit.clicked.connect(lambda _, x=pid: self._edit_product(x))
                b_del.clicked.connect(lambda _, x=pid: self._delete_product(x))
                h.addWidget(b_edit); h.addWidget(b_del)

                lay.addWidget(row)

        lay.addStretch()
        self.prod_list.setWidget(cont)

    # ---------- STOCK ----------
    def _refresh_stock(self):
        cont = QWidget()
        lay = QVBoxLayout(cont)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        
        # ดึงรูปด้วยใน SELECT
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""
            SELECT id, name, COALESCE(stock,0), COALESCE(image_path,'')
            FROM products
            ORDER BY name COLLATE NOCASE ASC
        """)
        rows = c.fetchall()
        conn.close()

        lay.addWidget(self._row2("สินค้า", "สต็อก"))
        if not rows:
            lab = QLabel("— ไม่มีรายการสินค้า —")
            lab.setStyleSheet("color:#777;")
            lay.addWidget(lab)
        else:
            for pid, name, stock, img_path in rows:
                row = QFrame()
                row.setStyleSheet("""
                    QFrame {
                        background: transparent;
                        border: none;
                    }
                    QFrame:hover {
                        background: rgba(10,123,80,0.05);
                        border-radius: 8px;
                    }
                """)

                h = QHBoxLayout(row)
                h.setContentsMargins(10, 8, 10, 8)
                h.setSpacing(8)

                # ✅ รูปสินค้า (thumbnail)
                pic = QLabel()
                pic.setFixedSize(44, 44)
                pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
                pic.setPixmap(make_thumb(img_path, size=44, radius=10))
                h.addWidget(pic)

                # ชื่อสินค้า
                name_lbl = QLabel(name)
                h.addWidget(name_lbl)
                h.addStretch()

                # จำนวนคงเหลือ
                h.addWidget(QLabel(f"{int(stock)}"))

                # ปุ่มปรับสต็อก
                b_minus = QPushButton("–")
                b_plus  = QPushButton("+")
                b_set   = QPushButton("Set…")
                for b in (b_minus, b_plus, b_set):
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.setStyleSheet("QPushButton{background:#edf7f1;border:1px solid #bcd9c8;border-radius:8px;padding:4px 10px;}")
                b_minus.clicked.connect(lambda _, x=pid: self._change_stock(x, -1))
                b_plus.clicked.connect(lambda _, x=pid: self._change_stock(x, +1))
                b_set.clicked.connect(lambda _, x=pid: self._set_stock_dialog(x))
                h.addWidget(b_minus); h.addWidget(b_plus); h.addWidget(b_set)

                lay.addWidget(row)

        lay.addStretch()
        self.stock_list.setWidget(cont)

    def _change_stock(self, pid:int, delta:int):
        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("UPDATE products SET stock = MAX(0, COALESCE(stock,0) + ?) WHERE id=?", (delta, pid))
            conn.commit(); conn.close()
            self._refresh_stock(); self._refresh_products()
        except Exception as ex:
            QMessageBox.critical(self, "ผิดพลาด", str(ex))

    def _set_stock_dialog(self, pid:int):
        from PyQt6.QtWidgets import QInputDialog
        ok, val = QInputDialog.getInt(self, "ตั้งสต็อก", "จำนวนใหม่:", 0, 0, 1000000, 1)
        if not ok: return
        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("UPDATE products SET stock=? WHERE id=?", (int(val), pid))
            conn.commit(); conn.close()
            self._refresh_stock(); self._refresh_products()
        except Exception as ex:
            QMessageBox.critical(self, "ผิดพลาด", str(ex))

    # ---------- ORDERS ----------
    def _active_seg_status(self) -> str:
        for b in (self.seg_all, self.seg_pending, self.seg_ship, self.seg_done, self.seg_cancel):
            if b.isChecked():
                return b.status_key
        return "all"


    def _refund_order(self, oid: int):
    # ยืนยันก่อนยกเลิก/คืนเงิน
        ok = QMessageBox.question(
            self, "Confirm",
            f"Refund / Cancel order #{oid} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if ok != QMessageBox.StandardButton.Yes:
            return

        # เปลี่ยนสถานะเป็น cancel (หรือจะใช้ 'refunded' ถ้าคุณมีสถานะนี้ในระบบ)
        self._update_order_status(oid, "cancel")

        # รีเฟรชตารางออเดอร์ให้เห็นผลทันที
        self._refresh_orders()


    def _message_buyer(self, email:str):
        QMessageBox.information(self, "Message", f"ติดต่อผู้ซื้อที่: {email or '-'}")

    def _order_row_card(self, rec):
        """rec: (oid, rno, created, cname, email, total, status, pay_method)"""
        oid, rno, created, cname, email, total, status, pay_method = rec

        # ดึงที่อยู่
        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("SELECT COALESCE(address_full,'') FROM orders WHERE id=?", (oid,))
            address = (c.fetchone() or [""])[0]
            conn.close()
        except Exception:
            address = ""

        row = QFrame()
        row.setStyleSheet("""
            QFrame { background:#f6f8f7; border:1px solid #e3e8e5; border-radius:12px; }
            QFrame:hover { background:#eef4f1; border-color:#d5e4dc; }
        """)
        h = QHBoxLayout(row)
        h.setContentsMargins(12,8,12,8)
        h.setSpacing(0)

        # -------- Column 1: Id / Name --------
        col1 = QWidget(); c1 = QHBoxLayout(col1)
        c1.setContentsMargins(8,0,8,0)
        dot = QLabel("●"); dot.setStyleSheet("color:#0aa15a;font-size:12px;")
        idlbl = QLabel(f"#{rno or oid}"); idlbl.setStyleSheet("color:#2c3f36;font-weight:800;")
        name = QLabel(cname or "-")
        for w in (dot, idlbl, name): c1.addWidget(w)
        h.addWidget(col1, 2)

        # -------- Column 2: Address --------
        addr = QLabel(address or "-"); addr.setToolTip(address or "-")
        addr.setStyleSheet("padding:0 8px;")
        h.addWidget(addr, 2)

        # -------- Column 3: Date --------
        date_lbl = QLabel(created or "-")
        date_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_lbl.setStyleSheet("padding:0 8px;")
        h.addWidget(date_lbl, 1)

      # -------- Column 4: Price --------
        order_id = oid
        try:
            # ใช้ฟังก์ชันคำนวณรวม VAT ถ้ามี (ตามที่เราเพิ่มไว้ก่อนหน้า)
            _, _, grand = calc_totals_incl_vat(order_id)
            price_text = fmt_thb(grand)
        except Exception:
            # fallback: ใช้ total จาก DB
            price_text = fmt_thb(total)

        price_lbl = QLabel(price_text)
        price_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        price_lbl.setStyleSheet("font-weight:800;padding:0 8px;")
        h.addWidget(price_lbl, 1)


        # -------- Column 5: Status --------
        stat = make_status_pill(status or "pending")
        stat.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h.addWidget(stat, 1)

        # -------- Column 6: Action --------
        action = QPushButton("⚙")
        action.setCursor(Qt.CursorShape.PointingHandCursor)
        action.setStyleSheet("QPushButton{border:none;background:transparent;font-size:16px;padding:2px 6px;}")
        menu = QMenu(action)
        view = QAction("View details", action); view.triggered.connect(lambda: self._open_order_detail(oid))
        menu.addAction(view)
        menu.addSeparator()
        for s in ["pending","dispatch","completed","cancel"]:
            act = QAction(f"Set status: {s}", action)
            act.triggered.connect(lambda _, x=oid, st=s: self._update_order_status(x, st))
            menu.addAction(act)
        action.setMenu(menu)
        h.addWidget(action, 1, Qt.AlignmentFlag.AlignCenter)

        return row


    def _refresh_orders(self):
        from datetime import datetime  # ให้ชัวร์ว่ามีในสโคป

        # --- ค่าจากคอนโทรล ---
        kw = (self.order_search.text() or "").strip().lower() if hasattr(self, "order_search") else ""
        seg = self._active_seg_status() if hasattr(self, "_active_seg_status") else "all"
        dfrom = self.date_from.date().toPyDate() if hasattr(self, "date_from") else None
        dto   = self.date_to.date().toPyDate()   if hasattr(self, "date_to")   else None

        cont = QWidget()
        lay  = QVBoxLayout(cont)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(8)

        # --- (ถ้ามีหัวคอลัมน์อยู่แล้วข้ามส่วนนี้ได้) ---
        head = QFrame(); hh = QHBoxLayout(head); hh.setContentsMargins(12,6,12,6)
        for txt, w in [("Id / Name",2), ("Address",2), ("Date",1), ("Price",0), ("Status",0), ("Action",0)]:
            lab = QLabel(f"<b>{txt}</b>"); lab.setStyleSheet("color:#60756c;")
            hh.addWidget(lab, w)
        lay.addWidget(head)

        # --- ดึงข้อมูลทั้งหมด ---
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT id, COALESCE(receipt_no,''), COALESCE(created_at,''),
                COALESCE(customer_name,''), COALESCE(customer_email,''),
                COALESCE(total,0), COALESCE(status,'pending'), COALESCE(pay_method,'-')
            FROM orders
            ORDER BY id DESC
        """)
        all_rows = c.fetchall(); conn.close()

        # --- กรอง + map สถานะ + รวม address สำหรับค้นหา ---
        rows = []
        for rec in all_rows:
            oid, rno, created, cname, email, total, status, pay_method = rec

            # map db -> ui (ให้ตรงแท็บ)
            st_ui = {"shipped": "dispatch", "done": "completed"}.get(
                (status or "pending").lower(), (status or "pending").lower()
            )
            if seg != "all" and st_ui != seg:
                continue

            # ดึงที่อยู่มาใช้ร่วมค้นหา
            addr = ""
            try:
                conn = sqlite3.connect(DB_NAME); c = conn.cursor()
                c.execute("SELECT COALESCE(address_full,'') FROM orders WHERE id=?", (oid,))
                addr = (c.fetchone() or [""])[0]
                conn.close()
            except Exception:
                pass

            # keyword: receipt/name/email/address
            line = f"{rno} {cname} {email} {addr}".lower()
            if kw and kw not in line:
                continue

            # date range
            if created:
                try:
                    dt = datetime.strptime(created, "%d/%m/%Y %H:%M").date()
                except Exception:
                    try:
                        dt = datetime.fromisoformat(created).date()
                    except Exception:
                        dt = None
                if dfrom and dt and dt < dfrom: continue
                if dto   and dt and dt > dto:   continue

            rows.append(rec)

        # --- แบ่งหน้า ---
        total_items = len(rows)
        start = getattr(self, "order_page", 0) * getattr(self, "order_page_size", 6)
        end   = min(start + getattr(self, "order_page_size", 6), total_items)
        page_rows = rows[start:end]

        # --- วาดแถว ---
        for rec in page_rows:
            lay.addWidget(self._order_row_card(rec))

        # --- Footer: Showing x–y of N + ปุ่ม ‹ › ---
        footer = QHBoxLayout(); footer.setContentsMargins(12,6,12,6)
        label = QLabel(f"Showing {start+1:02d}–{end:02d} of {total_items}")
        footer.addWidget(label); footer.addStretch()
        prevb = QPushButton("‹"); nextb = QPushButton("›")
        for b in (prevb, nextb):
            b.setFixedSize(28,28)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet("QPushButton{border:1px solid #dfe7e1;border-radius:6px;background:#fff;}")
        footer.addWidget(prevb); footer.addWidget(nextb)
        wrap = QWidget(); wrap.setLayout(footer)
        lay.addWidget(wrap)

        def _go(delta):
            page_size = getattr(self, "order_page_size", 6)
            max_page = max(0, (total_items - 1) // page_size)
            npg = max(0, min(getattr(self, "order_page", 0) + delta, max_page))
            if npg != getattr(self, "order_page", 0):
                self.order_page = npg
                self._refresh_orders()

        prevb.clicked.connect(lambda: _go(-1))
        nextb.clicked.connect(lambda: _go(+1))

        lay.addStretch()
        self.order_list.setWidget(cont)

            
    def _open_order_detail(self, order_id:int):
        dlg = OrderDetailDialog(order_id, parent=self)
        dlg.exec()
        # เผื่อมีการแนบสลิปหรือเปลี่ยนสถานะ ให้รีเฟรชรายการ
        self._refresh_orders()
    
    def _fetch_order_header(self, order_id:int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT id, COALESCE(receipt_no,''), COALESCE(created_at,''), 
                COALESCE(customer_name,''), COALESCE(phone,''),           -- << แก้บรรทัดนี้
                COALESCE(address_full,''), COALESCE(customer_email,''), 
                COALESCE(total,0), COALESCE(status,'pending'), 
                COALESCE(pay_method,'-'), COALESCE(slip_path,'')
            FROM orders WHERE id=?
        """, (order_id,))
        row = c.fetchone()
        conn.close()
        return row


    def _fetch_order_items(self, order_id:int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT 
                COALESCE(oi.name, p.name, '') AS name,
                COALESCE(oi.qty,0),
                COALESCE(oi.price,0),
                COALESCE(oi.qty,0)*COALESCE(oi.price,0) AS subtotal
            FROM order_items oi
            LEFT JOIN products p ON p.id = oi.product_id
            WHERE oi.order_id = ?
            ORDER BY oi.id ASC
        """, (order_id,))
        rows = c.fetchall()
        conn.close()
        return rows


    def _update_slip_path(self, order_id:int, path:str):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("UPDATE orders SET slip_path=? WHERE id=?", (path, order_id))
        conn.commit(); conn.close()

    def _update_order_status(self, oid:int, status:str):
        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("UPDATE orders SET status=? WHERE id=?", (status, oid))
            conn.commit(); conn.close()
            QMessageBox.information(self, "สำเร็จ", f"อัปเดตสถานะเป็น {status}")
            self._refresh_orders(); self._refresh_summary()
        except Exception as ex:
            QMessageBox.critical(self, "ผิดพลาด", str(ex))

    def _order_ids_in_range(self):
        """คืน list ของ order_id ที่อยู่ในช่วง date_from–date_to (รวมปลายทาง)"""
        from datetime import datetime
        dfrom = self.date_from.date().toPyDate() if hasattr(self, "date_from") else None
        dto   = self.date_to.date().toPyDate()   if hasattr(self, "date_to")   else None

        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""SELECT id, COALESCE(created_at,''), COALESCE(status,'pending') FROM orders""")
        res = []
        for oid, created, status in c.fetchall():
            dt = None
            if created:
                try:    dt = datetime.strptime(created, "%d/%m/%Y %H:%M").date()
                except: 
                    try: dt = datetime.fromisoformat(created).date()
                    except: dt = None
            ok = True
            if dfrom and dt and dt < dfrom: ok = False
            if dto   and dt and dt > dto:   ok = False
            if ok: res.append((oid, (status or "pending").lower()))
        conn.close()
        return res  # [(id, status), ...]

    def _refresh_statistics(self):
        """คำนวณ KPI + ตารางสรุป ใช้ช่วงวันที่เดียวกับ Order History และรวม VAT 7%"""
        VAT = 0.07
        # --- เลือกออเดอร์ตามช่วง ---
        rows = self._order_ids_in_range()
        order_ids = [oid for oid, _ in rows]

        # --- นับสถานะ (map ให้ตรงกับ UI) ---
        def m(status):
            return {"shipped":"dispatch","done":"completed"}.get(status, status)
        status_count = {"pending":0,"dispatch":0,"completed":0,"cancel":0}
        for _, st in rows:
            status_count[m(st)] = status_count.get(m(st),0) + 1
        total_orders = len(order_ids)

        # --- ยอดขายจาก order_items (ปลอดภัยกว่า total ในตาราง orders) ---
        rev_ex = 0.0
        if order_ids:
            q = ",".join(["?"]*len(order_ids))
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute(f"""SELECT COALESCE(qty,0)*COALESCE(price,0)
                        FROM order_items WHERE order_id IN ({q})""", order_ids)
            for (sub,) in c.fetchall():
                rev_ex += float(sub or 0.0)
            conn.close()
        vat = round(rev_ex*VAT,2); rev_incl = round(rev_ex+vat,2)

        # --- KPI ---
        # --- KPI (อัปเดตเฉพาะเมื่อมีการสร้างกล่อง KPI) ---
        if hasattr(self, "kpi_rev"):
            self.kpi_rev.value_label.setText(f"{rev_incl:,.2f} บาท")
            self.kpi_cnt.value_label.setText(f"{total_orders:,} รายการ")
            self.kpi_avg.value_label.setText(f"{(rev_incl/total_orders) if total_orders else 0.0:,.2f} บาท")
            self.kpi_rate.value_label.setText(f"{(status_count.get('completed',0)*100/total_orders) if total_orders else 0.0:.1f} %")




        # --- ตาราง: Top 5 สินค้าตามยอดขาย ---
        self._clear_v(self.stat_top["wrap"])
        self.stat_top["wrap"].addWidget(self._row2(self.stat_top["headers"][0], self.stat_top["headers"][1]))

        if order_ids:
            q = ",".join(["?"]*len(order_ids))
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute(f"""
                SELECT 
                    COALESCE(oi.name, p.name, '') AS nm,
                    SUM(COALESCE(oi.qty,0))                 AS qty,          -- จำนวนชิ้นรวม
                    SUM(COALESCE(oi.qty,0)*COALESCE(oi.price,0)) AS rev,     -- ยอดเงินรวม
                    COALESCE(p.image_path,'')               AS img
                FROM order_items oi
                LEFT JOIN products p ON p.id = oi.product_id
                WHERE oi.order_id IN ({q})
                GROUP BY nm, img
                ORDER BY qty DESC, rev DESC
                LIMIT 5
            """, order_ids)
            rows = c.fetchall(); conn.close()

            from PyQt6.QtWidgets import QWidget, QHBoxLayout

            for nm, qty, rev, img in rows:
                row = QFrame()
                row.setStyleSheet("QFrame{background:#f9fcfa;border:1px solid #e2efe7;border-radius:10px;}")
                h = QHBoxLayout(row); h.setContentsMargins(10,6,10,6); h.setSpacing(10)

                # รูปสินค้า (thumbnail 44px มุมโค้ง 10)
                pic = QLabel(); pic.setFixedSize(44,44); pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
                try:
                    pm = make_thumb(img, size=44, radius=10)
                    pic.setPixmap(pm)
                except Exception:
                    pass
                h.addWidget(pic)

                # ชื่อ + บรรทัดย่อย "ขายไป X ชิ้น"
                name_box = QVBoxLayout(); name_box.setSpacing(0)
                name_lbl = QLabel(nm or "-"); name_lbl.setStyleSheet("font-weight:700;")
                sub_lbl  = QLabel(f"ขายไป {int(qty)} ชิ้น"); sub_lbl.setStyleSheet("color:#60756c;")
                wrap_w = QWidget(); wrap_w.setLayout(name_box)
                name_box.addWidget(name_lbl); name_box.addWidget(sub_lbl)
                h.addWidget(wrap_w, 1)

                # ยอดเงินรวม (ขวา)
                val_lbl = QLabel(f"{float(rev):,.2f}")
                val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                val_lbl.setStyleSheet("font-weight:800;")
                h.addWidget(val_lbl, 0)

                self.stat_top["wrap"].addWidget(row)

            if not rows:
                self.stat_top["wrap"].addWidget(QLabel("— ไม่มีข้อมูล —"))
        else:
            self.stat_top["wrap"].addWidget(QLabel("— ไม่มีข้อมูล —"))

        self._clear_v(self.stat_cat["wrap"])
        self.stat_cat["wrap"].addWidget(self._row2("หมวดสินค้า", "ยอดขายรวม (บาท)"))

        cat_sums = self._category_sum(order_ids) # เรียกใช้ฟังก์ชันคำนวณที่มีอยู่แล้ว
        if cat_sums:
            for cat, total in sorted(cat_sums.items(), key=lambda x: x[1], reverse=True):
                # ตกแต่งชื่อหมวดให้มี Emoji
                display_name = {
                    "drink": "🍵 เครื่องดื่มและผงชา",
                    "dessert": "🍰 ขนมและเบเกอรี่",
                    "tool": "🛠️ อุปกรณ์ชงชา"
                }.get(cat.lower(), cat)
                
                row = self._row2(display_name, f"{total:,.2f}")
                row.setStyleSheet("QFrame{background:#f0f7f4; border-radius:8px; margin:2px;}")
                self.stat_cat["wrap"].addWidget(row)
        else:
            self.stat_cat["wrap"].addWidget(QLabel("— ไม่มีข้อมูลหมวดสินค้า —"))

    # ---------- CRUD Products ----------
    def _add_product(self):
        dlg = ProductEditDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.data
            try:
                conn = sqlite3.connect(DB_NAME); c = conn.cursor()
                c.execute(
                    """INSERT INTO products(name,price,image_path,category,detail,stock)
                       VALUES(?,?,?,?,?,?)""",
                    (d["name"], d["price"], d["image_path"], d["category"], d["detail"], d["stock"])
                )
                conn.commit(); conn.close()
                QMessageBox.information(self, "สำเร็จ", "เพิ่มสินค้าแล้ว")
                self._refresh_products(); self._refresh_stock()
            except Exception as ex:
                QMessageBox.critical(self, "ผิดพลาด", str(ex))

    def _edit_product(self, pid:int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""SELECT id,name,price,image_path,category,detail,COALESCE(stock,0)
                    FROM products WHERE id=?""", (pid,))
        row = c.fetchone(); conn.close()
        if not row:
            QMessageBox.warning(self, "ไม่พบ", "สินค้าไม่อยู่แล้ว"); return
        _,name,price,image,cat,det,stock = row

        dlg = ProductEditDialog(self, {
            "name": name,
            "price": float(price),
            "image_path": image or "",
            "category": cat or "",
            "detail": det or "",
            "stock": int(stock),
        })
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.data
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("""UPDATE products
                            SET name=?, price=?, image_path=?, category=?, detail=?, stock=?
                        WHERE id=?""",
                    (d["name"], d["price"], d["image_path"], d["category"], d["detail"], d["stock"], pid))
            conn.commit(); conn.close()
            QMessageBox.information(self, "สำเร็จ", "บันทึกสินค้าแล้ว")
            self._refresh_products(); self._refresh_stock()


    def _delete_product(self, pid:int):
        if QMessageBox.question(self, "ยืนยัน", "ลบสินค้านี้หรือไม่?") != QMessageBox.StandardButton.Yes:
            return
        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("DELETE FROM products WHERE id=?", (pid,))
            conn.commit(); conn.close()
            QMessageBox.information(self, "สำเร็จ", "ลบสินค้าแล้ว")
            self._refresh_products(); self._refresh_stock()
        except Exception as ex:
            QMessageBox.critical(self, "ผิดพลาด", str(ex))

class OrderDetailDialog(QDialog):
    def __init__(self, order_id:int, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.setWindowTitle(f"Order detail #{order_id}")
        self.setMinimumSize(860, 560)

        self.app = parent.app if hasattr(parent, "app") else None
        lay = QGridLayout(self); lay.setContentsMargins(16,16,16,16); lay.setHorizontalSpacing(16); lay.setVerticalSpacing(10)

        # ===== ดึงข้อมูล
        header = parent._fetch_order_header(order_id)
        if not header:
            QMessageBox.warning(self, "Not found", "ไม่พบข้อมูลออเดอร์")
            self.reject(); return

        (oid, rno, created, cname, cphone, addr, email, total, status, pay_m, slip_path) = header

        # ===== ฝั่งซ้าย: ข้อมูลผู้ซื้อ + ออเดอร์
        def vlabel(title, value):
            box = QFrame(); vb = QVBoxLayout(box); vb.setContentsMargins(0,0,0,0); vb.setSpacing(2)
            t = QLabel(f"<b>{title}</b>"); t.setStyleSheet("color:#60756c;")
            v = QLabel(value or "-"); v.setStyleSheet("font-size:14px;")
            v.setWordWrap(True)
            vb.addWidget(t); vb.addWidget(v)
            return box

        lay.addWidget(vlabel("Receipt / Order No.", rno or f"#{oid}"), 0, 0, 1, 2)
        lay.addWidget(vlabel("ชื่อผู้ซื้อ", cname), 1, 0, 1, 1)
        lay.addWidget(vlabel("เบอร์โทร", cphone), 1, 1, 1, 1)
        lay.addWidget(vlabel("อีเมล", email), 2, 0, 1, 1)
        lay.addWidget(vlabel("วันที่สั่ง", created), 2, 1, 1, 1)
        lay.addWidget(vlabel("ที่อยู่จัดส่ง", addr), 3, 0, 1, 2)
        lay.addWidget(vlabel("วิธีชำระเงิน", pay_m), 4, 0, 1, 1)
        lay.addWidget(vlabel("สถานะ", status.capitalize()), 4, 1, 1, 1)

        # ===== ตารางสินค้า
        self.tbl = QTableWidget(0, 4, self)
        self.tbl.setHorizontalHeaderLabels(["สินค้า", "จำนวน", "ราคา/หน่วย", "รวม"])
        self.tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in (1, 2, 3):
            self.tbl.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self.tbl, 5, 0, 1, 2)

        items = parent._fetch_order_items(order_id)
        self.tbl.setRowCount(len(items))

        # ✅ คำนวณ subtotal จากทุกแถว (ไม่รวม VAT)
        subtotal = 0.0
        for r, (name, qty, price, sub) in enumerate(items):
            qty   = int(qty or 0)
            price = float(price or 0.0)
            # ถ้า DB มีคอลัมน์ subtotal ก็ใช้เลย ไม่งั้นคูณเอง
            line_total = float(sub) if sub is not None else qty * price
            subtotal += line_total

            self.tbl.setItem(r, 0, QTableWidgetItem(name or "-"))
            self.tbl.setItem(r, 1, QTableWidgetItem(str(qty)))
            self.tbl.setItem(r, 2, QTableWidgetItem(f"฿{price:,.2f}"))
            self.tbl.setItem(r, 3, QTableWidgetItem(f"฿{line_total:,.2f}"))

        # ✅ สรุปยอดด้านล่าง (รวม VAT 7%)
        vat_rate = 0.07
        vat   = round(subtotal * vat_rate, 2)
        grand = round(subtotal + vat, 2)

        total_lbl = QLabel(
            f"<b>ยอดรวมสุทธิ (รวม VAT {int(vat_rate*100)}%): ฿{grand:,.2f}</b>"
            f"<br><span style='color:#60756c'>Subtotal ฿{subtotal:,.2f} + VAT ฿{vat:,.2f}</span>"
        )
        total_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        lay.addWidget(total_lbl, 6, 0, 1, 2)



        # ===== ฝั่งขวา: สลิป
        slip_box = QFrame(); sb = QVBoxLayout(slip_box); sb.setContentsMargins(0,0,0,0); sb.setSpacing(8)
        sb.addWidget(QLabel("<b>สลิปการโอน</b>"))

        self.slip_view = QLabel(); self.slip_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.slip_view.setStyleSheet("QLabel{background:#f3f6f4;border:1px dashed #cfd8dc;border-radius:10px;}")
        self.slip_view.setMinimumSize(300,360)
        sb.addWidget(self.slip_view, 1)

        btns = QHBoxLayout(); btns.setSpacing(8)
        self.btn_attach = QPushButton("แนบ/เปลี่ยนสลิป")
        self.btn_open   = QPushButton("เปิดรูปสลิป"); self.btn_open.setEnabled(False)
        btns.addWidget(self.btn_attach); btns.addWidget(self.btn_open)
        sb.addLayout(btns)

        lay.addWidget(slip_box, 0, 2, 7, 1)

        self.slip_path = slip_path or ""
        self._render_slip()

        self.btn_attach.clicked.connect(self._choose_slip)
        self.btn_open.clicked.connect(self._open_slip)

        # ปุ่มปิด
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb, 7, 0, 1, 3)

    def _render_slip(self):
        if self.slip_path and os.path.exists(self.slip_path):
            pm = QPixmap(self.slip_path)
            if not pm.isNull():
                self.btn_open.setEnabled(True)
                self.slip_view.setPixmap(pm.scaled(self.slip_view.size()*0.95, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                return
        self.btn_open.setEnabled(False)
        self.slip_view.setText("ยังไม่มีสลิป")

    def _choose_slip(self):
        path, _ = QFileDialog.getOpenFileName(self, "เลือกภาพสลิป", "", "Images (*.png *.jpg *.jpeg)")
        if not path: return
        # อัปเดต DB ผ่าน AdminPage
        parent = self.parent()
        if parent and hasattr(parent, "_update_slip_path"):
            parent._update_slip_path(self.order_id, path)
            self.slip_path = path
            self._render_slip()

    def _open_slip(self):
        if self.slip_path and os.path.exists(self.slip_path):
            os.startfile(self.slip_path)
class MyOrdersDialog(QDialog):
    """ประวัติการสั่งซื้อของผู้ใช้ (อิงจาก email ของผู้ใช้ที่ล็อกอิน)"""
    def __init__(self, parent, user_email: str):
        super().__init__(parent)
        self.setWindowTitle("ประวัติการสั่งซื้อของฉัน")
        self.setMinimumSize(820, 520)
        self.user_email = (user_email or "").strip()

        v = QVBoxLayout(self); v.setContentsMargins(16,16,16,16); v.setSpacing(10)
        v.addWidget(QLabel(f"<b>อีเมลที่ใช้ค้นหา:</b> {self.user_email or '-'}"))

        # ตารางออเดอร์
        self.tbl = QTableWidget(0, 5, self)
        self.tbl.setHorizontalHeaderLabels(["วันที่", "เลขที่ใบเสร็จ", "สถานะ", "ยอดรวม (รวม VAT)", "ดูรายละเอียด"])
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        v.addWidget(self.tbl, 1)

        self._load_orders()

        # ปิด
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def _load_orders(self):
        self.tbl.setRowCount(0)
        if not self.user_email:
            QMessageBox.information(self, "ยังไม่มีอีเมล", "บัญชีนี้ไม่มีอีเมล จึงไม่สามารถดึงประวัติการซื้อได้")
            return

        import sqlite3
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT id, COALESCE(created_at,''), COALESCE(receipt_no,''), 
                   COALESCE(status,'pending'), COALESCE(total,0)
            FROM orders
            WHERE LOWER(COALESCE(customer_email,'')) = LOWER(?)
            ORDER BY id DESC
        """, (self.user_email,))
        rows = c.fetchall()
        conn.close()

        self.tbl.setRowCount(len(rows))
        for r, (oid, created, rno, status, total) in enumerate(rows):
            self.tbl.setItem(r, 0, QTableWidgetItem(created or "-"))
            self.tbl.setItem(r, 1, QTableWidgetItem(rno or f"#{oid}"))
            self.tbl.setItem(r, 2, QTableWidgetItem((status or "-").capitalize()))
            self.tbl.setItem(r, 3, QTableWidgetItem(f"฿{float(total):,.2f}"))

            btn = QPushButton("ดูรายละเอียด")
            btn.clicked.connect(lambda _, x=oid: self._open_detail(x))
            self.tbl.setCellWidget(r, 4, btn)

        if not rows:
            QMessageBox.information(self, "ไม่มีข้อมูล", "ยังไม่พบคำสั่งซื้อที่ผูกกับอีเมลนี้")

    def _open_detail(self, order_id:int):
        dlg = MyOrderDetailDialog(self, order_id)
        dlg.exec()


class MyOrderDetailDialog(QDialog):
    """รายละเอียดออเดอร์สำหรับผู้ใช้ + เด้งหน้าปริ้นทันทีได้"""
    def __init__(self, parent, order_id:int, auto_print: bool = False):
        super().__init__(parent)
        self.order_id = order_id
        self.setWindowTitle(f"รายละเอียดคำสั่งซื้อ #{order_id}")
        self.setMinimumSize(860, 560)

        lay = QGridLayout(self); lay.setContentsMargins(16,16,16,16); lay.setHorizontalSpacing(16); lay.setVerticalSpacing(10)

        header = self._fetch_order_header(order_id)
        if not header:
            QMessageBox.warning(self, "ไม่พบ", "ไม่พบข้อมูลออเดอร์นี้")
            self.reject(); return

        (oid, rno, created, cname, cphone, addr, email, total, status, pay_m, _slip) = header

        def vlabel(title, value):
            box = QFrame(); vb = QVBoxLayout(box); vb.setContentsMargins(0,0,0,0); vb.setSpacing(2)
            t = QLabel(f"<b>{title}</b>"); t.setStyleSheet("color:#60756c;")
            v = QLabel(value or "-"); v.setStyleSheet("font-size:14px;")
            v.setWordWrap(True)
            vb.addWidget(t); vb.addWidget(v)
            return box

        lay.addWidget(vlabel("Receipt / Order No.", rno or f"#{oid}"), 0, 0, 1, 2)
        lay.addWidget(vlabel("ชื่อผู้ซื้อ", cname), 1, 0, 1, 1)
        lay.addWidget(vlabel("เบอร์โทร", cphone), 1, 1, 1, 1)
        lay.addWidget(vlabel("อีเมล", email), 2, 0, 1, 1)
        lay.addWidget(vlabel("วันที่สั่ง", created), 2, 1, 1, 1)
        lay.addWidget(vlabel("ที่อยู่จัดส่ง", addr), 3, 0, 1, 2)
        lay.addWidget(vlabel("วิธีชำระเงิน", pay_m), 4, 0, 1, 1)
        lay.addWidget(vlabel("สถานะ", (status or "-").capitalize()), 4, 1, 1, 1)

        # ตารางรายการสินค้า
        self.tbl = QTableWidget(0, 4, self)
        self.tbl.setHorizontalHeaderLabels(["สินค้า", "จำนวน", "ราคา/หน่วย", "รวม"])
        self.tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in (1, 2, 3):
            self.tbl.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self.tbl, 5, 0, 1, 2)

        items = self._fetch_order_items(order_id)
        self.tbl.setRowCount(len(items))

        # Subtotal/VAT/Grand Total (ใช้ subtotal/vat/total จากตาราง orders ถ้ามี, ถ้าไม่มีก็คำนวณ)
        subtotal_calc = 0.0
        for r, (name, qty, price, sub) in enumerate(items):
            qty   = int(qty or 0)
            price = float(price or 0.0)
            line_total = float(sub) if sub is not None else qty * price
            subtotal_calc += line_total
            self.tbl.setItem(r, 0, QTableWidgetItem(name or "-"))
            self.tbl.setItem(r, 1, QTableWidgetItem(str(qty)))
            self.tbl.setItem(r, 2, QTableWidgetItem(f"฿{price:,.2f}"))
            self.tbl.setItem(r, 3, QTableWidgetItem(f"฿{line_total:,.2f}"))

        # ถ้าตาราง orders มี subtotal/vat/total อยู่แล้วให้ดึงใช้
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("SELECT COALESCE(subtotal,0), COALESCE(vat,0), COALESCE(total,0) FROM orders WHERE id=?", (order_id,))
        row = c.fetchone(); conn.close()
        if row:
            subtotal, vat, grand = [float(x or 0.0) for x in row]
        else:
            vat_rate = 0.07
            subtotal = subtotal_calc
            vat = round(subtotal * vat_rate, 2)
            grand = round(subtotal + vat, 2)

        total_lbl = QLabel(
            f"<b>ยอดรวมสุทธิ (รวม VAT 7%): ฿{grand:,.2f}</b>"
            f"<br><span style='color:#60756c'>Subtotal ฿{subtotal:,.2f} + VAT ฿{vat:,.2f}</span>"
        )
        total_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        lay.addWidget(total_lbl, 6, 0, 1, 2)

        # ===== เก็บข้อมูลไว้ใช้ตอนพิมพ์ =====
        self._hdr = {
            "order_id": oid,
            "receipt_no": rno or f"#{oid}",
            "created": created,
            "customer_name": cname,
            "phone": cphone,
            "email": email,
            "address": addr,
            "pay_method": pay_m,
            "status": (status or "-").capitalize()
        }
        self._items = items
        self._totals = {"subtotal": subtotal, "vat": vat, "grand": grand}

        # ===== ปุ่มปิด + ปุ่มพิมพ์ =====
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=self)
        self.btn_print = QPushButton("พิมพ์ใบเสร็จ")
        bb.addButton(self.btn_print, QDialogButtonBox.ButtonRole.ActionRole)
        bb.rejected.connect(self.reject)
        self.btn_print.clicked.connect(self._print_receipt)
        lay.addWidget(bb, 7, 0, 1, 2)

        # ===== เด้งหน้าปริ้นทันที เมื่อเปิด dialog =====
        if auto_print:
            # หน่วงเล็กน้อยให้ UI แสดงผลก่อน แล้วค่อยเปิด Print Dialog
            QTimer.singleShot(150, self._print_receipt)

    # ================= Helper สำหรับพิมพ์ =================

    def _fmt_baht(self, n: float) -> str:
        try:
            return f"฿{float(n):,.2f}"
        except Exception:
            return f"฿{n}"

    def _render_receipt_html(self) -> str:
        h = self._hdr
        t = self._totals

        rows_html = []
        for (name, qty, price, sub) in self._items:
            qty   = int(qty or 0)
            price = float(price or 0.0)
            line  = float(sub) if sub is not None else qty * price
            rows_html.append(
                f"""
                <tr>
                  <td style="padding:6px 8px;border-bottom:1px solid #eee;">{name or '-'}</td>
                  <td style="padding:6px 8px;text-align:center;border-bottom:1px solid #eee;">{qty}</td>
                  <td style="padding:6px 8px;text-align:right;border-bottom:1px solid #eee;">{self._fmt_baht(price)}</td>
                  <td style="padding:6px 8px;text-align:right;border-bottom:1px solid #eee;">{self._fmt_baht(line)}</td>
                </tr>
                """
            )

        items_html = "\n".join(rows_html)

        html = f"""
        <html>
        <head>
          <meta charset="utf-8"/>
          <style>
            body {{ font-family: 'Segoe UI','Sarabun','Noto Sans Thai','Prompt', sans-serif; color:#0a2b1d; }}
            .title {{ font-size:18pt; font-weight:800; }}
            .muted {{ color:#60756c; }}
            table {{ border-collapse:collapse; width:100%; }}
          </style>
        </head>
        <body>
          <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div>
              <div class="title">Matcha Blossom</div>
              <div class="muted">ใบเสร็จรับเงิน / Receipt</div>
            </div>
            <div style="text-align:right">
              <div><b>เลขที่:</b> {h['receipt_no']}</div>
              <div><b>วันที่:</b> {h['created']}</div>
              <div><b>สถานะ:</b> {h['status']}</div>
            </div>
          </div>

          <hr style="margin:10px 0 14px 0;border:none;border-top:1px solid #e0e0e0;"/>

          <table style="width:100%;margin-bottom:12px;">
            <tr>
              <td style="vertical-align:top;width:55%">
                <div><b>ชื่อลูกค้า:</b> {h['customer_name'] or '-'}</div>
                <div><b>ที่อยู่จัดส่ง:</b><br/>{(h['address'] or '-').replace('\n', '<br/>')}</div>
              </td>
              <td style="vertical-align:top;text-align:right;width:45%">
                <div><b>อีเมล:</b> {h['email'] or '-'}</div>
                <div><b>โทร:</b> {h['phone'] or '-'}</div>
                <div><b>วิธีชำระเงิน:</b> {h['pay_method'] or '-'}</div>
              </td>
            </tr>
          </table>

          <table>
            <thead>
              <tr style="background:#f4f7f6;">
                <th style="padding:8px;text-align:left;">สินค้า</th>
                <th style="padding:8px;text-align:center;width:80px;">จำนวน</th>
                <th style="padding:8px;text-align:right;width:120px;">ราคา/หน่วย</th>
                <th style="padding:8px;text-align:right;width:140px;">รวม</th>
              </tr>
            </thead>
            <tbody>
              {items_html}
            </tbody>
          </table>

          <table style="margin-top:14px;width:100%;">
            <tr>
              <td></td>
              <td style="width:380px">
                <table style="width:100%">
                  <tr>
                    <td class="muted" style="padding:4px 8px;">Subtotal</td>
                    <td style="padding:4px 8px;text-align:right;">{self._fmt_baht(t['subtotal'])}</td>
                  </tr>
                  <tr>
                    <td class="muted" style="padding:4px 8px;">VAT 7%</td>
                    <td style="padding:4px 8px;text-align:right;">{self._fmt_baht(t['vat'])}</td>
                  </tr>
                  <tr>
                    <td style="padding:8px 8px;font-weight:bold;border-top:1px solid #e0e0e0;">ยอดสุทธิ</td>
                    <td style="padding:8px 8px;text-align:right;font-weight:bold;border-top:1px solid #e0e0e0;">{self._fmt_baht(t['grand'])}</td>
                  </tr>
                </table>
              </td>
            </tr>
          </table>

          <div style="margin-top:24px;" class="muted">ขอบคุณที่อุดหนุน Matcha Blossom 🌿</div>
        </body>
        </html>
        """
        return html

    def _print_receipt(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        printer.setFullPage(False)

        dlg = QPrintDialog(printer, self)
        dlg.setWindowTitle("พิมพ์ใบเสร็จ")
        if dlg.exec():  # ผู้ใช้กด OK
            html = self._render_receipt_html()
            doc = QTextDocument(self)
            doc.setHtml(html)
            doc.print(printer)

    # ========= DB fetchers =========
    def _fetch_order_header(self, order_id:int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT id, COALESCE(receipt_no,''), COALESCE(created_at,''), 
                   COALESCE(customer_name,''), COALESCE(phone,''), 
                   COALESCE(address_full,''), COALESCE(customer_email,''),
                   COALESCE(total,0), COALESCE(status,'pending'), COALESCE(pay_method,'-'),
                   COALESCE(slip_path,'')
            FROM orders WHERE id=?
        """, (order_id,))
        row = c.fetchone(); conn.close()
        return row

    def _fetch_order_items(self, order_id:int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT COALESCE(name,'-'), COALESCE(qty,0), COALESCE(price,0), subtotal
            FROM order_items WHERE order_id=?
        """, (order_id,))
        rows = c.fetchall(); conn.close()
        return rows

class TopNavPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__(parent)
        self.parent = parent

    def _go_home(self):
        p = getattr(self, "parent", None)
        if not p: return
        if hasattr(p, "open_home"): p.open_home()
        elif hasattr(p, "home_page"): p.setCurrentWidget(p.home_page)
        else:
            try: p.setCurrentIndex(0)
            except Exception: pass

    def _go_shop(self, keyword: str = "", category: str = ""):
        p = getattr(self, "parent", None)
        if not p: return
        if hasattr(p, "open_list"): p.open_list(keyword)
        elif hasattr(p, "product_list_page"):
            p.product_list_page.apply_filters(keyword, category)
            p.setCurrentWidget(p.product_list_page)

# ---------- แอปหลัก ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)

        self.cart = []  # เก็บ product_id
        self.current_user: dict | None = None

        self.welcome_page       = WelcomePage(self)
        self.login_page         = LoginPage(self)
        self.register_page      = RegisterPage(self)
        self.menu_landing_page  = MenuLandingPage(self)
        self.product_list_page  = ProductListPage(self)
        self.contact_page       = ContactPage(self)
        

        self.addWidget(self.welcome_page)
        self.addWidget(self.login_page)
        self.addWidget(self.register_page)
        self.addWidget(self.menu_landing_page)
        self.addWidget(self.product_list_page)
        self.addWidget(self.contact_page)
        self._update_cart_badges()

        self.setCurrentWidget(self.welcome_page)

        if hasattr(self.menu_landing_page, "set_cart_count"):
            self.menu_landing_page.set_cart_count(len(self.cart))
        if hasattr(self.product_list_page, "set_cart_count"):
            self.product_list_page.set_cart_count(len(self.cart))
        
        self.admin_page        = AdminPage(self)
        self.addWidget(self.admin_page)
        
    def open_admin(self):
        if not self.current_user or self.current_user.get("role") != "admin":
            QMessageBox.warning(self, "สิทธิ์ไม่เพียงพอ", "เฉพาะผู้ดูแลระบบเท่านั้น")
            return
        self.setCurrentWidget(self.admin_page)

    def set_user(self, row_tuple):
        """รับ tuple จากตาราง users แล้วเก็บเป็น dict + อัปเดต badge ทุกหน้า
           schema ที่ดึง: id, username, email, password, image, role
        """
        self.current_user = {
            "id":    row_tuple[0],
            "name":  row_tuple[1],
            "email": row_tuple[2],
            "image": row_tuple[4] or "",
            "role":  (row_tuple[5] or "user")
        }
        self.menu_landing_page.refresh_user_badge(self.current_user)
        self.product_list_page.refresh_user_badge(self.current_user)

    def _get_user_by_id(self, uid: int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("SELECT id,username,email,password,image,COALESCE(role,'user') FROM users WHERE id=?", (uid,))
        row = c.fetchone(); conn.close()
        return row

    def open_profile_dialog(self):
        if not self.current_user:
            QMessageBox.information(self, "ยังไม่ล็อกอิน", "กรุณาเข้าสู่ระบบก่อน")
            self.setCurrentWidget(self.login_page)
            return
        dlg = ProfileDialog(self, self.current_user)
        code = dlg.exec()
        if code == 2:  # logout
            self.current_user = None
            self.menu_landing_page.refresh_user_badge(None)
            self.product_list_page.refresh_user_badge(None)
            QMessageBox.information(self, "ออกจากระบบ", "ออกจากระบบเรียบร้อย")
            return
        if code == QDialog.DialogCode.Accepted:
            row = self._get_user_by_id(self.current_user["id"])
            if row:
                self.set_user(row)

    def add_to_cart(self, product_id: int):
        self._cart_add(product_id)
        QMessageBox.information(self, "ตะกร้า", "เพิ่มลงตะกร้าแล้ว ✅")

    def _get_product(self, pid: int):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT id,name,price,image_path,category,detail FROM products WHERE id=?", (pid,))
        row = c.fetchone()
        conn.close()
        return row

    def show_product_detail(self, pid: int):
        row = self._get_product(pid)
        if not row:
            QMessageBox.warning(self, "ไม่พบสินค้า", "รายการนี้ไม่มีอยู่แล้ว")
            return
        _, name, price, img, cat, detail = row

        dlg = QWidget()
        dlg.setWindowTitle(name)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(8)

        pic = QLabel(); pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if img and os.path.exists(img) and not QPixmap(img).isNull():
            pic.setPixmap(QPixmap(img).scaled(520, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            pic.setText("ไม่พบรูป"); pic.setStyleSheet("color:#777;")
        lay.addWidget(pic)

        lay.addWidget(QLabel(f"<b>ราคา:</b> {price:,.2f} บาท"))
        lay.addWidget(QLabel(f"<b>หมวด:</b> {cat or '-'}"))
        txt = QLabel(detail or "-"); txt.setWordWrap(True)
        lay.addWidget(txt)

        btn = QPushButton("เพิ่มลงตะกร้า")
        btn.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border:none;border-radius:16px;padding:8px 14px;font-weight:700;}")
        btn.clicked.connect(lambda: (self.add_to_cart(pid), dlg.close()))
        lay.addWidget(btn, 0, Qt.AlignmentFlag.AlignRight)

        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dlg.setFixedWidth(600)
        dlg.show()

    def _update_cart_badges(self):
        count = len(self.cart)
        if hasattr(self.menu_landing_page, "set_cart_count"):
            self.menu_landing_page.set_cart_count(count)
        if hasattr(self.product_list_page, "set_cart_count"):
            self.product_list_page.set_cart_count(count)

    def _cart_add(self, pid:int):
        self.cart.append(pid)
        self._update_cart_badges()

    def _cart_dec_one(self, pid:int):
        if pid in self.cart:
            self.cart.remove(pid)
        self._update_cart_badges()

    def _cart_remove_all(self, pid:int):
        self.cart = [x for x in self.cart if x != pid]
        self._update_cart_badges()

    def _cart_clear(self):
        self.cart.clear()
        self._update_cart_badges()

    def _cart_summary(self):
        """return [(pid,name,price,image,qty,subtotal), ...]"""
        if not self.cart:
            return []
        qty_map = {}
        for pid in self.cart:
            qty_map[pid] = qty_map.get(pid, 0) + 1

        summary = []
        for pid, qty in qty_map.items():
            row = self._get_product(pid)
            if not row:
                continue
            _, name, price, image, _, _ = row
            subtotal = float(price) * qty
            summary.append((pid, name, float(price), image, qty, subtotal))
        summary.sort(key=lambda x: x[0], reverse=True)
        return summary

    def _calc_totals(self):
        """คำนวณยอดรวม + VAT"""
        items = self._cart_summary()
        subtotal = round(sum(row[5] for row in items), 2)  # ยอดก่อนภาษี
        vat = round(subtotal * VAT_RATE, 2)                # ภาษีมูลค่าเพิ่ม
        total = round(subtotal + vat, 2)                   # รวมสุทธิ (รวม VAT)
        return items, subtotal, vat, total
    VAT_RATE = 0.07

    def gross(amount: float) -> float:
        """ยอดรวมภาษีแล้ว (amount + 7%)"""
        return round(amount * (1 + VAT_RATE), 2)

    def vat_of(amount: float) -> float:
        """คำนวณ VAT จากยอดก่อนภาษี"""
        return round(amount * VAT_RATE, 2)

    def fmt_money(x: float) -> str:
        return f"฿{x:,.2f}"


    def start_checkout(self):
        if not self.cart:
            QMessageBox.information(self, "ชำระเงิน", "ตะกร้ายังว่างอยู่")
            return

        items, subtotal, vat, total = self._calc_totals()
        receipt_no = gen_receipt_no()
        customer = (self.current_user["name"] if self.current_user else "Guest")

        order_preview = {
            "receipt_no": receipt_no,
            "date_str": now_human(),
            "shop_name": "Matcha Blossom",
            "shop_addr": "Khon Kaen, Thailand",
            "customer": customer,
            "items": items,
            "subtotal": subtotal,
            "vat_rate": VAT_RATE,
            "vat": vat,
            "total": total,
        }

        # 1) เปิดหน้าชำระเงิน/ที่อยู่
        cd = CheckoutDialog(self, self, order_preview)
        if cd.exec() != QDialog.DialogCode.Accepted:
            return

        # 2) ออกใบเสร็จหลังจากบันทึกคำสั่งซื้อแล้ว
        dlg = ReceiptDialog(self, order_preview)
        dlg.exec()

        # 3) ล้างตะกร้า
        self._cart_clear()

    def _save_order(self, order: dict, ship: dict, pay: dict) -> int | None:
        """บันทึก orders + order_items ลง SQLite แล้วคืนค่า order_id"""
        try:
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            addr_full = ship["addr"]
            if ship.get("province"):
                addr_full += f", {ship['province']}"
            if ship.get("postcode"):
                addr_full += f" {ship['postcode']}"

            # --- เพิ่ม order ---
            c.execute("""
                INSERT INTO orders(receipt_no, created_at, customer_name, customer_email,
                                total, vat, subtotal, address_full, phone, province, postcode, note,
                                pay_method, promptpay_id, slip_path, status)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                order["receipt_no"], order["date_str"], ship.get("name") or order.get("customer") or "Guest",
                ship.get("email", ""), order["total"], order["vat"], order["subtotal"],
                addr_full, ship.get("phone", ""), ship.get("province", ""), ship.get("postcode", ""),
                ship.get("note", ""), pay.get("method", "PromptPay"), pay.get("promptpay_id", ""),
                pay.get("slip_path", ""), "pending"
            ))
            oid = c.lastrowid

            # --- เพิ่มรายการย่อย ---
            for pid, name, price, _, qty, subtotal in order["items"]:
                c.execute("""
                    INSERT INTO order_items(order_id, product_id, name, price, qty, subtotal)
                    VALUES(?,?,?,?,?,?)
                """, (oid, pid, name, float(price), int(qty), float(subtotal)))

                # ตัดสต็อก
                c.execute("UPDATE products SET stock = MAX(COALESCE(stock,0) - ?, 0) WHERE id = ?", (int(qty), pid))

            # ✅ ต้อง commit + close
            conn.commit()
            conn.close()
            return oid

        except Exception as ex:
            try:
                conn.rollback()
                conn.close()
            except Exception:
                pass
            QMessageBox.critical(self, "DB Error", str(ex))
            return None

    def open_cart_dialog(self):
        dlg = CartDialog(self, self)
        dlg.exec()

    def open_my_orders(self):
        if not self.current_user:
            QMessageBox.information(self, "ยังไม่ล็อกอิน", "กรุณาเข้าสู่ระบบก่อน")
            self.setCurrentWidget(self.login_page)
            return
        dlg = MyOrdersDialog(self, self.current_user.get("email",""))
        dlg.exec()


class ProfileDialog(QDialog):
    """ดู/แก้โปรไฟล์: ชื่อ อีเมล รูป และเปลี่ยนรหัสผ่าน (ยืนยันรหัสปัจจุบัน)"""
    def __init__(self, parent, user_dict: dict):
        super().__init__(parent)
        self.setWindowTitle("โปรไฟล์ผู้ใช้")
        self.setModal(True)
        self.user = user_dict.copy() if user_dict else {}
        self.setFixedWidth(520)

        lay = QVBoxLayout(self); lay.setContentsMargins(16,16,16,16); lay.setSpacing(10)

        self.preview = QLabel(); self.preview.setFixedSize(120, 120)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setStyleSheet("border-radius:60px; background:#f3f7f4;")
        lay.addWidget(self.preview, 0, Qt.AlignmentFlag.AlignHCenter)

        def update_preview(path):
            if path and os.path.exists(path):
                pm = QPixmap(path).scaled(120,120, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                          Qt.TransformationMode.SmoothTransformation)
                result = QPixmap(120,120); result.fill(Qt.GlobalColor.transparent)
                p = QPainter(result); p.setRenderHint(QPainter.RenderHint.Antialiasing)
                clip = QPainterPath(); clip.addEllipse(0,0,120,120); p.setClipPath(clip); p.drawPixmap(0,0,pm); p.end()
                self.preview.setPixmap(result)
            else:
                self.preview.setPixmap(QPixmap()); self.preview.setText("🙂")
        update_preview(self.user.get("image",""))
        self._update_preview = update_preview

        up = QPushButton("เลือกรูปโปรไฟล์…"); up.clicked.connect(self._choose_image)
        lay.addWidget(up, 0, Qt.AlignmentFlag.AlignHCenter)

        self.name = QLineEdit(self.user.get("name",""));    self.name.setPlaceholderText("ชื่อที่แสดง")
        self.email = QLineEdit(self.user.get("email",""));  self.email.setPlaceholderText("อีเมล")
        for w in (self.name, self.email):
            w.setFixedHeight(42); w.setStyleSheet("QLineEdit{border:1px solid #cfd8d4;border-radius:10px;padding:0 10px;}")
            lay.addWidget(w)

        lay.addWidget(QLabel("เปลี่ยนรหัสผ่าน (ไม่บังคับ):"))
        self.current_pw = QLineEdit(); self.current_pw.setEchoMode(QLineEdit.EchoMode.Password); self.current_pw.setPlaceholderText("รหัสผ่านปัจจุบัน")
        self.new_pw     = QLineEdit(); self.new_pw.setEchoMode(QLineEdit.EchoMode.Password);     self.new_pw.setPlaceholderText("รหัสผ่านใหม่ (อย่างน้อย 6 ตัว)")
        self.confirm_pw = QLineEdit(); self.confirm_pw.setEchoMode(QLineEdit.EchoMode.Password); self.confirm_pw.setPlaceholderText("ยืนยันรหัสผ่านใหม่")
        for w in (self.current_pw, self.new_pw, self.confirm_pw):
            w.setFixedHeight(40); w.setStyleSheet("QLineEdit{border:1px solid #cfd8d4;border-radius:10px;padding:0 10px;}")
            lay.addWidget(w)

        row = QHBoxLayout()
        self.btn_orders = QPushButton("ประวัติการซื้อของฉัน")
        self.btn_orders.setStyleSheet("QPushButton{background:#e6f4ef;border:1px solid #cfe0da;border-radius:10px;padding:8px 12px;font-weight:700;}")
        self.btn_logout = QPushButton("ออกจากระบบ"); self.btn_logout.setStyleSheet("QPushButton{color:#b00020;}")
        self.btn_save   = QPushButton("บันทึก"); self.btn_save.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:10px;padding:8px 16px;}")
        self.btn_cancel = QPushButton("ยกเลิก")

        row.addWidget(self.btn_orders)          # <-- ปุ่มใหม่
        row.addStretch()
        row.addWidget(self.btn_logout)
        row.addWidget(self.btn_cancel)
        row.addWidget(self.btn_save)
        lay.addLayout(row)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self._save)
        self.btn_logout.clicked.connect(self._logout)
        self.btn_orders.clicked.connect(self._open_orders)   # <-- เชื่อม handler ใหม่


        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self._save)
        self.btn_logout.clicked.connect(self._logout)

    def _choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "เลือกรูป", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.user["image"] = path
            self._update_preview(path)

    def _save(self):
        name = self.name.text().strip()
        email = self.email.text().strip()
        cur = self.current_pw.text()
        new = self.new_pw.text()
        conf = self.confirm_pw.text()

        if not name or not email:
            QMessageBox.warning(self, "ข้อผิดพลาด", "กรุณากรอกชื่อและอีเมล")
            return
        if new or conf or cur:
            if len(new) < 6:
                QMessageBox.warning(self, "ข้อผิดพลาด", "รหัสผ่านใหม่ต้องยาวอย่างน้อย 6 ตัว")
                return
            if new != conf:
                QMessageBox.warning(self, "ข้อผิดพลาด", "ยืนยันรหัสผ่านใหม่ไม่ตรงกัน")
                return

        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("SELECT password FROM users WHERE id=?", (self.user["id"],))
            row = c.fetchone()
            if not row:
                QMessageBox.critical(self, "ผิดพลาด", "ไม่พบผู้ใช้")
                conn.close(); return
            real_pw = row[0]
            if new:
                if cur != real_pw:
                    QMessageBox.warning(self, "ข้อผิดพลาด", "รหัสผ่านปัจจุบันไม่ถูกต้อง")
                    conn.close(); return

            if new:
                c.execute("UPDATE users SET username=?, email=?, image=?, password=? WHERE id=?",
                          (name, email, self.user.get("image",""), new, self.user["id"]))
            else:
                c.execute("UPDATE users SET username=?, email=?, image=? WHERE id=?",
                          (name, email, self.user.get("image",""), self.user["id"]))
            conn.commit(); conn.close()
            QMessageBox.information(self, "สำเร็จ", "บันทึกโปรไฟล์เรียบร้อย")
            self.accept()
        except sqlite3.IntegrityError:
            QMessageBox.critical(self, "ซ้ำกัน", "ชื่อผู้ใช้หรืออีเมลถูกใช้งานแล้ว")
        except Exception as ex:
            QMessageBox.critical(self, "ผิดพลาด", str(ex))

    def _logout(self):
        self.done(2)   # โค้ด 2 = logout

    def _open_orders(self):
        email = (self.user.get("email") or "").strip()
        dlg = MyOrdersDialog(self, email)
        dlg.exec()

def _fatal(msg: str):
    try:
        QMessageBox.critical(None, "เกิดข้อผิดพลาด", msg)
    except Exception:
        print("FATAL:", msg, file=sys.stderr)

class ReceiptDialog(QDialog):
    """พรีวิวใบเสร็จแบบสลิปยาว + ปุ่มบันทึก PNG / พิมพ์ """
    def __init__(self, parent, order: dict):
        super().__init__(parent)
        self.setWindowTitle("ใบเสร็จ / Matcha blossom 🍀")
        self.setMinimumWidth(440)
        self.order = order

        v = QVBoxLayout(self)
        v.setContentsMargins(12,12,12,12)
        v.setSpacing(8)

        self.doc = QTextDocument(self)
        self.doc.setHtml(self._render_html())

        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        self._refresh_pixmap()
        v.addWidget(self.preview)

        row = QHBoxLayout()
        btn_pdf = QPushButton("บันทึก PDF และเปิด")
        btn_print = QPushButton("พิมพ์…")
        btn_close = QPushButton("ปิด")

        row.addWidget(btn_pdf)
        row.addWidget(btn_print)
        row.addStretch()
        row.addWidget(btn_close)

        btn_pdf.clicked.connect(self._export_pdf_now)
        QTimer.singleShot(150, self._export_pdf_now)
        # เปิด Print Dialog อัตโนมัติ

    def _refresh_pixmap(self):
        w = RECEIPT_WIDTH_PX
        self.doc.setTextWidth(w)
        # คำนวณความสูงจริงจากเนื้อหา แล้วบังคับขั้นต่ำ + extra
        h_real = int(self.doc.size().height())
        h = max(h_real, RECEIPT_MIN_HEIGHT_PX) + RECEIPT_EXTRA_BOTTOM_PX

        img = QPixmap(w, h)
        img.fill(Qt.GlobalColor.white)
        p = QPainter(img)
        self.doc.drawContents(p, QRectF(img.rect()))
        p.end()


        self.preview.setPixmap(img)
        self._current_pixmap = img


    def _render_html(self) -> str:
        o = self.order
        lines = []
        for _, name, price, _, qty, subtotal in o["items"]:
            lines.append(f"""
            <tr>
                <td style="padding:2px 0;">{name} × {qty}</td>
                <td style="text-align:right;">{subtotal:,.2f}</td>
            </tr>""")

        barcode = o["receipt_no"].replace("-", "")
        spacer = f'<div style="height:{max(0, RECEIPT_EXTRA_BOTTOM_PX)}px;"></div>'

        # ดึง address/payment ถ้ามี
        ship = o.get("shipping", {})
        pay  = o.get("payment", {})
        addr_lines = []
        if ship:
            if ship.get("addr"): addr_lines.append(ship["addr"])
            pz = " ".join([ship.get("province",""), ship.get("postcode","")]).strip()
            if pz: addr_lines.append(pz)
            if ship.get("phone"): addr_lines.append(f"โทร: {ship['phone']}")
        addr_html = "<br>".join(addr_lines) if addr_lines else "-"

        pay_html = f"วิธีชำระเงิน: {pay.get('method','PromptPay')}"
        if pay.get("promptpay_id"): pay_html += f" (ID: {pay['promptpay_id']})"
        if pay.get("slip_path"):    pay_html += f"<br>สลิป: {os.path.basename(pay['slip_path'])}"

        return f"""
        <div style="width:{RECEIPT_WIDTH_PX}px; font-family: Arial, 'Noto Sans Thai', sans-serif; color:#111;">
            <div style="text-align:center; font-weight:800; font-size:18px; letter-spacing:1px; margin-bottom:8px;">
                Matcha blossom🍀
            </div>

            <table style="width:100%; font-size:12px;">
                <tr><td>Shop Name:</td><td style="text-align:right;">{o['shop_name']}</td></tr>
                <tr><td>Shop Address:</td><td style="text-align:right;">{o['shop_addr']}</td></tr>
                <tr><td>Date:</td><td style="text-align:right;">{o['date_str']}</td></tr>
                <tr><td>Customer:</td><td style="text-align:right;">{o['customer']}</td></tr>
                <tr><td>Receipt No.:</td><td style="text-align:right;">{o['receipt_no']}</td></tr>
            </table>

            <div style="height:1px;background:#ddd;margin:10px 0;"></div>

            <table style="width:100%; font-size:13px;">
                <tr><th style="text-align:left;">Description</th><th style="text-align:right;">Amount</th></tr>
                {''.join(lines)}
            </table>

            <div style="height:1px;background:#ddd;margin:10px 0;"></div>

            <table style="width:100%; font-size:13px;">
                <tr><td>Subtotal (excl. VAT)</td><td style="text-align:right;">{o['subtotal']:,.2f}</td></tr>
                <tr><td>VAT {int(o['vat_rate']*100)}%</td><td style="text-align:right;">{o['vat']:,.2f}</td></tr>
                <tr><td style="font-weight:800;">Grand Total (incl. VAT)</td>
                    <td style="text-align:right; font-weight:800; font-size:16px;">{o['total']:,.2f}</td></tr>
            </table>

            <div style="height:12px;"></div>

            <table style="width:100%; font-size:12px;">
                <tr><td style="vertical-align:top;"><b>ที่อยู่จัดส่ง</b></td>
                    <td style="text-align:right;">{addr_html}</td></tr>
                <tr><td><b>การชำระเงิน</b></td>
                    <td style="text-align:right;">{pay_html}</td></tr>
            </table>

            <div style="height:12px;"></div>
            <div style="text-align:center; font-size:11px;">#{barcode}#</div>
            <div style="height:12px;"></div>
            <div style="text-align:center; font-size:12px;">Thank you for shopping!</div>
            {spacer}
        </div>
        """

    def _export_pdf_now(self):
        import os, tempfile
        from PyQt6.QtCore import QUrl, QMarginsF, QSizeF
        from PyQt6.QtGui import QPageSize, QPageLayout, QDesktopServices
        from PyQt6.QtPrintSupport import QPrinter

        pdf_path = os.path.join(tempfile.gettempdir(), f"Receipt_{self.order['receipt_no']}.pdf")

        # ========= ตั้ง "ขนาดสลิป" =========
        # เลือกหนึ่งขนาด (mm)
        WIDTH_MM  = 30    # 80mm thermal (นิยม)
        HEIGHT_MM = 50    # ปรับความยาวตามต้องการ (เช่น 150–220mm)
        # ถ้าอยาก 58mm ให้ใช้ WIDTH_MM = 58

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(pdf_path)
        printer.setResolution(300)  # ชัด

        # สร้างหน้าแบบ custom mm + margin เล็ก ๆ (5mm)
        page_size = QPageSize(QSizeF(WIDTH_MM, HEIGHT_MM), QPageSize.Unit.Millimeter)
        layout = QPageLayout(page_size, QPageLayout.Orientation.Portrait, QMarginsF(2, 2, 2, 2))
        printer.setPageLayout(layout)

        # ให้ QTextDocument มีขนาดเท่าหน้าพิมพ์ (หน่วยพิกเซลของเครื่องพิมพ์)
        paint_rect = printer.pageLayout().paintRectPixels(printer.resolution())
        self.doc.setPageSize(QSizeF(paint_rect.width(), paint_rect.height()))

        # (ทางเลือก) บังคับฟอนต์ให้ใหญ่ขึ้นเล็กน้อยสำหรับสลิป
        f = self.doc.defaultFont()
        if f.pointSizeF() <= 0 or f.pointSizeF() < 10:
            f.setPointSizeF(11)
            self.doc.setDefaultFont(f)

        self.doc.print(printer)

        if os.path.exists(pdf_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(pdf_path))



    def _save_pdf_and_open(self):
        """สร้างไฟล์ PDF ชั่วคราว แล้วเปิดขึ้นมาอัตโนมัติ"""
        # ใช้ไฟล์ชั่วคราวในโฟลเดอร์ระบบ
        tmp_path = os.path.join(tempfile.gettempdir(), f"Receipt_{self.order['receipt_no']}.pdf")

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(tmp_path)

        self.doc.print(printer)  # “พิมพ์” ลงไฟล์ PDF

        if os.path.exists(tmp_path):
            # เปิดไฟล์ PDF หลังสร้างเสร็จ
            QDesktopServices.openUrl(QUrl.fromLocalFile(tmp_path))
            QMessageBox.information(self, "สร้าง PDF สำเร็จ", f"เปิดใบเสร็จ: {tmp_path}")
        else:
            QMessageBox.warning(self, "ผิดพลาด", "ไม่สามารถสร้างไฟล์ PDF ได้")
    
if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        app.setFont(QFont("Noto Sans Thai", 12))
        # ใช้ locale en_US เพื่อให้แสดงตัวเลขอารบิกเสมอ
        QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))


        RESET_ON_START =False
        init_db(reset=RESET_ON_START, products=NEW_PRODUCTS)

        missing = []
        for _, _, img, _, _ in NEW_PRODUCTS:
            if img and not os.path.exists(img):
                missing.append(img)
        if missing:
            print("[เตือน] ไฟล์รูปไม่พบจำนวน", len(missing))
            for p in missing[:10]:
                print(" -", p)
            QMessageBox.warning(None, "ไฟล์รูปไม่พบ",
                                f"พบรูปหาย {len(missing)} ไฟล์\nจะขึ้นคำว่า 'ไม่พบรูป' บนการ์ด\n\nตัวอย่าง:\n" +
                                "\n".join(os.path.basename(p) for p in missing[:5]))

        window = MainApp()
        window.setWindowTitle("Matcha Blossom")
        window.showMaximized()
        sys.exit(app.exec())

    except Exception as e:
        import traceback
        _fatal("ไม่สามารถเริ่มโปรแกรมได้\n\n" + "".join(traceback.format_exception(e)))
        sys.exit(1)
