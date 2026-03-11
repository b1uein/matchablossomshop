import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QLineEdit, QMessageBox, QFileDialog, QGraphicsDropShadowEffect
)
from PyQt6.QtGui import QPixmap, QFont, QColor, QPainter, QPainterPath
from PyQt6.QtCore import Qt

DB_NAME = "matcha.db"

# -------- PATH รูป --------
BG_WELCOME = r"C:\Users\ADMINS\Desktop\python\project\assets\assetsbg.png"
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
LOGO_ICON_MARGIN = 40
ICON_TITLE_MARGIN = 20
TITLE_FIELD_MARGIN = 20
BOTTOM_STRETCH = 5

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
class RegisterPage(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.selected_image = None
        self.bg = QLabel(self)
        self.bg.setScaledContents(True)
        self.bg.lower()

        self.form_widget = QWidget(self)
        self.form_widget.setFixedSize(700, 750)
        self.form_widget.setStyleSheet("background: white; border-radius: 15px;")

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40)
        shadow.setXOffset(5)
        shadow.setYOffset(5)
        shadow.setColor(QColor(100, 200, 150, 160))
        self.form_widget.setGraphicsEffect(shadow)

        form_layout = QVBoxLayout(self.form_widget)
        form_layout.setContentsMargins(40, 20, 40, 20)

        # โลโก้
        logo = QLabel()
        logo.setPixmap(QPixmap(LOGO).scaled(250, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        form_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel("Create Account")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        form_layout.addWidget(title)

        # Upload Image
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(140, 140)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("""
            border: 2px dashed #888;
            border-radius: 70px;
            color: #666;
            font-size: 12pt;
        """)
        self.image_preview.setText("Upload\nImage")
        form_layout.addWidget(self.image_preview, alignment=Qt.AlignmentFlag.AlignHCenter)

        upload_btn = QPushButton("Upload Profile Image")
        upload_btn.setFixedSize(300, 40)
        upload_btn.clicked.connect(self.upload_image)
        form_layout.addWidget(upload_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ช่องกรอก
        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter your full name")
        self.username.setFixedSize(400, 50)

        self.email = QLineEdit()
        self.email.setPlaceholderText("Enter your email")
        self.email.setFixedSize(400, 50)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter password (min. 6 characters)")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedSize(400, 50)

        self.confirm = QLineEdit()
        self.confirm.setPlaceholderText("Confirm your password")
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setFixedSize(400, 50)

        field_style = """
            QLineEdit {
                border: 1px solid gray;
                border-radius: 25px;
                padding-left: 15px;
                font-size: 14px;
            }
        """
        for field in (self.username, self.email, self.password, self.confirm):
            field.setStyleSheet(field_style)
            form_layout.addWidget(field, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ปุ่มสมัคร
        reg_btn = QPushButton("Create Account")
        reg_btn.setFixedSize(400, 50)
        reg_btn.setStyleSheet("""
            QPushButton {
                background-color: #00cc66; color: white;
                font-size: 16px; border-radius: 25px; font-weight: bold;
            }
            QPushButton:hover { background-color: #00994d; }
        """)
        reg_btn.clicked.connect(self.register_user)
        form_layout.addWidget(reg_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        # ลิงก์ไป Login
        login_link = QPushButton("Already have an account? Sign In")
        login_link.setStyleSheet("color: blue; background: none; border: none; text-decoration: underline;")
        login_link.clicked.connect(lambda: self.parent.setCurrentIndex(1))
        form_layout.addWidget(login_link, alignment=Qt.AlignmentFlag.AlignHCenter)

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

    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            pixmap = QPixmap(file_path).scaled(140, 140,
                                               Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                               Qt.TransformationMode.SmoothTransformation)
            result = QPixmap(140, 140)
            result.fill(Qt.GlobalColor.transparent)
            painter = QPainter(result)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            path = QPainterPath()
            path.addEllipse(0, 0, 140, 140)
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, pixmap)
            painter.end()
            self.image_preview.setPixmap(result)
            self.selected_image = file_path

    def register_user(self):
        u = self.username.text().strip()
        e = self.email.text().strip()
        p = self.password.text().strip()
        cp = self.confirm.text().strip()
        img = self.selected_image if self.selected_image else ""

        if not u or not e or not p or not cp:
            QMessageBox.warning(self, "Error", "Please fill in all fields")
            return
        if len(p) < 6:
            QMessageBox.warning(self, "Error", "Password must be at least 6 characters")
            return
        if p != cp:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return

        try:
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("INSERT INTO users(username, email, password, image) VALUES (?, ?, ?, ?)", (u, e, p, img))
            conn.commit()
            QMessageBox.information(self, "Success", "Account created successfully!")
            self.parent.setCurrentIndex(1)
        except Exception as ex:
            QMessageBox.critical(self, "Database Error", str(ex))
        finally:
            conn.close()


# ---------- Main Application ----------
class MainApp(QStackedWidget):
    def __init__(self):
        super().__init__()
        init_db()
        #elf.addWidget(WelcomePage(self))
        #elf.addWidget(LoginPage(self))
        self.addWidget(RegisterPage(self))
        self.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.setWindowTitle("Matcha Blossom")
    window.showMaximized()
    sys.exit(app.exec())