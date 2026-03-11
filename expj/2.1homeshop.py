import sys, os, sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
    QLineEdit, QScrollArea, QGridLayout, QFrame, QStackedWidget
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QSize

DB_NAME = "matcha.db"

# ===== PATH รูปพื้นหลัง/ไอคอนหลัก =====
BG_WELCOME = r"C:\Users\ADMINS\Desktop\python\project\assets\bgmenu.png"
LOGO       = r"C:\Users\ADMINS\Desktop\python\project\assets\iconlogo.png"
ICON_ALL   = r"C:\Users\ADMINS\Desktop\python\project\assets\iconall.png"
ICON_TOOL  = r"C:\Users\ADMINS\Desktop\python\project\assets\icontool.png"
ICON_SWEET = r"C:\Users\ADMINS\Desktop\python\project\assets\iconsweet.png"

# ===== สินค้าใหม่ (อยู่หมวดเดียว: drink) =====
# โครง: (name, price, image_path, category, detail)
# ===== สินค้าใหม่ (ชื่อ, ราคา, พาธรูป, หมวด, รายละเอียด) =====
NEW_PRODUCTS = [
    # -------------------- ผงชาและชาเขียว (drink) --------------------
    ("Matcha Blossom Gold (Ceremonial 50g)", 350.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Gold.png", "drink",
     "สีเขียวทองละมุน กลิ่นหอมอ่อนนุ่ม รสนุ่มลึก | เหมาะ: ชงร้อนแบบพิธีชา"),

    ("Uji Ceremonial Matcha Premium (50g)", 320.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Uji Ceremonial Matcha Premium.png", "drink",
     "คัดใบอ่อนจาก Uji หอมหวานธรรมชาติ | เหมาะ: ชงร้อน/ดื่มตรง"),

    ("Okumidori Matcha Supreme (50g)", 290.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Okumidori Matcha Supreme.png", "drink",
     "พันธุ์เดี่ยวเข้มข้น ครีมมี่ ไม่ขม | เหมาะ: ดื่มตรง/ชาเย็น"),

    ("Matcha Blossom Pure Ritual (50g)", 270.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Pure Ritual.png", "drink",
     "เขียวเข้มสด กลมกล่อมแบบญี่ปุ่นแท้ | เหมาะ: ชงร้อนดั้งเดิม"),

    ("Matcha Blossom Café Blend (50g)", 230.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Café Blend.png", "drink",
     "เข้ม หอมละมุน คาเฟ่สไตล์ญี่ปุ่น | เหมาะ: ลาเต้/เฟรปเป้"),

    ("Matcha Everyday Blend (50g)", 220.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Everyday Blend.png", "drink",
     "รสนุ่ม สีสด ดื่มง่ายทุกวัน | เหมาะ: มัทฉะลาเต้/เย็น"),

    ("Matcha Sweet Green (50g)", 200.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Sweet Green.png", "drink",
     "สีพาสเทลหวานละมุน ดื่มง่าย | เหมาะ: เครื่องดื่มเย็น"),

    ("Hojicha Latte Powder (50g)", 180.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Hojicha Latte Powder.png", "drink",
     "ชาเขียวคั่วหอม นุ่ม ไม่ขม | เหมาะ: ลาเต้ร้อน/เย็น"),

    ("Matcha Blossom Culinary (50g)", 160.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Culinary.png", "drink",
     "เข้มข้น เหมาะงานเบเกอรี่/ไอศกรีม | เหมาะ: ขนม/ไอศกรีม"),

    ("Matcha Cooking Blend (50g)", 150.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Cooking Blend.png", "drink",
     "เข้มดี ราคาคุ้ม สีเขียวสด | เหมาะ: เค้ก/คุกกี้"),

    ("Matcha Mix for Smoothie (50g)", 140.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Mix for Smoothie.png", "drink",
     "ผงมัทฉะสดสำหรับเมนูปั่น | เหมาะ: โยเกิร์ต/สมูทตี้"),

    ("Matcha Dessert Mix (50g)", 130.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Dessert Mix.png", "drink",
     "สีพิสตาชิโออ่อน | เหมาะ: เค้ก/ครีม/มูส"),

    # -------------------- ขนม (dessert) --------------------
    # 1) Cookie Series
    ("Matcha Almond Cookie (100g)", 89.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Almond Cookie.png", "dessert",
     "คุกกี้ชาเขียวผสมอัลมอนด์อบกรอบ หอมเนยชา "),

    ("Matcha White Chocolate Cookie (6 ชิ้น)", 99.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha White Chocolate Cookie.png", "dessert",
     "มัทฉะผสมไวท์ช็อก หวานละมุน หอมชา&ครีม "),

    ("Matcha Butter Shortbread", 95.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Butter Shortbread.png", "dessert",
     "คุกกี้เนยเนื้อละลาย กลิ่นมัทฉะแท้ "),

    ("Matcha Biscotti", 85.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Biscotti.png", "dessert",
     "บิสคอตตี้ชาเขียวผสมอัลมอนด์ กรอบทนนาน"),

    # 2) Bar & Brownie Series
    ("Matcha Brownie Bar ", 89.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Brownie Bar.png", "dessert",
     "บราวนี่ชาเขียวเข้ม เนื้อแน่น "),

    ("Matcha White Fudge Bar (ชุด)", 95.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha White Fudge Bar.png", "dessert",
     "บราวนี่หนึบชาเขียวไวท์ช็อก หอมครีม "),

    ("Matcha Granola Bar (แท่ง)", 79.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Granola Bar.png", "dessert",
     "แท่งธัญพืชชาเขียว หวานน้อยเพื่อสุขภาพ"),

    # หมายเหตุ: คุณให้ไฟล์ชื่อ "Matcha Kit Bar.png" ผมแมพเป็น White Chocolate Bar (Premium) ตามไอเดีย
    ("Matcha White Chocolate Bar (Premium)", 109.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Kit Bar.png", "dessert",
     "บาร์มัทฉะเคลือบไวท์ช็อกโกแลต พรีเมียม "),

    # 3) Warabi Mochi
    ("Matcha Warabi Mochi (Original)", 79.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Warabi Mochi.png", "dessert",
     "วาราบิโมจิชาเขียวเคลือบผงมัทฉะเข้ม + Kuromitsu"),

    ("Matcha Warabi Mochi with Brown Sugar Syrup", 89.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Warabi Mochi with Brown Sugar Syrup.png", "dessert",
     "วาราบิโมจิชาเขียวราดน้ำผึ้งดำญี่ปุ่น  + ซองน้ำเชื่อม"),

    # 4) Nama Chocolate
    ("Nama Matcha Chocolate ", 129.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Nama Matcha Chocolate.png", "dessert",
     "ช็อกโกแลตสดมัทฉะเกรดพิธีชง เนื้อนุ่มละลายในปาก "),

    # -------------------- อุปกรณ์ชงชา & ชุดของขวัญ (tool) --------------------
    ("Chasen (ไม้ตีฟองชาไผ่แท้)", 250.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chasen (ไม้ตีฟองชาไผ่แท้).png", "tool",
     "Handcrafted bamboo whisk "),

    ("Chashaku (ช้อนตักมัทฉะไม้ไผ่)", 120.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chashaku (ช้อนตักมัทฉะไม้ไผ่).png", "tool",
    "Handcrafted bamboo"),

    ("Chawan (ถ้วยชงมัทฉะเซรามิก)", 390.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Chawan.png", "tool",
     "ถ้วยเซรามิก Handmade "),

    # Gift Sets (นับรวมใน tool)
    ("Matcha Blossom Signature Set", 690.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Signature Set.png", "tool",
     "Chasen + Chashaku + Mini Matcha Tin 30g  "),

    ("Matcha Blossom Artisan Set", 1190.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Artisan Set.png", "tool",
     "Chawan + Chasen + Chashaku + Premium Matcha Tin 50g (Uji)"),

    ("Matcha Blossom Master Set (Tea Ceremony Box)", 0.0,
     r"C:\Users\ADMINS\Desktop\python\project\assets\Matcha Blossom Master Set.png", "tool",
     "Chawan (Handmade JP) + Chasen + Chashaku+ Sifter + Matcha Tin 50g Uji "),
]



