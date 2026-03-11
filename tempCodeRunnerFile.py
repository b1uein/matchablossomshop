import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QLineEdit, QMessageBox, QFileDialog, QGraphicsDropShadowEffect,
    QScrollArea, QGridLayout, QFrame, QSpacerItem, QSizePolicy
)
from PyQt6.QtGui import QPixmap, QFont, QColor, QPainter, QPainterPath
from PyQt6.QtCore import Qt, QSize

DB_NAME = "matcha.db"

# -------- PATH รูป (แก้เป็นไฟล์ของคุณได้) --------
# -------- PATH รูป --------
BG_WELCOME = r"C:\Users\ADMINS\Desktop\python\project\assets\bgmenu.png"        # พื้นหลังหน้าแรก/เมนู
BG_FORM    = r"C:\Users\ADMINS\Desktop\python\project\assets\register2.png"
LOGO       = r"C:\Users\ADMINS\Desktop\python\project\assets\iconlogo.png"      # โลโก้มุมซ้าย
ICON_ALL   = r"C:\Users\ADMINS\Desktop\python\project\assets\iconall.png"       # สินค้าทั้งหมด
ICON_TOOL  = r"C:\Users\ADMINS\Desktop\python\project\assets\icontool.png"      # อุปกรณ์ชงชา
ICON_SWEET = r"C:\Users\ADMINS\Desktop\python\project\assets\iconsweet.png"     # ขนมชาเขียว


# -------- DB --------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        image TEXT
    )""")

    # ตารางสินค้า
    c.execute("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price REAL,
        image_path TEXT,
        category TEXT
    )""")

    # seed สินค้าตัวอย่าง (ครั้งแรกเท่านั้น)
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        demo = [
            ("Matcha Powder Premium", 120.0, "", "drink"),
            ("Ceremonial Matcha", 220.0, "", "drink"),
            ("Sencha Leaf", 89.0, "", "drink"),
            ("Hojicha Leaf", 95.0, "", "drink"),
            ("Chasen (ไม้ตีชา)", 180.0, "", "tool"),
            ("Chashaku (ช้อนชา)", 120.0, "", "tool"),
            ("Matcha Cookie", 35.0, "", "dessert"),
            ("Warabi Mochi Matcha", 45.0, "", "dessert"),
        ]
        c.executemany(
            "INSERT INTO products(name, price, image_path, category) VALUES (?,?,?,?)",
            demo
        )

    conn.commit()
    conn.close()


# ---------- Welcome Page ----------
class WelcomePage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        self.btn = QPushButton("Let's Shop", self)
        self.btn.setFixedSize(300, 60)
        self.btn.setFont(QFont("Comic Sans MS", 20, QFont.Weight.Bold))
        self.btn.setStyleSheet("""
            QPushButton { background-color: #D9D9D9; border-radius: 30px; }
            QPushButton:hover { background-color: #8cde88; }
        """)
        self.btn.clicked.connect(lambda: self.parent.setCurrentIndex(1))

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size())

        bw, bh = self.btn.width(), self.btn.height()
        x = (self.width() - bw) // 2
        y = self.height() - bh - 80
        self.btn.setGeometry(x, y, bw, bh)
        super().resizeEvent(e)


