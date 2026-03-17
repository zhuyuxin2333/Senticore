import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

from database import DatabaseManager
from emotion import EmotionEngine
from gui import MoodWidget

def main():
    app = QApplication(sys.argv)
    
    db_manager = DatabaseManager()
    emotion_engine = EmotionEngine()
    
    # Prevent app from quitting when last window is closed (important for tray/fireplace switching)
    app.setQuitOnLastWindowClosed(False)
    
    widget = MoodWidget(emotion_engine, db_manager)
    widget.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