# ===== DB Init/Upgrade (มีคอลัมน์ detail) =====
def init_db(reset: bool = False, products: list[tuple] | None = None):
    conn = sqlite3.connect(DB_NAME)
    try:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            image_path TEXT,
            category TEXT,
            detail TEXT
        )""")

        # เพิ่มคอลัมน์ detail ถ้ายังไม่มี
        c.execute("PRAGMA table_info(products)")
        cols = [r[1] for r in c.fetchall()]
        if "detail" not in cols:
            c.execute("ALTER TABLE products ADD COLUMN detail TEXT")

        # 🟢 ย้ายหมวดเก่าทั้งหมดให้เป็น 'drink'
        c.execute("UPDATE products SET category='drink' WHERE category IN ('ceremonial','latte','culinary')")

        if reset:
            c.execute("DELETE FROM products")
            if products:
                c.executemany(
                    "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)", products
                )
            conn.commit()
            return

        c.execute("SELECT COUNT(*) FROM products")
        if c.fetchone()[0] == 0 and products:
            c.executemany(
                "INSERT INTO products(name,price,image_path,category,detail) VALUES (?,?,?,?,?)", products
            )
        conn.commit()
    finally:
        conn.close()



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

        # ---------- Layout หลัก ----------
        self.container = QWidget(self)
        root = QVBoxLayout(self.container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ===== Top Bar =====
        BAR_H = 60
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

        # ช่องค้นหา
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

        # ปุ่มตะกร้า / ผู้ใช้
        cart = QPushButton("🛒 ตะกร้า")
        cart.setFixedHeight(BAR_H - 6)
        cart.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:20px;padding:6px 18px;font-size:18px;font-weight:600;color:#0a2b1d;}")
        user = QPushButton("🧑 ผู้ใช้")
        user.setFixedHeight(BAR_H - 6)
        user.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:20px;padding:6px 18px;font-size:18px;font-weight:600;color:#0a2b1d;}")
        tb.addWidget(cart)
        tb.addWidget(user)
        root.addWidget(topBar)

        # ===== หมวดหมู่ (3 หมวด) =====
        cats = QHBoxLayout()
        cats.setSpacing(10)
        cats.setContentsMargins(12, 6, 12, 6)
        def chip(text, code):
            b = QPushButton(text)
            b.setCheckable(True)
            b.setStyleSheet("""
                QPushButton{background:rgba(255,255,255,.9); border-radius:18px; padding:10px 18px; font-weight:700;}
                QPushButton:checked{background:#00cc66; color:white;}
            """)
            b.clicked.connect(lambda: self.apply_filters(self.search_box.text().strip(), code))
            return b
        self.btn_all   = chip("ทั้งหมด", "")
        self.btn_drink = chip("ผงชาและชาเขียว", "drink")
        self.btn_tool  = chip("อุปกรณ์ชงชา", "tool")
        self.btn_des   = chip("ขนม", "dessert")

        for b in (self.btn_all, self.btn_drink, self.btn_tool, self.btn_des):
            cats.addWidget(b)
        
        root.addLayout(cats)
        # พื้นที่แสดงสินค้า
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("QScrollArea{border:none;}")
        self.content = QWidget()
        self.grid = QGridLayout(self.content)
        self.grid.setContentsMargins(24, 12, 24, 24)
        self.grid.setSpacing(16)
        self.scroll.setWidget(self.content)
        root.addWidget(self.scroll)

    def _go_home(self):
        if self.parent:
            self.parent.setCurrentWidget(self.parent.menu_landing_page)

    def _fetch(self, keyword, category):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        sql = "SELECT id,name,price,image_path,COALESCE(category,''),COALESCE(detail,'') FROM products"
        where, params = [], []
        if keyword:
            where.append("(LOWER(name) LIKE ? OR LOWER(category) LIKE ? OR LOWER(detail) LIKE ?)")
            kw = f"%{keyword.lower()}%"
            params += [kw, kw, kw]
        if category:
            where.append("category=?")
            params.append(category)
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY id DESC"
        c.execute(sql, params)
        rows = c.fetchall()
        conn.close()
        return rows

    def _card(self, pid, name, price, image_path, detail):
        card = QFrame()
        card.setStyleSheet("QFrame{background:rgba(255,255,255,.96); border-radius:22px;}")
        card.setMinimumSize(QSize(330, 360))
        v = QVBoxLayout(card)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(8)

        # รูปสินค้า
        img = QLabel()
        img.setFixedSize(306, 170)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        show_img = False
        if image_path and os.path.exists(image_path):
            pix = QPixmap(image_path)
            if not pix.isNull():
                img.setPixmap(pix.scaled(306, 170, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                show_img = True
        if not show_img:
            base = os.path.basename(image_path) if image_path else ""
            img.setText(f"ไม่พบรูป\n{base}")
            img.setStyleSheet("color:#777;")
        v.addWidget(img)

        # ชื่อ + ราคา
        name_lbl = QLabel(name)
        name_lbl.setStyleSheet("font-weight:700; font-size:16px;")
        price_lbl = QLabel(f"{price:,.2f} บาท")
        price_lbl.setStyleSheet("color:#0c5d2a; font-weight:800;")
        v.addWidget(name_lbl)
        v.addWidget(price_lbl)

        # รายละเอียดสั้น
        det = QLabel(detail if detail else "-")
        det.setWordWrap(True)
        det.setStyleSheet("color:#2d4938;")
        v.addWidget(det)

        # ปุ่ม: เพิ่มลงตะกร้า + รายละเอียด
        row = QHBoxLayout()
        btn_add = QPushButton("เพิ่มลงตะกร้า")
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border:none;border-radius:16px;padding:6px 12px;font-weight:700;}")
        btn_add.clicked.connect(lambda: self.parent.add_to_cart(pid))

        btn_more = QPushButton("รายละเอียด")
        btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_more.setStyleSheet("QPushButton{background:#edf7f1;border:1px solid #bcd9c8;border-radius:16px;padding:6px 12px;}")
        btn_more.clicked.connect(lambda: self.parent.show_product_detail(pid))

        row.addWidget(btn_add)
        row.addStretch()
        row.addWidget(btn_more)
        v.addLayout(row)

        return card

    def apply_filters(self, keyword, category):
        self.current_keyword, self.current_category = keyword, category
        self.btn_all.setChecked(category == "")
        self.btn_drink.setChecked(category == "drink")
        self.btn_tool.setChecked(category == "tool")
        self.btn_des.setChecked(category == "dessert")
    # ... (โค้ดเคลียร์ grid และวาดการ์ดเหมือนเดิม) ...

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

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.bg.resize(self.size())
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(e)


# ========================= หน้า LANDING (มีปุ่มครบ) =========================
class MenuLandingPage(QWidget):
    def __init__(self, parent: QStackedWidget | None = None):
        super().__init__()
        self.parent = parent

        # พื้นหลัง
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        # คอนเทนเนอร์หลัก
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ===== Top Bar =====
        BAR_H = 60
        topBar = QFrame()
        topBar.setStyleSheet("QFrame{background:rgba(255,255,255,0.85);border-radius:20px;}")
        topBar.setFixedHeight(BAR_H)
        tb = QHBoxLayout(topBar)
        tb.setContentsMargins(0, 0, 0, 0)
        tb.setSpacing(10)

        # โลโก้
        logoPill = QFrame()
        logoPill.setStyleSheet("QFrame{background:#eaf7eb;border-radius:20px;}")
        lp = QHBoxLayout(logoPill); lp.setContentsMargins(10,10,10,10)
        icon = QLabel()
        icon.setPixmap(QPixmap(LOGO).scaled(36,36, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        brand = QLabel("matcha\nblossom")
        brand.setStyleSheet("font-weight:700;color:#0b3d2e;font-size:14px;")
        lp.addWidget(icon); lp.addSpacing(6); lp.addWidget(brand)
        tb.addWidget(logoPill, 0)

        # เมนู
        navPill = QFrame()
        navPill.setStyleSheet("QFrame{background:#ffffff;border-radius:20px;}")
        navPill.setFixedHeight(BAR_H)
        nv = QHBoxLayout(navPill)
        nv.setContentsMargins(30, 0, 30, 0)
        nv.setSpacing(96)

        def nav_btn(title, cb=None):
            b = QPushButton(title); b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(45)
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

        # ค้นหา
        searchPill = QFrame()
        searchPill.setStyleSheet("QFrame{background:#f6fbf4;border:2px solid #0b3d2e;border-radius:20px;}")
        searchPill.setFixedSize(360, BAR_H)
        sv = QHBoxLayout(searchPill); sv.setContentsMargins(0,0,12,0)
        self.search_box = QLineEdit(); self.search_box.setPlaceholderText("ค้นหา")
        self.search_box.setStyleSheet("QLineEdit{border:none;font-size:16px;}")
        btnSearch = QPushButton("🔍"); btnSearch.setCursor(Qt.CursorShape.PointingHandCursor)
        btnSearch.setStyleSheet("QPushButton{border:none;background:#eaf5e7;border-radius:14px;padding:4px 10px;font-size:18px;}")
        btnSearch.clicked.connect(lambda: self._go_shop(self.search_box.text().strip(), ""))
        sv.addWidget(self.search_box); sv.addWidget(btnSearch)
        tb.addWidget(searchPill, 0)

        tb.addSpacing(10)

        # ตะกร้า/ผู้ใช้
        cartPill = QPushButton("🛒 ตะกร้า"); cartPill.setFixedHeight(BAR_H-6)
        cartPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:20px;padding:6px 18px;font-size:18px;font-weight:600;color:#0a2b1d;}")
        userPill = QPushButton("🧑 ผู้ใช้"); userPill.setFixedHeight(BAR_H-6)
        userPill.setStyleSheet("QPushButton{background:#e8f5ea;border-radius:20px;padding:6px 18px;font-size:18px;font-weight:600;color:#0a2b1d;}")
        tb.addWidget(cartPill); tb.addWidget(userPill)

        root.addWidget(topBar)

        self.hero_gap = 450
        gap = QWidget(); gap.setFixedHeight(self.hero_gap)
        gap.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        root.addWidget(gap)

        # ปุ่ม shop ลอย
        self.shop_float = QPushButton("shop  →", self)
        self.shop_float.setCursor(Qt.CursorShape.PointingHandCursor)
        self.shop_float.setStyleSheet("""
            QPushButton{background:#fff;color:#00a15a;font-weight:800;border-radius:24px;padding:10px 18px;font-size:18px;}
            QPushButton:hover{background:#e8ffee;}
        """)
        self.shop_float.clicked.connect(lambda: self._go_shop("", ""))

        spacer = QWidget(); spacer.setFixedHeight(8)
        root.addWidget(spacer)

        # ===== การ์ดหมวด 4 ใบล่าง (แสดงเมนูหลัก) =====
        cats_wrap = QHBoxLayout(); cats_wrap.setSpacing(14); cats_wrap.setContentsMargins(12, 6, 12, 12)
        root.addLayout(cats_wrap)

        def cat_card(icon_path, title, hint, code, bg_css):
            card = QFrame(); card.setFixedSize(360, 220)
            card.setStyleSheet(f"QFrame{{background:{bg_css};border-radius:18px;}}")
            v = QVBoxLayout(card); v.setContentsMargins(10,12,10,12); v.setSpacing(6)

            top = QHBoxLayout()
            name = QLabel(title); name.setStyleSheet("font-size:16px;font-weight:700;color:#0b1320;")
            ic = QLabel(); ic.setPixmap(QPixmap(icon_path).scaled(60,60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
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
        cats_wrap.addWidget(cat_card(LOGO,       "ผงชาและชาเขียว",       "พิธีชง / ดื่มตรง",   "ceremonial", "rgba(225,247,240,.98)"))
        cats_wrap.addWidget(cat_card(ICON_TOOL,  "อุปกรณ์ชงชา",            "อุปกรณ์ชงชา",    "latte", "rgba(240,248,232,.98)"))
        cats_wrap.addWidget(cat_card(ICON_SWEET, "ขนม",         "ขนม / เบเกอรี่",      "culinary", "rgba(250,245,235,.98)"))

    def _go_shop(self, keyword: str, category: str):
        if not self.parent:
            return
        self.parent.product_list_page.apply_filters(keyword, category)
        self.parent.setCurrentWidget(self.parent.product_list_page)

    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())
        self.shop_float.setGeometry(40, max(450, int(self.hero_gap * 0.6)), 120, 48)
        super().resizeEvent(e)


# ---------- แอปหลัก ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)

        self.cart = []  # เก็บ product_id

        self.menu_landing_page = MenuLandingPage(self)
        self.product_list_page = ProductListPage(self)

        self.addWidget(self.menu_landing_page)
        self.addWidget(self.product_list_page)
        self.setCurrentWidget(self.menu_landing_page)

    # เพิ่มสินค้าลงตะกร้า
    def add_to_cart(self, product_id: int):
        self.cart.append(product_id)
        QMessageBox.information(self, "ตะกร้า", "เพิ่มลงตะกร้าแล้ว ✅")

    # อ่านข้อมูลสินค้าแบบ 1 แถว
    def _get_product(self, pid: int):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT id,name,price,image_path,category,detail FROM products WHERE id=?", (pid,))
        row = c.fetchone()
        conn.close()
        return row

    # เปิดหน้าต่างรายละเอียด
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

        pic = QLabel()
        pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if img and os.path.exists(img) and not QPixmap(img).isNull():
            pic.setPixmap(QPixmap(img).scaled(520, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            pic.setText("ไม่พบรูป")
            pic.setStyleSheet("color:#777;")
        lay.addWidget(pic)

        lay.addWidget(QLabel(f"<b>ราคา:</b> {price:,.2f} บาท"))
        lay.addWidget(QLabel(f"<b>หมวด:</b> {cat or '-'}"))
        txt = QLabel(detail or "-")
        txt.setWordWrap(True)
        lay.addWidget(txt)

        btn = QPushButton("เพิ่มลงตะกร้า")
        btn.setStyleSheet("QPushButton{background:#00b56a;color:#fff;border:none;border-radius:16px;padding:8px 14px;font-weight:700;}")
        btn.clicked.connect(lambda: (self.add_to_cart(pid), dlg.close()))
        lay.addWidget(btn, 0, Qt.AlignmentFlag.AlignRight)

        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dlg.setFixedWidth(600)
        dlg.show()

def _fatal(msg: str):
    # เรียกได้แม้ยังไม่ได้สร้าง MainApp
    try:
        QMessageBox.critical(None, "เกิดข้อผิดพลาด", msg)
    except Exception:
        print("FATAL:", msg, file=sys.stderr)

# ---------- รันโปรแกรม ----------
if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        app.setFont(QFont("Noto Sans Thai", 12))

        # ===== ล้าง+ใส่ใหม่ครั้งเดียวถ้าจำเป็น =====
        RESET_ON_START = False  #True # <<< ตั้ง True แค่ครั้งแรกเพื่อ seed DB ใหม่
        init_db(reset=RESET_ON_START, products=NEW_PRODUCTS)

        # ===== ตรวจพาธรูป (จะแสดงชื่อไฟล์ที่หาย แต่ไม่บังคับให้หยุดรัน) =====
        missing = []
        for _, _, img, _, _ in NEW_PRODUCTS:
            if img and not os.path.exists(img):
                missing.append(img)
        if missing:
            print("[เตือน] ไฟล์รูปไม่พบจำนวน", len(missing))
            for p in missing[:10]:
                print(" -", p)
            # แจ้งเตือนในกล่องข้อความ (ไม่หยุดรัน)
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


   
