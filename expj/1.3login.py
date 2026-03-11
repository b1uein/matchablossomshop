import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QLineEdit, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt6.QtGui import QPixmap, QFont, QColor
from PyQt6.QtCore import Qt

DB_NAME = "matcha.db"

# -------- PATH รูป --------
BG_FORM = r"C:\Users\ADMINS\Desktop\python\project\assets\register2.png"
LOGO = r"C:\Users\ADMINS\Desktop\python\project\assets\assetslogo.png"
ICONS = [
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon1.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon2.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon3.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon4.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon5.png"
]

# -------- MARGIN / SPACING CONFIG --------
LOGO_ICON_MARGIN = 50       # ระยะห่างระหว่างโลโก้กับไอคอน
ICON_TITLE_MARGIN = 20     # ระยะห่างระหว่างไอคอนกับ "sign in"
TITLE_FIELD_MARGIN =  20  # ระยะห่างระหว่าง "sign in" กับช่องกรอก
BOTTOM_STRETCH = 5          # Stretch ด้านล่างฟอร์ม

# ---------- Database ----------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        image TEXT
    )
    ''')
    conn.commit()
    conn.close()


# ---------- Login Page ----------
class LoginPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent

        # ---------- พื้นหลัง ----------
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        # ---------- กล่องฟอร์ม ----------
        self.form_widget = QWidget(self)
        self.form_widget.setFixedWidth(700)
        self.form_widget.setFixedHeight(750)   # ✅ ล็อกเฉพาะความกว้าง
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40)
        shadow.setXOffset(5)
        shadow.setYOffset(5)
        shadow.setColor(QColor(100, 200, 150, 160))
        self.form_widget.setGraphicsEffect(shadow)

        # ---------- Layout หลัก ----------
        form_layout = QVBoxLayout(self.form_widget)
        form_layout.setContentsMargins(40, 20, 40, 20)

        # ================= Section 1 : โลโก้ =================
        form_layout.addStretch(0)  # ดันขึ้นบน
        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        form_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ================= Section 2 : ไอคอน =================
        form_layout.addSpacing(LOGO_ICON_MARGIN)  # ใช้ตัวแปรแทนค่าตายตัว
        icon_row = QHBoxLayout()
        for path in ICONS:
            icon = QLabel()
            icon.setPixmap(QPixmap(path).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation))
            icon_row.addWidget(icon, alignment=Qt.AlignmentFlag.AlignCenter)
        form_layout.addLayout(icon_row)

        # ================= Section 3 : หัวข้อ Sign In =================
        form_layout.addSpacing(ICON_TITLE_MARGIN)
        title = QLabel("sign in")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(title)

        # ================= Section 4 : ช่องกรอก =================
        form_layout.addSpacing(TITLE_FIELD_MARGIN)
        self.username_or_email = QLineEdit()
        self.username_or_email.setPlaceholderText("Enter your email")
        self.username_or_email.setFixedSize(400, 50)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedSize(400, 50)

        field_style = """
            QLineEdit {
                border: 1px solid gray;
                border-radius: 25px;
                padding-left: 15px;
                font-size: 14px;
            }
        """
        self.username_or_email.setStyleSheet(field_style)
        self.password.setStyleSheet(field_style)

        form_layout.addWidget(self.username_or_email, alignment=Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(self.password, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ================= Section 5 : ปุ่ม =================
        login_btn = QPushButton("Sign In")
        login_btn.setFixedSize(400, 50)
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #00cc66; color: white;
                font-size: 16px; border-radius: 25px; font-weight: bold;
            }
            QPushButton:hover { background-color: #00994d; }
        """)
        form_layout.addWidget(login_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ================= Section 6 : ลิงก์ Register =================
        register_link = QPushButton("Don’t have an account? Create one")
        register_link.setStyleSheet("""
            QPushButton {
                color: blue;
                background: none;
                border: none;
                font-size: 12px;
                text-decoration: underline;
            }
            QPushButton:hover { color: darkblue; }
        """)
        form_layout.addWidget(register_link, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ================= Stretch ล่าง =================
        form_layout.addStretch(BOTTOM_STRETCH)

    # ---------- Resize ----------
    def resizeEvent(self, e):
        self.bg.setPixmap(QPixmap(BG_FORM).scaled(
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


# ---------- Main Application ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        init_db()
        self.addWidget(LoginPage(self))
        self.setCurrentIndex(0)


# ---------- Run ----------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.setWindowTitle("Matcha Blossom")
    window.showMaximized()
    sys.exit(app.exec())
