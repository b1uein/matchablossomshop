import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QStackedWidget, QLineEdit, QMessageBox, QFileDialog
)
from PyQt6.QtGui import QPixmap, QFont, QPainter, QPainterPath
from PyQt6.QtCore import Qt

DB_NAME = "matcha.db"

# -------- PATH รูป --------
BG_WELCOME = r"C:\Users\ADMINS\Desktop\python\project\assets\assetsbg.png"
BG_FORM = r"C:\Users\ADMINS\Desktop\python\project\assets\register.png"
LOGO = r"C:\Users\ADMINS\Desktop\python\project\assets\assetslogo.png"
ICONS = [
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon1.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon2.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon3.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon4.png",
    r"C:\Users\ADMINS\Desktop\python\project\assets\assetsicon5.png"
]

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

# ---------- Welcome Page ----------
class WelcomePage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent

        # พื้นหลัง
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        # ปุ่ม Let's Shop
        self.btn = QPushButton("Let's Shop!", self)
        self.btn.setFixedSize(300, 70)
        self.btn.setFont(QFont("Comic Sans MS", 20, QFont.Weight.Bold))
        self.btn.setStyleSheet("""
            QPushButton {
                background-color: #D9D9D9;
                border-radius: 35px;
            }
            QPushButton:hover { background-color: #8cde88; }
        """)
        self.btn.clicked.connect(self.go_login)

    def resizeEvent(self, e):
        # พื้นหลังเต็มจอ
        self.bg.setPixmap(QPixmap(BG_WELCOME).scaled(
            self.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.bg.resize(self.size())

        # ปุ่มตรงกลางล่างเสมอ
        bw, bh = self.btn.width(), self.btn.height()
        x = (self.width() - bw) // 2
        y = self.height() - bh - 220
        self.btn.setGeometry(x, y, bw, bh)

        super().resizeEvent(e)

    def go_login(self):
        self.parent.setCurrentIndex(1)
        # ---------- Main ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        init_db()
        self.addWidget(WelcomePage(self))
        #self.addWidget(LoginPage(self))
        #self.addWidget(RegisterPage(self))
        self.setCurrentIndex(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.setWindowTitle("Matcha Blossom")
    window.showMaximized()   # ✅ เปิดเต็มจอ
    sys.exit(app.exec())
