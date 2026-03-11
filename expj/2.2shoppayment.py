import sys, os, sqlite3, re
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

def gen_receipt_no() -> str:
    # รูปแบบ: MB-YYYYMMDD-สุ่ม4หลัก
    return f"MB-{datetime.now():%Y%m%d}-{random.randint(1000,9999)}"

def now_human() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M")

DB_NAME = "matcha.db"
# ===== RECEIPT CONFIG =====
RECEIPT_WIDTH_PX = 360          # ความกว้างสลิป (px) ทั้ง HTML และภาพพรีวิว
RECEIPT_MIN_HEIGHT_PX = 600     # ความสูงขั้นต่ำ (px) ถ้าเนื้อหาสั้น จะดันให้ยาวอย่างน้อยเท่านี้
RECEIPT_EXTRA_BOTTOM_PX = 0     # เผื่อเพิ่มช่องว่างท้ายสลิป (px) ถ้าอยากให้ “ยาวขึ้น” เฉย ๆ
VAT_RATE = 0.07  # 7% VAT

# ===== PATH พื้นหลัง/โลโก้/ไอคอน =====
BG_WELCOME_A = r"C:\Users\ADMINS\Desktop\python\project\assets\assetsbg.png"   # หน้าตระกูล Login/Register
BG_WELCOME_B = r"C:\Users\ADMINS\Desktop\python\project\assets\bgmenu.png"     # Landing/Shop
BG_FORM      = r"C:\Users\ADMINS\Desktop\python\project\assets\register2.png"
LOGO_A       = r"C:\Users\ADMINS\Desktop\python\project\assets\assetslogo.png"
LOGO_B       = r"C:\Users\ADMINS\Desktop\python\project\assets\iconlogo.png"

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

