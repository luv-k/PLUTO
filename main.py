import sys
import threading
from PyQt6.QtWidgets import QApplication, QMessageBox
from ui.chat_window import ChatWindow
from ui.tray import build_tray


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # health check before anything
    from core.health import check_health
    ok, message = check_health()
    if not ok:
        msg = QMessageBox()
        msg.setWindowTitle("PLUTO — Setup Required")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.exec()
        sys.exit(1)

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

    def run_startup():
        from core.startup import open_startup_apps, build_briefing
        from core.brain import llm
        from core.voice import speak
        from ui.chat_window import _voice_enabled
        open_startup_apps()
        briefing = build_briefing(llm)
        window.append_message("PLUTO", briefing)
        if _voice_enabled:
            speak(briefing)

    tray = build_tray(show_window, quit_app)

    tray_thread = threading.Thread(target=tray.run, daemon=True)
    tray_thread.start()

    show_window()

    startup_thread = threading.Thread(target=run_startup, daemon=True)
    startup_thread.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()