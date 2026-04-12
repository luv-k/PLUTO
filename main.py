import sys
import threading
from PyQt6.QtWidgets import QApplication
from ui.chat_window import ChatWindow
from ui.tray import build_tray


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    window = ChatWindow()

    def show_window(icon=None, item=None):
        window.show()
        window.raise_()
        window.activateWindow()

    def quit_app(icon=None, item=None):
        from core.brain import end_session
        end_session()
        tray.stop()
        app.quit()

    tray = build_tray(show_window, quit_app)

    tray_thread = threading.Thread(target=tray.run, daemon=True)
    tray_thread.start()

    show_window()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()