# ---------- Login Page ----------
class LoginPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        self.form_widget = QWidget(self)
        self.form_widget.setFixedSize(700, 750)
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40); shadow.setXOffset(5); shadow.setYOffset(5)
        shadow.setColor(QColor(100, 200, 150, 160))
        self.form_widget.setGraphicsEffect(shadow)

        v = QVBoxLayout(self.form_widget); v.setContentsMargins(40, 20, 40, 20)

        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        v.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Sign In"); title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter); v.addWidget(title)

        self.username_or_email = QLineEdit(); self.username_or_email.setPlaceholderText("Email or Username")
        self.password = QLineEdit(); self.password.setPlaceholderText("Password"); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        for field in (self.username_or_email, self.password):
            field.setFixedSize(400, 50)
            field.setStyleSheet("QLineEdit{border:1px solid gray; border-radius:25px; padding-left:15px;}")
            v.addWidget(field, alignment=Qt.AlignmentFlag.AlignHCenter)

        login_btn = QPushButton("Sign In"); login_btn.setFixedSize(400, 50)
        login_btn.setStyleSheet("""
            QPushButton { background-color:#00cc66; color:white; font-size:16px; border-radius:25px; font-weight:bold; }
            QPushButton:hover { background-color:#00994d; }
        """)
        login_btn.clicked.connect(self.check_login)
        v.addWidget(login_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        register_link = QPushButton("Don’t have an account? Create one")
        register_link.setStyleSheet("color: blue; background: none; border: none; text-decoration: underline;")
        register_link.clicked.connect(lambda: self.parent.setCurrentIndex(2))
        v.addWidget(register_link, alignment=Qt.AlignmentFlag.AlignHCenter)

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_FORM).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size())
        w, h = self.form_widget.width(), self.form_widget.height()
        x = self.width() - w - 60; y = (self.height() - h) // 2
        self.form_widget.setGeometry(x, y, w, h)
        super().resizeEvent(e)

    def check_login(self):
        u, p = self.username_or_email.text().strip(), self.password.text().strip()
        if not u or not p:
            QMessageBox.warning(self, "Error", "Please fill in all fields"); return

        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("SELECT * FROM users WHERE (username=? OR email=?) AND password=?", (u, u, p))
        user = c.fetchone(); conn.close()

        if user:
            QMessageBox.information(self, "Success", f"Welcome {user[1]}")
            # ไปหน้า 1 (Landing)
            self.parent.setCurrentWidget(self.parent.menu_landing_page)
        else:
            QMessageBox.warning(self, "Error", "Invalid username/email or password")


# ---------- Register Page ----------
class RegisterPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.selected_image = None
        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()

        self.form_widget = QWidget(self); self.form_widget.setFixedSize(700, 750)
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        v = QVBoxLayout(self.form_widget); v.setContentsMargins(40, 20, 40, 20)

        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        v.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Create Account"); title.setFont(QFont("Cormorant Garamond", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter); v.addWidget(title)

        self.image_preview = QLabel(); self.image_preview.setFixedSize(140, 140)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("border:2px dashed #888; border-radius:70px; color:#666; font-size:12pt;")
        self.image_preview.setText("Upload\nImage")
        v.addWidget(self.image_preview, alignment=Qt.AlignmentFlag.AlignHCenter)

        upload_btn = QPushButton("Upload Profile Image"); upload_btn.setFixedSize(300, 40)
        upload_btn.clicked.connect(self.upload_image); v.addWidget(upload_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.username = QLineEdit(); self.username.setPlaceholderText("Full name"); self.username.setFixedSize(400, 50)
        self.email = QLineEdit(); self.email.setPlaceholderText("Email"); self.email.setFixedSize(400, 50)
        self.password = QLineEdit(); self.password.setPlaceholderText("Password (min. 6 chars)")
        self.password.setEchoMode(QLineEdit.EchoMode.Password); self.password.setFixedSize(400, 50)
        self.confirm = QLineEdit(); self.confirm.setPlaceholderText("Confirm password")
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password); self.confirm.setFixedSize(400, 50)

        for f in (self.username, self.email, self.password, self.confirm):
            f.setStyleSheet("QLineEdit{border:1px solid gray; border-radius:25px; padding-left:15px; font-size:14px;}")
            v.addWidget(f, alignment=Qt.AlignmentFlag.AlignHCenter)

        reg_btn = QPushButton("Create Account"); reg_btn.setFixedSize(400, 50)
        reg_btn.setStyleSheet("""
            QPushButton{ background-color:#00cc66; color:white; font-size:16px; border-radius:25px; font-weight:bold; }
            QPushButton:hover{ background-color:#00994d; }
        """)
        reg_btn.clicked.connect(self.register_user)
        v.addWidget(reg_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        login_link = QPushButton("Already have an account? Sign In")
        login_link.setStyleSheet("color: blue; background: none; border: none; text-decoration: underline;")
        login_link.clicked.connect(lambda: self.parent.setCurrentIndex(1))
        v.addWidget(login_link, alignment=Qt.AlignmentFlag.AlignHCenter)

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_FORM).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size())
        w, h = self.form_widget.width(), self.form_widget.height()
        x = self.width() - w - 60; y = (self.height() - h) // 2
        self.form_widget.setGeometry(x, y, w, h)
        super().resizeEvent(e)

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            pixmap = QPixmap(file_path).scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                               Qt.TransformationMode.SmoothTransformation)
            result = QPixmap(140, 140); result.fill(Qt.GlobalColor.transparent)
            painter = QPainter(result); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            path = QPainterPath(); path.addEllipse(0, 0, 140, 140)
            painter.setClipPath(path); painter.drawPixmap(0, 0, pixmap); painter.end()
            self.image_preview.setPixmap(result)
            self.selected_image = file_path

    def register_user(self):
        u = self.username.text().strip(); e = self.email.text().strip()
        p = self.password.text().strip(); cp = self.confirm.text().strip()
        if not u or not e or not p or not cp:
            QMessageBox.warning(self, "Error", "Please fill in all fields"); return
        if len(p) < 6:
            QMessageBox.warning(self, "Error", "Password must be at least 6 characters"); return
        if p != cp:
            QMessageBox.warning(self, "Error", "Passwords do not match"); return

        try:
            conn = sqlite3.connect(DB_NAME); c = conn.cursor()
            c.execute("INSERT INTO users(username, email, password, image) VALUES (?,?,?,?)", (u, e, p, self.selected_image or ""))
            conn.commit()
            QMessageBox.information(self, "Success", "Account created successfully!")
            self.parent.setCurrentIndex(1)
        except Exception as ex:
            QMessageBox.critical(self, "Database Error", str(ex))
        finally:
            conn.close()