BAR_H = 60  # ความสูงของแท็บ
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

    ("Matcha White Chocolate Cookie (6 ชิ้น)", 90,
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

    ("Matcha Granola Bar (แท่ง)", 70,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Granola Bar.png", "dessert",
     "แท่งธัญพืชชาเขียว หวานน้อยเพื่อสุขภาพ"),

    ("Matcha White Chocolate Bar (Premium)", 99,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Kit Bar.png", "dessert",
     "บาร์มัทฉะเคลือบไวท์ช็อกโกแลต พรีเมียม "),

    ("Matcha Warabi Mochi (Original)", 70,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Warabi Mochi.png", "dessert",
     "วาราบิโมจิชาเขียวเคลือบผงมัทฉะเข้ม + Kuromitsu"),

    ("Matcha Warabi Mochi with Brown Sugar Syrup", 80,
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

    ("Matcha Blossom Master Set (Tea Ceremony Box)", 2250,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Master Set.png", "tool",
     "Chawan (Handmade JP) + Chasen + Chashaku+ Sifter + Matcha Tin 50g Uji "),
]


# ========== Database ==========
def init_db(reset: bool = False, products: list[tuple] | None = None):
    conn = sqlite3.connect(DB_NAME)
    try:
        c = conn.cursor()
        # users
        c.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            image TEXT
        )
        """)
        # products
        c.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            image_path TEXT,
            category TEXT,
            detail TEXT
        )
        """)
        # ensure 'detail' exists (กรณีมาจาก DB เก่า)
        c.execute("PRAGMA table_info(products)")
        cols = [r[1] for r in c.fetchall()]
        if "detail" not in cols:
            c.execute("ALTER TABLE products ADD COLUMN detail TEXT")

        # migrate legacy category names -> 'drink'
        c.execute("UPDATE products SET category='drink' WHERE category IN ('ceremonial','latte','culinary')")

        if reset:
            c.execute("DELETE FROM products")
            if products:
                c.executemany(
                    "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)",
                    products
                )
            conn.commit()
            return

        # seed ครั้งแรกถ้าตารางว่าง
        c.execute("SELECT COUNT(*) FROM products")
        if c.fetchone()[0] == 0 and products:
            c.executemany(
                "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)",
                products
            )
        conn.commit()
    finally:
        conn.close()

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
        total = 0 
        # ท้ายเมธอด refresh() แทนที่บรรทัดตั้งค่า total_lbl เดิม
        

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
                vat = round(total * VAT_RATE, 2)
                grand = round(total + vat, 2)
                self.total_lbl.setText(f"สินค้า: {total:,.2f} บาท   |   VAT {int(VAT_RATE*100)}%: {vat:,.2f}   |   รวมสุทธิ: {grand:,.2f} บาท")


       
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

        self.container = QWidget(self)
        root = QVBoxLayout(self.container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        BAR_H = 60
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:rgba(255,255,255,0.85);border-radius:20px;}")
        topBar.setFixedHeight(BAR_H)
        tb = QHBoxLayout(topBar)
        tb.setContentsMargins(12, 0, 12, 0)
        tb.setSpacing(12)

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
                QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;font-size:18px;padding:6px 16px;}
                QPushButton:hover{color:#007a46;}
            """)
            if cb: b.clicked.connect(cb)
            return b
        nv.addWidget(nav_btn("หน้าแรก", lambda: self._go_home()))
        nv.addWidget(nav_btn("สินค้า"))
        nv.addWidget(nav_btn("ติดต่อ"))
        tb.addWidget(navPill, 0)
        tb.addStretch()

        searchPill = QFrame()
        searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:20px;}")
        searchPill.setFixedSize(380, BAR_H)
        sv = QHBoxLayout(searchPill)
        sv.setContentsMargins(12, 0, 12, 0)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("ค้นหา")
        self.search_box.setStyleSheet("QLineEdit{border:none;font-size:16px;}")
        btnSearch = QPushButton("🔍")
        btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self.apply_filters(self.search_box.text().strip(), self.current_category))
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

        root.addWidget(topBar)

                # --- หมวดสินค้า (Chips) ---
        cats = QHBoxLayout()
        cats.setSpacing(12)
        cats.setContentsMargins(12, 6, 12, 6)
        root.addLayout(cats)

        # ฟังก์ชันสร้างปุ่มหมวด (อยู่ใน __init__ นี่แหละ)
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

        # --- ส่วนรายการสินค้าเหมือนเดิม ---
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("QScrollArea{border:none;}")

        # padding รอบ viewport กันชิดขอบ (ซ้าย=ขวา)
        self.scroll.setViewportMargins(24, 0, 24, 0)

        outer = QWidget()
        outer_layout = QHBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        # คอนเทนต์จริง
        self.content = QWidget()
        self.content.setMaximumWidth(1360)  # จำกัดความกว้างรวมของตาราง (ปรับเลขได้)
        self.grid = QGridLayout(self.content)
        self.grid.setContentsMargins(0, 12, 0, 24)
        self.grid.setSpacing(16)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        # ค้ำซ้าย-ขวาให้เหลือพื้นที่เท่ากันเสมอ
        outer_layout.addStretch()
        outer_layout.addWidget(self.content)
        outer_layout.addStretch()

        self.scroll.setWidget(outer)
        root.addWidget(self.scroll)


    def _go_home(self):
        if self.parent:
            self.parent.setCurrentWidget(self.parent.menu_landing_page)

    def refresh_user_badge(self, user_dict: dict | None):
        if hasattr(self, "user_badge") and self.user_badge:
            self.user_badge.set_user(user_dict)

    def _card(self, pid, name, price, image_path, detail):
        card = QFrame()
        card.setStyleSheet("QFrame{background:rgba(255,255,255,.96); border-radius:22px;}")
        card.setFixedSize(QSize(330, 360))                         # คงที่ทั้งกว้าง/สูง
        card.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        v = QVBoxLayout(card)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(8)

        # รูปคงที่
        img = QLabel(); img.setFixedSize(306, 170)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        show_img = False
        if image_path and os.path.exists(image_path):
            pix = QPixmap(image_path)
            if not pix.isNull():
                # ให้ภาพไม่เกินกรอบ คงสัดส่วน
                img.setPixmap(pix.scaled(306, 170, Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation))
                show_img = True
        if not show_img:
            base = os.path.basename(image_path) if image_path else ""
            img.setText(f"ไม่พบรูป\n{base}")
            img.setStyleSheet("color:#777;")
        v.addWidget(img)

        # ชื่อสินค้า 1 บรรทัด + ตัดท้าย
        name_lbl = QLabel()
        name_lbl.setStyleSheet("font-weight:700; font-size:16px;")
        name_lbl.setFixedHeight(24)
        name_lbl.setToolTip(name)
        name_lbl.setText(self._elide(name, name_lbl.font(), 300))
        v.addWidget(name_lbl)

        # ราคา
        price_lbl = QLabel(f"{price:,.2f} บาท")
        price_lbl.setStyleSheet("color:#0c5d2a; font-weight:800;")
        v.addWidget(price_lbl)

        # รายละเอียด จำกัด ~2 บรรทัด (ความสูงคงที่ + ตัดตัวอักษร)
        det = QLabel(self._clip_chars(detail or "-", 90))
        det.setWordWrap(True)
        det.setStyleSheet("color:#2d4938;")
        det.setFixedHeight(44)                     # ~สองบรรทัดที่ฟอนต์ปัจจุบัน
        v.addWidget(det)

        v.addStretch()  # ดันปุ่มไปด้านล่างให้เลย์เอาต์สูงพอดีเสมอ

        # ปุ่ม
        row = QHBoxLayout()
        btn_add = QPushButton("เพิ่มลงตะกร้า")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border:none;border-radius:16px;padding:6px 12px;font-weight:700;}")
        btn_add.clicked.connect(lambda: (self.parent._cart_add(pid), QMessageBox.information(self, "ตะกร้า", "เพิ่มลงตะกร้าแล้ว ✅")))

        btn_more = QPushButton("รายละเอียด")
        btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_more.setStyleSheet("QPushButton{background:#edf7f1;border:1px solid #bcd9c8;border-radius:16px;padding:6px 12px;}")
        btn_more.clicked.connect(lambda: self.parent.show_product_detail(pid))

        row.addWidget(btn_add); row.addStretch(); row.addWidget(btn_more)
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
        bg_src = BG_WELCOME_B if os.path.exists(BG_WELCOME_B) else BG_WELCOME_A
        self.bg.setPixmap(QPixmap(bg_src).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size())
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(e)

# ========================= หน้า LANDING =========================
class MenuLandingPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__()
        self.parent = parent

        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        root = QVBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        BAR_H = 60
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:rgba(255,255,255,0.85);border-radius:20px;}")
        topBar.setFixedHeight(BAR_H)
        tb = QHBoxLayout(topBar); tb.setContentsMargins(0, 0, 0, 0); tb.setSpacing(10)

        logoPill = QFrame(); logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:20px;}")
        lp = QHBoxLayout(logoPill); lp.setContentsMargins(10,10,10,10)
        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(36,36, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom"); brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:14px;")
        lp.addWidget(icon); lp.addSpacing(6); lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        navPill = QFrame(); navPill.setStyleSheet("QFrame{background:#ffffff;border-radius:20px;}"); navPill.setFixedHeight(BAR_H)
        nv = QHBoxLayout(navPill); nv.setContentsMargins(30, 0, 30, 0); nv.setSpacing(96)

        def nav_btn(title, cb=None):
            b = QPushButton(title); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setFixedHeight(45)
            b.setStyleSheet("""
                QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;font-size:18px;padding:6px 16px;}
                QPushButton:hover{color:#007a46;}
            """)
            if cb: b.clicked.connect(cb)
            return b
        nv.addWidget(nav_btn("หน้าแรก", None))
        nv.addWidget(nav_btn("สินค้า", lambda: self._go_shop("", "")))
        nv.addWidget(nav_btn("ติดต่อ", None))
        tb.addWidget(navPill, 0)

        tb.addStretch()

        searchPill = QFrame(); searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:20px;}"); searchPill.setFixedSize(360, BAR_H)
        sv = QHBoxLayout(searchPill); sv.setContentsMargins(0,0,12,0)
        self.search_box = QLineEdit(); self.search_box.setPlaceholderText("ค้นหา"); self.search_box.setStyleSheet("QLineEdit{border:none;font-size:16px;}")
        btnSearch = QPushButton("🔍"); btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self._go_shop(self.search_box.text().strip(), ""))
        sv.addWidget(self.search_box); sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)

        tb.addSpacing(10)

        self.cart_badge = CartBadge(parent=self)
        self.cart_badge.btn.clicked.connect(lambda: self.parent.open_cart_dialog())
        self.cart_badge.btn.setFixedHeight(BAR_H - 6)
        tb.addWidget(self.cart_badge)

        self.user_badge = UserBadge(self)
        self.user_badge.set_on_click(lambda: self.parent.open_profile_dialog())
        tb.addWidget(self.user_badge)

        root.addWidget(topBar)

        self.hero_gap = 450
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

# ---------- แอปหลัก ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)

        self.cart = []  # เก็บ product_id
        self.current_user: dict | None = None

        #self.welcome_page       = WelcomePage(self)
        #self.login_page         = LoginPage(self)
        #self.register_page      = RegisterPage(self)
        self.menu_landing_page  = MenuLandingPage(self)
        self.product_list_page  = ProductListPage(self)

        #self.addWidget(self.welcome_page)
        #self.addWidget(self.login_page)
        #self.addWidget(self.register_page)
        self.addWidget(self.menu_landing_page)
        self.addWidget(self.product_list_page)
        self._update_cart_badges()

        #self.setCurrentWidget(self.welcome_page)

        if hasattr(self.menu_landing_page, "set_cart_count"):
            self.menu_landing_page.set_cart_count(len(self.cart))
        if hasattr(self.product_list_page, "set_cart_count"):
            self.product_list_page.set_cart_count(len(self.cart))

    def set_user(self, row_tuple):
        """รับ tuple จากตาราง users แล้วเก็บเป็น dict + อัปเดต badge ทุกหน้า"""
        # schema: id, username, email, password, image
        self.current_user = {
            "id":    row_tuple[0],
            "name":  row_tuple[1],
            "email": row_tuple[2],
            "image": row_tuple[4] or ""
        }
        self.menu_landing_page.refresh_user_badge(self.current_user)
        self.product_list_page.refresh_user_badge(self.current_user)

    def _get_user_by_id(self, uid: int):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("SELECT id,username,email,password,image FROM users WHERE id=?", (uid,))
        row = c.fetchone(); conn.close()
        return row

    #def open_profile_dialog(self):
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


    def start_checkout(self):
        if not self.cart:
            QMessageBox.information(self, "ชำระเงิน", "ตะกร้ายังว่างอยู่")
            return

        items, subtotal, vat, total = self._calc_totals()
        receipt_no = gen_receipt_no()
        customer = (self.current_user["name"] if self.current_user else "Guest")

        order = {
            "receipt_no": receipt_no,
            "date_str": now_human(),
            "shop_name": "Matcha Blossom",
            "shop_addr": "Khon Kaen, Thailand",
            "customer": customer,
            "items": items,
            "subtotal": subtotal,   # ก่อนภาษี
            "vat_rate": VAT_RATE,
            "vat": vat,
            "total": total,         # รวมสุทธิ (รวม VAT)
        }


        dlg = ReceiptDialog(self, order)
        dlg.exec()
        self._cart_clear()

    def open_cart_dialog(self):
        dlg = CartDialog(self, self)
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
        self.btn_logout = QPushButton("ออกจากระบบ"); self.btn_logout.setStyleSheet("QPushButton{color:#b00020;}")
        self.btn_save   = QPushButton("บันทึก"); self.btn_save.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border-radius:10px;padding:8px 16px;}")
        self.btn_cancel = QPushButton("ยกเลิก")
        row.addWidget(self.btn_logout); row.addStretch(); row.addWidget(self.btn_cancel); row.addWidget(self.btn_save)
        lay.addLayout(row)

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
        btn_png = QPushButton("บันทึก PNG")
        btn_print = QPushButton("พิมพ์…")
        btn_close = QPushButton("ปิด")
        row.addWidget(btn_png); row.addWidget(btn_print); row.addStretch(); row.addWidget(btn_close)
        v.addLayout(row)

        btn_png.clicked.connect(self._save_png)
        btn_print.clicked.connect(self._print_doc)
        btn_close.clicked.connect(self.accept)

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
        </table>

        <div style="height:1px;background:#ddd;margin:10px 0;"></div>

        <table style="width:100%; font-size:13px;">
            <tr>
            <th style="text-align:left;">Description</th>
            <th style="text-align:right;">Amount</th>
            </tr>
            {''.join(lines)}
        </table>

        <div style="height:1px;background:#ddd;margin:10px 0;"></div>

        <table style="width:100%; font-size:13px;">
        <tr><td>Subtotal (excl. VAT)</td>
            <td style="text-align:right;">{o['subtotal']:,.2f}</td></tr>
        <tr><td>VAT {int(o['vat_rate']*100)}%</td>
            <td style="text-align:right;">{o['vat']:,.2f}</td></tr>
        <tr>
            <td style="font-weight:800;">Grand Total (incl. VAT)</td>
            <td style="text-align:right; font-weight:800; font-size:16px;">{o['total']:,.2f}</td>
        </tr>
    </table>


        <div style="height:12px;"></div>
        <div style="text-align:center; font-size:11px;">#{barcode}#</div>

        <div style="height:12px;"></div>
        <div style="text-align:center; font-size:12px;">Thank you for shopping!</div>

        {spacer}
        </div>
        """


    def _save_png(self):
        suggested = f"Receipt_{self.order['receipt_no']}.png"
        path, _ = QFileDialog.getSaveFileName(self, "บันทึกเป็น PNG", suggested, "PNG Image (*.png)")
        if path:
            ok = self._current_pixmap.save(path, "PNG")
            if ok:
                QMessageBox.information(self, "บันทึกแล้ว", f"บันทึกไฟล์ {os.path.basename(path)} สำเร็จ")
            else:
                QMessageBox.warning(self, "ผิดพลาด", "บันทึกไม่สำเร็จ")

    def _print_doc(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dlg = QPrintDialog(printer, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.doc.print(printer)

# ---------- รันโปรแกรม ----------
if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        app.setFont(QFont("Noto Sans Thai", 12))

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
