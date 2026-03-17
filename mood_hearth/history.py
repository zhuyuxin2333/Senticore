from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QCalendarWidget, QScrollArea, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QDate, QRect, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QFont
from lunarcalendar import Converter, Solar

class ColoredCalendar(QCalendarWidget):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.daily_scores = self.db_manager.get_daily_average_scores()
        
    def paintCell(self, painter: QPainter, rect: QRect, date: QDate):
        # 1. Custom Background (Mood Color)
        date_str = date.toString("yyyy-MM-dd")
        if date_str in self.daily_scores:
            score = self.daily_scores[date_str]
            if score < 0.5:
                # Blue-ish
                ratio = score / 0.5
                r = int(100 + ratio * 145)
                g = int(150 + ratio * 95)
                b = int(255 - ratio * 10)
            else:
                # Orange/Pink
                ratio = (score - 0.5) / 0.5
                r = int(245 + ratio * 10)
                g = int(245 - ratio * 95)
                b = int(245 - ratio * 145)
            
            color = QColor(r, g, b, 120)
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            inner_rect = rect.adjusted(1, 1, -1, -1)
            painter.drawRoundedRect(inner_rect, 4, 4)
            painter.restore()

        # 2. Draw Day Number
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Check if selected
        is_selected = (date == self.selectedDate())
        if is_selected:
            painter.setPen(QColor("#ff5500"))
            font = painter.font()
            font.setBold(True)
            painter.setFont(font)
        else:
            # Dim text for other months
            if date.month() != self.monthShown():
                painter.setPen(QColor("#cccccc"))
            else:
                painter.setPen(QColor("#333333"))

        # Draw Day (Top Center)
        day_str = str(date.day())
        top_rect = QRect(rect.left(), rect.top() + 5, rect.width(), rect.height() // 2)
        painter.drawText(top_rect, Qt.AlignmentFlag.AlignCenter, day_str)
        
        # 3. Draw Lunar Date (Bottom Center)
        solar = Solar(date.year(), date.month(), date.day())
        lunar = Converter.Solar2Lunar(solar)
        
        # Helper maps for Lunar Date
        lunar_days = [
            "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
            "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
            "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"
        ]
        lunar_months = [
            "正月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "冬月", "腊月"
        ]
        
        day_idx = lunar.day - 1
        month_idx = lunar.month - 1
        
        # Use day name by default
        if 0 <= day_idx < len(lunar_days):
            lunar_str = lunar_days[day_idx]
        else:
            lunar_str = str(lunar.day) # Fallback

        # If it's the first day of the month, show month name instead
        if lunar.day == 1 and 0 <= month_idx < len(lunar_months):
            # Handle leap month if needed (simple check here)
            prefix = "闰" if getattr(lunar, 'isleap', False) else ""
            lunar_str = f"{prefix}{lunar_months[month_idx]}"
            
        font_lunar = painter.font()
        font_lunar.setPointSize(8)
        painter.setFont(font_lunar)
        
        if is_selected:
             painter.setPen(QColor("#ff5500"))
        elif date.month() != self.monthShown():
             painter.setPen(QColor("#dddddd"))
        else:
             painter.setPen(QColor("#999999"))
             
        bottom_rect = QRect(rect.left(), rect.top() + rect.height() // 2, rect.width(), rect.height() // 2 - 2)
        painter.drawText(bottom_rect, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop, lunar_str)
        
        painter.restore()

class HistoryWidget(QWidget):
    closed = pyqtSignal() # Signal when window is closed

    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()

    def closeEvent(self, event):
        self.closed.emit()
        event.accept()
        
    def init_ui(self):
        self.setWindowTitle("情绪壁炉 - 历史回顾")
        self.resize(700, 500)
        self.setStyleSheet("""
            QWidget {
                background-color: #fcfcfc;
                font-family: 'Segoe UI', 'Microsoft YaHei';
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Left side: Calendar
        self.calendar = ColoredCalendar(self.db_manager)
        self.calendar.setGridVisible(False)
        self.calendar.setNavigationBarVisible(True)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar.setStyleSheet("""
            QCalendarWidget QWidget { 
                background-color: #ffffff; 
                border-radius: 10px;
            }
            QCalendarWidget QTableView {
                outline: 0;
                selection-background-color: #e0e0e0;
                selection-color: #333;
                font-size: 13px;
                border: none;
            }
            QCalendarWidget QToolButton {
                color: #555;
                icon-size: 20px;
                background-color: transparent;
                margin: 5px;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #f0f0f0;
                border-radius: 5px;
            }
            QCalendarWidget QSpinBox {
                background-color: transparent;
                font-size: 14px;
                font-weight: bold;
                selection-background-color: transparent;
                selection-color: #333;
            }
        """)
        
        # Add shadow to calendar
        cal_shadow = QGraphicsDropShadowEffect()
        cal_shadow.setBlurRadius(15)
        cal_shadow.setOffset(0, 4)
        cal_shadow.setColor(QColor(0, 0, 0, 20))
        self.calendar.setGraphicsEffect(cal_shadow)
        
        self.calendar.clicked.connect(self.on_date_clicked)
        layout.addWidget(self.calendar, 4) # 40% width
        
        # Right side: Entries list (using QScrollArea to prevent overlapping)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.Shape.NoFrame) # Remove border
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
        """)
        
        self.entries_container = QWidget()
        self.entries_container.setStyleSheet("background-color: transparent;")
        self.entries_layout = QVBoxLayout(self.entries_container)
        self.entries_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.entries_layout.setSpacing(15)
        self.entries_layout.setContentsMargins(5, 5, 5, 5) # Padding for shadows
        
        self.scroll_area.setWidget(self.entries_container)
        layout.addWidget(self.scroll_area, 6) # 60% width
        
        # Load today's entries by default
        today = QDate.currentDate()
        self.calendar.setSelectedDate(today)
        self.on_date_clicked(today)
        
    def on_date_clicked(self, date: QDate):
        date_str = date.toString("yyyy-MM-dd")
        entries = self.db_manager.get_entries_by_date(date_str)
        
        # Clear existing items
        for i in reversed(range(self.entries_layout.count())): 
            widget_to_remove = self.entries_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)
                widget_to_remove.deleteLater()
        
        if not entries:
            empty_label = QLabel("今天没有记录哦...")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #999; padding: 20px;")
            self.entries_layout.addWidget(empty_label)
            return
            
        for entry in entries:
            score = entry['score']
            # Map score to color block
            if score < 0.5:
                color = "#8ba8d4" # Blue-ish
            else:
                color = "#f2a679" # Orange-ish
                
            content = entry['content']
            keywords = entry['keywords']
            time_str = entry['created_at'].split(" ")[1][:5] if ' ' in entry['created_at'] else entry['created_at']
            
            item_widget = QWidget()
            item_widget.setObjectName("card")
            item_widget.setStyleSheet("""
                #card {
                    background-color: #ffffff;
                    border-radius: 12px;
                    border: 1px solid #f0f0f0;
                }
            """)
            
            # Drop Shadow for card
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(10)
            shadow.setOffset(0, 3)
            shadow.setColor(QColor(0, 0, 0, 15))
            item_widget.setGraphicsEffect(shadow)
            
            w_layout = QVBoxLayout(item_widget)
            w_layout.setContentsMargins(15, 15, 15, 15)
            w_layout.setSpacing(8)
            
            header_layout = QHBoxLayout()
            
            score_color_indicator = QLabel()
            score_color_indicator.setFixedSize(10, 10)
            score_color_indicator.setStyleSheet(f"background-color: {color}; border-radius: 5px;")
            
            time_label = QLabel(time_str)
            time_label.setStyleSheet("color: #999; font-size: 11px; font-weight: 600;")
            
            score_label = QLabel(f"{score:.2f}")
            score_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 13px;")
            
            header_layout.addWidget(score_color_indicator)
            header_layout.addWidget(time_label)
            header_layout.addStretch()
            header_layout.addWidget(score_label)
            
            w_layout.addLayout(header_layout)
            
            body = QLabel(content)
            body.setWordWrap(True)
            body.setStyleSheet("color: #444; font-size: 14px; line-height: 1.6; margin-top: 5px;")
            w_layout.addWidget(body)
            
            # Tags at bottom
            if keywords:
                tags_layout = QHBoxLayout()
                tags_layout.setSpacing(5)
                for tag in keywords:
                    tag_lbl = QLabel(tag)
                    tag_lbl.setStyleSheet("""
                        background-color: #f0f4f8; 
                        color: #556677; 
                        padding: 3px 8px; 
                        border-radius: 4px; 
                        font-size: 11px;
                    """)
                    tags_layout.addWidget(tag_lbl)
                tags_layout.addStretch()
                w_layout.addLayout(tags_layout)
            
            self.entries_layout.addWidget(item_widget)