# ---------- หน้า 1 : Landing/หมวด ----------
class MenuLandingPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent

        # พื้นหลัง = bgmenu.png
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        self.container = QWidget(self)
        root = QVBoxLayout(self.container)
        root.setContentsMargins(24, 18, 24, 18)
        root.setSpacing(16)

        # ===== TopBar (กรอบมน + ค้นหาสั้นลง) =====
        # ===== TopBar (กรอบมน + ค้นหาสั้นลง) =====
BAR_H = 50  # << ความสูงมาตรฐานของบาร์ และให้เท่ากับช่องค้นหา

topBar = QFrame()
topBar.setStyleSheet("QFrame { background: rgba(255,255,255,0.85); border-radius: 20px; }")
topBar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
topBar.setFixedHeight(BAR_H)  # << ล็อกความสูงให้เท่าช่องค้นหา

tb = QHBoxLayout(topBar)
tb.setContentsMargins(12, 0, 12, 0)   # << เอา margin บน/ล่างออก เพื่อความสูงรวม = 50 พอดี
tb.setSpacing(10)

# โลโก้ pill
logoPill = QFrame()
logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:18px;}")
logoPill.setFixedHeight(BAR_H)  # << เท่ากับบาร์
lp = QHBoxLayout(logoPill); lp.setContentsMargins(10, 8, 10, 8)
icon = QLabel()
icon.setPixmap(QPixmap(LOGO).scaled(30, 30, Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation))
brand = QLabel("matcha\nblossom"); brand.setStyleSheet("font-weight:700;color:#0b3d2e;")
lp.addWidget(icon); lp.addSpacing(6); lp.addWidget(brand)
tb.addWidget(logoPill, 0)

# เมนูข้อความ
navPill = QFrame()
navPill.setStyleSheet("QFrame{background:#ffffff;border-radius:18px;}")
navPill.setFixedHeight(BAR_H)  # << เท่ากับบาร์
nv = QHBoxLayout(navPill); nv.setContentsMargins(18, 0, 18, 0)
for t in ["หน้าแรก","สินค้า","ติดต่อ"]:
    b = QPushButton(t)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setStyleSheet("QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;}")
    if t == "สินค้า":
        b.clicked.connect(lambda: self.open_list(""))
    nv.addWidget(b)
tb.addWidget(navPill, 0)

# ค้นหา (สั้นลง + สูงเท่าบาร์)
searchPill = QFrame()
searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:18px;}")
searchPill.setFixedSize(200, BAR_H)  # << ความกว้าง 200 สูงเท่าบาร์
sv = QHBoxLayout(searchPill); sv.setContentsMargins(10, 0, 10, 0)
self.search_dummy = QLineEdit(); self.search_dummy.setPlaceholderText("ค้นหา")
self.search_dummy.setStyleSheet("QLineEdit{border:none;}")
btnSearch = QPushButton("🔍")
btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:2px 8px;}")
btnSearch.clicked.connect(lambda: self.open_list(self.search_dummy.text().strip()))
sv.addWidget(self.search_dummy); sv.addWidget(btnSearch)
tb.addWidget(searchPill, 0)

