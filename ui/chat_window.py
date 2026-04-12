import sys
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QRect, QObject
from PyQt6.QtGui import QFont, QKeyEvent
from core.voice import speak, listen_once
from core.brain import get_response

_voice_enabled = True

def set_voice(enabled: bool):
    global _voice_enabled
    _voice_enabled = enabled


class WorkerThread(QThread):
    response_ready = pyqtSignal(str)

    def __init__(self, user_input):
        super().__init__()
        self.user_input = user_input

    def run(self):
        response = get_response(self.user_input)
        self.response_ready.emit(response)


class VoiceWorker(QObject):
    text_ready = pyqtSignal(str)
    finished = pyqtSignal()

    def run(self):
        from core.voice import listen_once
        result = listen_once()
        self.text_ready.emit(result or "")
        self.finished.emit()


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.history = []
        self.worker = None
        self.init_ui()

    def init_ui(self):
        # borderless floating window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(520, 600)

        # center bottom of screen
        screen = self.screen().availableGeometry()
        self.move(
            screen.width() // 2 - 260,
            screen.height() - 650
        )

        # main container
        container = QWidget(self)
        container.setObjectName("container")
        container.setGeometry(0, 0, 520, 600)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # header
        header = QHBoxLayout()
        title = QLabel("⬡ PLUTO")
        title.setObjectName("title")
        close_btn = QPushButton("✕")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(28, 28)
        close_btn.clicked.connect(self.hide)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(close_btn)
        layout.addLayout(header)

        # chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setObjectName("chatDisplay")
        self.chat_display.setFont(QFont("Consolas", 11))
        layout.addWidget(self.chat_display)

        # status label
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

        # input row
        input_row = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setObjectName("inputField")
        self.input_field.setPlaceholderText("Ask PLUTO anything...")
        self.input_field.setFont(QFont("Consolas", 11))
        self.input_field.returnPressed.connect(self.send_message)

        send_btn = QPushButton("↵")
        send_btn.setObjectName("sendBtn")
        send_btn.setFixedSize(40, 40)
        send_btn.clicked.connect(self.send_message)

        input_row.addWidget(self.input_field)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)

        # voice input button
        self.mic_btn = QPushButton("🎙")
        self.mic_btn.setObjectName("micBtn")
        self.mic_btn.setFixedSize(40, 40)
        self.mic_btn.setCheckable(True)
        self.mic_btn.clicked.connect(self.toggle_voice)

        input_row.addWidget(self.input_field)
        input_row.addWidget(self.mic_btn)
        input_row.addWidget(send_btn)

        self.apply_styles()
        self.append_message("PLUTO", "Hello. I'm online and ready.")

    def apply_styles(self):
        # detect system dark mode via Qt
        from PyQt6.QtGui import QPalette
        from PyQt6.QtWidgets import QApplication
        palette = QApplication.instance().palette()
        is_dark = palette.color(QPalette.ColorRole.Window).lightness() < 128

        if is_dark:
            bg = "#1a1a1a"
            surface = "#242424"
            border = "#333333"
            text = "#e0e0e0"
            accent = "#00d4aa"
            muted = "#666666"
            input_bg = "#2a2a2a"
        else:
            bg = "#f5f5f5"
            surface = "#ffffff"
            border = "#dddddd"
            text = "#1a1a1a"
            accent = "#008f75"
            muted = "#999999"
            input_bg = "#ffffff"

        self.setStyleSheet(f"""
            QWidget#container {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 12px;
            }}
            QLabel#title {{
                color: {accent};
                font-size: 15px;
                font-weight: bold;
                font-family: Consolas;
                letter-spacing: 3px;
            }}
            QPushButton#closeBtn {{
                background: transparent;
                color: {muted};
                border: none;
                font-size: 14px;
                border-radius: 4px;
            }}
            QPushButton#closeBtn:hover {{
                color: {text};
                background: {surface};
            }}
            QTextEdit#chatDisplay {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 10px;
                font-family: Consolas;
                font-size: 11px;
            }}
            QLineEdit#inputField {{
                background-color: {input_bg};
                color: {text};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 8px 12px;
                font-family: Consolas;
                font-size: 11px;
            }}
            QLineEdit#inputField:focus {{
                border: 1px solid {accent};
            }}
            QPushButton#sendBtn {{
                background-color: {accent};
                color: {'#000' if not is_dark else '#000'};
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton#sendBtn:hover {{
                opacity: 0.85;
            }}
            QLabel#statusLabel {{
                color: {muted};
                font-size: 10px;
                font-family: Consolas;
            }}
            QPushButton#micBtn {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 8px;
                font-size: 16px;
            }}
            QPushButton#micBtn:checked {{
                background-color: #cc3333;
                color: white;
                border: none;
            }}
        """)

    def send_message(self):
        user_input = self.input_field.text().strip()
        if not user_input or self.worker:
            return

        self.input_field.clear()
        self.append_message("You", user_input)
        self.status_label.setText("PLUTO is thinking...")

        self.worker = WorkerThread(user_input)
        self.worker.response_ready.connect(self.on_response)
        self.worker.start()

    def toggle_voice(self):
        if self.mic_btn.isChecked():
            self.status_label.setText("Listening...")
            self.voice_thread = QThread()
            self.voice_worker = VoiceWorker()
            self.voice_worker.moveToThread(self.voice_thread)
            self.voice_thread.started.connect(self.voice_worker.run)
            self.voice_worker.text_ready.connect(self.on_voice_input)
            self.voice_worker.finished.connect(self.voice_thread.quit)
            self.voice_thread.start()
        else:
            self.status_label.setText("")

    def on_voice_input(self, text: str):
        self.mic_btn.setChecked(False)
        self.status_label.setText("")
        if text:
            self.input_field.setText(text)
            self.send_message()

    def on_response(self, response: str):
        self.append_message("PLUTO", response)
        self.status_label.setText("")
        self.worker = None
        if _voice_enabled:
            speak(response)

    def append_message(self, sender: str, message: str):
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.chat_display.setTextCursor(cursor)

        if sender == "You":
            self.chat_display.append(f"\n▶ You\n{message}\n")
        else:
            self.chat_display.append(f"\n⬡ PLUTO\n{message}\n")

        self.chat_display.verticalScrollBar().setValue(
            self.chat_display.verticalScrollBar().maximum()
        )

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()

    # drag to move
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def on_response(self, response: str):
        self.append_message("PLUTO", response)
        self.status_label.setText("")
        self.worker = None
        if _voice_enabled:
            speak(response)  