tb.addStretch()

# ปุ่ม user/cart (สูงเท่าบาร์)
cartPill = QPushButton("🛒")
cartPill.setFixedHeight(BAR_H)
cartPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:18px;padding:0 12px;}")
userPill = QPushButton("🧑 user")
userPill.setFixedHeight(BAR_H)
userPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:18px;padding:0 12px;}")
tb.addWidget(cartPill); tb.addWidget(userPill)
root.addWidget(topBar)

        # โลโก้ pill
        logoPill = QFrame()
        logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:18px;}")
        lp = QHBoxLayout(logoPill); lp.setContentsMargins(10,6,10,6)
        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(34,34, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom")
        brand.setStyleSheet("font-weight:700;color:#0b3d2e;")
        lp.addWidget(icon); lp.addSpacing(6); lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        # เมนูข้อความ
        navPill = QFrame()
        navPill.setStyleSheet("QFrame{background:#ffffff;border-radius:18px;}")
        nv = QHBoxLayout(navPill); nv.setContentsMargins(18,6,18,6)
        for t in ["หน้าแรก","สินค้า","ติดต่อ"]:
            b = QPushButton(t)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet("QPushButton{background:transparent;border:none;font-weight:700;color:#0a2b1d;}")
            if t == "สินค้า":
                b.clicked.connect(lambda: self.open_list(""))
            nv.addWidget(b)
        tb.addWidget(navPill, 0)

        # ค้นหา (สั้นลง)
        searchPill = QFrame()
        searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:18px;}")
        searchPill.setFixedSize(200,50)  # << สั้นลง
        sv = QHBoxLayout(searchPill); sv.setContentsMargins(10,4,10,4)
        self.search_dummy = QLineEdit(); self.search_dummy.setPlaceholderText("ค้นหา")
        self.search_dummy.setStyleSheet("QLineEdit{border:none;}")
        btnSearch = QPushButton("🔍")
        btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:2px 8px;}")
        btnSearch.clicked.connect(lambda: self.open_list(self.search_dummy.text().strip()))
        sv.addWidget(self.search_dummy); sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)

        tb.addStretch()

        # ปุ่ม user/cart
        cartPill = QPushButton("🛒")
        cartPill.setFixedHeight(40)
        cartPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:18px;padding:0 12px;}")
        userPill = QPushButton("🧑 user")
        userPill.setFixedHeight(40)
        userPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:18px;padding:0 12px;}")
        tb.addWidget(cartPill); tb.addWidget(userPill)
        root.addWidget(topBar)

        # ===== Hero =====
        hero = QVBoxLayout()
        title = QLabel("MATCHA BLOSSOM")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("color:#f2fff4;font-size:44px;font-weight:900;letter-spacing:4px;")
        sub = QLabel("คัดสรรชาเขียวคุณภาพดี เพื่อมอบประสบการณ์การดื่มชาที่ยอดเยี่ยม")
        sub.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        sub.setStyleSheet("color:#ecfff0;")
        hero.addWidget(title); hero.addWidget(sub)

        cta = QPushButton("shop  →")
        cta.setFixedSize(140, 40)
        cta.setCursor(Qt.CursorShape.PointingHandCursor)
        cta.setStyleSheet("QPushButton{background:#fff;border-radius:20px;font-weight:800;color:#00a15a;}")
        cta.clicked.connect(lambda: self.open_list(""))
        hero.addWidget(cta, 0, Qt.AlignmentFlag.AlignHCenter)
        root.addLayout(hero)

        # ===== การ์ดหมวด (ทำให้เล็กลง) =====
        cats = QHBoxLayout(); cats.setSpacing(14)

        def cat_card(icon_path, title, hint, cat_code):
            card = QFrame()
            # เล็กลง: กว้าง 300 สูง 230
            card.setFixedSize(350, 240)
            card.setStyleSheet("QFrame{background:rgba(240,255,240,.92); border-radius:18px;}")
            v = QVBoxLayout(card); v.setContentsMargins(14,12,14,12); v.setSpacing(6)

            top = QHBoxLayout()
            name = QLabel(title)
            name.setStyleSheet("font-size:16px; font-weight:700; color:#0b1320;")
            ic = QLabel()
            ic.setPixmap(QPixmap(icon_path).scaled(50,50, Qt.AspectRatioMode.KeepAspectRatio,
                                                   Qt.TransformationMode.SmoothTransformation))
            top.addWidget(name); top.addStretch(); top.addWidget(ic)
            v.addLayout(top)

            sub = QLabel(hint); sub.setStyleSheet("color:#3b5d4a;")
            v.addWidget(sub); v.addStretch()

            b = QPushButton("shop")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(32)
            b.setStyleSheet("""
                QPushButton{background:#ffffff;border:2px solid #b7d8c0;border-radius:16px;color:#294b33;padding:2px 12px;}
                QPushButton:hover{background:#f6fff8;}
            """)
            b.clicked.connect(lambda: self.open_list("" if cat_code=="__all__" else "", cat_code))
            v.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
            return card

        cats.addWidget(cat_card(ICON_ALL,   "สินค้าทั้งหมด",     "ดูทั้งหมด",            "__all__"))
        cats.addWidget(cat_card(LOGO,       "ผงชาและชาเขียว",     "matcha & leaf",        "drink"))
        cats.addWidget(cat_card(ICON_TOOL,  "อุปกรณ์ชงชา",        "tools & whisk",        "tool"))
        cats.addWidget(cat_card(ICON_SWEET, "ขนม",                "dessert & sweets",     "dessert"))
        root.addLayout(cats)

    def open_list(self, keyword: str = "", category: str = ""):
        self.parent.product_list_page.apply_filters(keyword, category)
        self.parent.setCurrentWidget(self.parent.product_list_page)

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(e)


# ---------- หน้า 2 : รายการสินค้า ----------
class ProductListPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.current_keyword = ""
        self.current_category = ""

        self.bg = QLabel(self); self.bg.setScaledContents(True); self.bg.lower()
        self.container = QWidget(self)

        root = QVBoxLayout(self.container); root.setContentsMargins(24, 16, 24, 24); root.setSpacing(12)

        # Topbar (เหมือนหน้า 1)
        top = QHBoxLayout(); top.setSpacing(12)
        logoPill = QFrame(); logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:24px;}")
        lp = QHBoxLayout(logoPill); lp.setContentsMargins(12,6,12,6)
        icon = QLabel(); icon.setPixmap(QPixmap(LOGO).scaled(40,40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom"); brand.setStyleSheet("font-weight:700;color:#0b3d2e;")
        lp.addWidget(icon); lp.addSpacing(8); lp.addWidget(brand)
        top.addWidget(logoPill, 0)

        # แถบเมนูชื่อหน้า
        title = QLabel("สินค้า"); title.setStyleSheet("font-size:20px;font-weight:800;color:#0a2b1d;")
        top.addWidget(title); top.addStretch()

        # search
        # search (ย่อความกว้าง)
        searchPill = QFrame()
        searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:18px;}")
        searchPill.setFixedSize(200,50)  # << เพิ่มบรรทัดนี้
        sv = QHBoxLayout(searchPill); sv.setContentsMargins(10,4,10,4)


        # Category row
        catrow = QHBoxLayout(); catrow.setSpacing(10)
        def cat_button(text, code):
            b = QPushButton(text); b.setCheckable(True)
            b.setStyleSheet("""
                QPushButton{background:rgba(255,255,255,.9); border-radius:18px; padding:8px 16px; font-weight:700;}
                QPushButton:checked{background:#00cc66; color:white;}
            """)
            b.clicked.connect(lambda: self.apply_filters(self.search_box.text().strip(), code))
            return b
        self.btn_all  = cat_button("ทั้งหมด", "")
        self.btn_drink= cat_button("ผงชาและชาเขียว", "drink")
        self.btn_tool = cat_button("อุปกรณ์ชงชา", "tool")
        self.btn_des  = cat_button("ขนม", "dessert")
        for b in (self.btn_all, self.btn_drink, self.btn_tool, self.btn_des): catrow.addWidget(b)
        root.addLayout(catrow)

        # Product grid
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True)
        self.content = QWidget(); self.grid = QGridLayout(self.content); self.grid.setSpacing(16)
        self.scroll.setWidget(self.content); root.addWidget(self.scroll)

    def _fetch(self, keyword, category):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        sql = "SELECT id,name,price,image_path,COALESCE(category,'') FROM products"
        where, params = [], []
        if keyword:
            where.append("(LOWER(name) LIKE ? OR LOWER(category) LIKE ?)")
            kw = f"%{keyword.lower()}%"; params += [kw, kw]
        if category:
            where.append("category=?"); params.append(category)
        if where: sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY id DESC"
        c.execute(sql, params)
        rows = c.fetchall(); conn.close()
        return rows

    def _add_card(self, pid, name, price, image_path):
        card = QFrame(); card.setStyleSheet("QFrame{background:rgba(255,255,255,.92); border-radius:22px;}")
        card.setMinimumSize(QSize(300, 280))
        v = QVBoxLayout(card); v.setContentsMargins(12,12,12,12); v.setSpacing(8)

        img = QLabel(); img.setFixedSize(276, 150); img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if image_path:
            img.setPixmap(QPixmap(image_path).scaled(276,150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            img.setText("No Image"); img.setStyleSheet("color:#777;")
        v.addWidget(img)

        name_lbl = QLabel(name); name_lbl.setStyleSheet("font-weight:700;")
        price_lbl = QLabel(f"{price:,.2f} บาท"); price_lbl.setStyleSheet("color:#0c5d2a; font-weight:800;")
        v.addWidget(name_lbl); v.addWidget(price_lbl)

        # qty step
        row = QHBoxLayout()
        minus = QPushButton("−"); minus.setFixedSize(32,32)
        qty   = QLabel("1"); qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plus  = QPushButton("+"); plus.setFixedSize(32,32)
        for b in (minus, plus):
            b.setStyleSheet("QPushButton{background:#eaf7eb;border-radius:8px;font-size:18px;}")
        def inc(): qty.setText(str(int(qty.text())+1))
        def dec():
            q = max(1, int(qty.text())-1)
            qty.setText(str(q))
        plus.clicked.connect(inc); minus.clicked.connect(dec)
        row.addWidget(minus); row.addWidget(qty); row.addWidget(plus); row.addStretch()

        add = QPushButton("เพิ่มลงตะกร้า")
        add.setStyleSheet("QPushButton{background:#00cc66;color:white;border-radius:16px;padding:6px 12px; font-weight:700;}")
        # ปัจจุบันยังไม่ทำระบบตะกร้า จึงเด้งแจ้งเตือนเฉย ๆ
        add.clicked.connect(lambda: QMessageBox.information(self, "Cart", f"เพิ่ม {name} x{qty.text()} แล้ว (ตัวอย่าง)"))
        row.addWidget(add)
        v.addLayout(row)
        return card

    def apply_filters(self, keyword: str, category: str):
        self.current_keyword, self.current_category = keyword, category

        # toggle ปุ่มหมวด
        self.btn_all.setChecked(category == "")
        self.btn_drink.setChecked(category == "drink")
        self.btn_tool.setChecked(category == "tool")
        self.btn_des.setChecked(category == "dessert")

        # ล้างกริด
        while self.grid.count():
            it = self.grid.takeAt(0); w = it.widget()
            if w: w.deleteLater()

        rows = self._fetch(keyword, category)
        if not rows:
            self.grid.addWidget(QLabel("ไม่พบสินค้า"), 0, 0)
            return

        cols = 4
        for i,(pid,name,price,image_path,cat) in enumerate(rows):
            r,c = divmod(i, cols)
            self.grid.addWidget(self._add_card(pid,name,price,image_path), r, c)

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size()); self.container.setGeometry(0,0,self.width(),self.height())
        super().resizeEvent(e)

# ---------- Main Application ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        init_db()

        self.welcome_page        = WelcomePage(self)
        self.login_page          = LoginPage(self)
        self.register_page       = RegisterPage(self)
        self.menu_landing_page   = MenuLandingPage(self)   # หน้า 1
        self.product_list_page   = ProductListPage(self)   # หน้า 2

        self.addWidget(self.welcome_page)       # index 0
        self.addWidget(self.login_page)         # index 1
        self.addWidget(self.register_page)      # index 2
        self.addWidget(self.menu_landing_page)  # index 3
        self.addWidget(self.product_list_page)  # index 4

        self.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.setWindowTitle("Matcha Blossom")
    window.showMaximized()
    sys.exit(app.exec())
