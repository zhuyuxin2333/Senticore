import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QPushButton, QLabel, QSystemTrayIcon, QMenu, QScrollArea, QListWidget, QListWidgetItem, QCalendarWidget
)
from PyQt6.QtCore import Qt, QPoint, QPropertyAnimation, pyqtProperty, QEasingCurve, QTimer, QRectF, QDate
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QIcon, QAction, QPixmap, QImage, QBrush
from history import HistoryWidget
from effects import EffectManager
from fireplace import FireplaceWidget
import random
import os

class MoodWidget(QWidget):
    def __init__(self, emotion_engine, db_manager):
        super().__init__()
        self.emotion_engine = emotion_engine
        self.db_manager = db_manager
        
        # Default state
        self._bg_color = QColor(245, 245, 245, 204) # ~80% opacity neutral
        self.target_opacity = 204 # 80% opacity
        
        # Image background variables
        self._current_bg = None
        self._next_bg = None
        self._image_opacity = 0.0
        
        # Effect Manager
        self.effect_manager = EffectManager()
        self.effect_timer = QTimer(self)
        self.effect_timer.timeout.connect(self.update_effect)
        self.effect_timer.setInterval(33) # ~30 FPS
        
        self.init_ui()
        self.setup_tray()
        
        # Mini Fireplace Widget
        self.fireplace_widget = FireplaceWidget()
        self.fireplace_widget.clicked.connect(self.restore_from_fireplace)
        self.fireplace_widget.extinguished.connect(self.close_application)

    def init_ui(self):
        # Frameless, always on top, tool window (no taskbar icon)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        # Transparent background for custom painting
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.resize(320, 240)
        # Position at the bottom right of the screen (approximate)
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.width() - 50, screen.height() - self.height() - 100)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        self.title_label = QLabel("情绪壁炉")
        self.title_label.setStyleSheet("color: #333; font-weight: bold; font-size: 14px;")
        
        # Header Layout
        header_layout = QHBoxLayout()
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        
        self.minimize_btn = QPushButton("🔥") # Use emoji or icon
        self.minimize_btn.setFixedSize(24, 24)
        self.minimize_btn.setToolTip("缩成小火炉")
        self.minimize_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                font-size: 14px;
                color: #555;
            }
            QPushButton:hover {
                color: #ff5500;
                background-color: rgba(255, 85, 0, 30);
                border-radius: 12px;
            }
        """)
        self.minimize_btn.clicked.connect(self.minimize_to_fireplace)
        header_layout.addWidget(self.minimize_btn)
        
        layout.addLayout(header_layout)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("记录当下的感受...")
        self.text_input.setStyleSheet("""
            QTextEdit {
                background-color: rgba(255, 255, 255, 150);
                border: none;
                border-radius: 8px;
                padding: 8px;
                color: #333;
                font-size: 13px;
            }
        """)
        self.text_input.textChanged.connect(self.on_text_changed)
        layout.addWidget(self.text_input)
        
        self.save_btn = QPushButton("封存")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 200);
                border: none;
                border-radius: 8px;
                padding: 6px;
                color: #555;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 255);
            }
        """)
        self.save_btn.clicked.connect(self.on_save)
        layout.addWidget(self.save_btn)
        
        self.history_btn = QPushButton("回顾")
        self.history_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #666;
                text-decoration: underline;
                font-size: 11px;
            }
            QPushButton:hover {
                color: #333;
            }
        """)
        self.history_btn.clicked.connect(self.show_history)
        layout.addWidget(self.history_btn, alignment=Qt.AlignmentFlag.AlignRight)
        
        # Hover animation setup
        self.hover_anim = QPropertyAnimation(self, b"bg_color")
        self.hover_anim.setDuration(300)
        
        # Color transition animation setup
        self.color_anim = QPropertyAnimation(self, b"bg_color")
        self.color_anim.setDuration(1500)
        self.color_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # Image fade-in animation setup
        self.img_anim = QPropertyAnimation(self, b"image_opacity")
        self.img_anim.setDuration(3000)
        self.img_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.img_anim.finished.connect(self._on_img_anim_finished)
        
        # Dragging support
        self._drag_pos = None

    def setup_tray(self):
        # Fallback to a default icon if not available
        self.tray_icon = QSystemTrayIcon(self)
        # For simplicity, we use a standard icon here
        icon = QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        tray_menu = QMenu()
        show_action = QAction("显示", self)
        show_action.triggered.connect(self.showNormal)
        hide_action = QAction("隐藏 (老板键)", self)
        hide_action.triggered.connect(self.hide)
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(QApplication.quit)
        
        tray_menu.addAction(show_action)
        tray_menu.addAction(hide_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
    # --- Property for Animation ---
    @pyqtProperty(QColor)
    def bg_color(self):
        return self._bg_color

    @bg_color.setter
    def bg_color(self, color):
        self._bg_color = color
        self.update()

    @pyqtProperty(float)
    def image_opacity(self):
        return self._image_opacity

    @image_opacity.setter
    def image_opacity(self, opacity):
        self._image_opacity = opacity
        self.update()

    def _on_img_anim_finished(self):
        # Animation done, swap buffers
        self._current_bg = self._next_bg
        self._next_bg = None
        self._image_opacity = 0.0
        self.update()
        
    # --- Custom Painting for Rounded Corners & Background ---
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 15, 15)
        
        # Clip to rounded rect
        painter.setClipPath(path)
        
        # Fill base color
        painter.fillPath(path, self._bg_color)
        
        # Draw current image
        if self._current_bg:
            painter.setOpacity(1.0)
            # Scale and crop to fit
            scaled_img = self._current_bg.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            x_offset = (scaled_img.width() - self.width()) // 2
            y_offset = (scaled_img.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled_img, x_offset, y_offset, self.width(), self.height())
            
        # Draw next image with opacity
        if self._next_bg and self._image_opacity > 0:
            painter.setOpacity(self._image_opacity)
            scaled_next = self._next_bg.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            x_offset = (scaled_next.width() - self.width()) // 2
            y_offset = (scaled_next.height() - self.height()) // 2
            painter.drawPixmap(0, 0, scaled_next, x_offset, y_offset, self.width(), self.height())
            
        # Optional: Add an overlay to ensure text remains readable (frosted glass tint)
        overlay_color = QColor(255, 255, 255, 60) # light tint
        painter.setOpacity(1.0)
        painter.fillPath(path, overlay_color)

        # Draw Effects
        if self.effect_manager.current_effect:
            self.effect_manager.draw(painter)
        
    # --- Hover Logic (Transparency adjustment) ---
    def enterEvent(self, event):
        # Increase opacity on hover (255 = 100%)
        current_color = self._bg_color
        target = QColor(current_color.red(), current_color.green(), current_color.blue(), 255)
        self.hover_anim.stop()
        self.hover_anim.setStartValue(current_color)
        self.hover_anim.setEndValue(target)
        self.hover_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        # Restore to default opacity (204 = 80%)
        current_color = self._bg_color
        target = QColor(current_color.red(), current_color.green(), current_color.blue(), 204)
        self.hover_anim.stop()
        self.hover_anim.setStartValue(current_color)
        self.hover_anim.setEndValue(target)
        self.hover_anim.start()
        super().leaveEvent(event)
        
    # --- Drag Logic ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        event.accept()
        
    # --- App Logic ---
    def on_text_changed(self):
        text = self.text_input.toPlainText()
        
        # When user starts typing a new entry, clear the old background image
        # so they can see the real-time color changes
        if text.strip() and (self._current_bg or self._next_bg):
            self._current_bg = None
            self._next_bg = None
            self.img_anim.stop()
            self._image_opacity = 0.0
            self.update()

        if not text.strip():
            # Keep the background image if text is empty (e.g. just saved)
            # Only reset color and effect
            self.transition_color_by_score(0.5)
            self.check_and_trigger_effect("")
            return
            
        score, _ = self.emotion_engine.analyze(text)
        self.transition_color_by_score(score)
        self.check_and_trigger_effect(text)

    def check_and_trigger_effect(self, text: str):
        # Simple keyword matching for effects
        rain_keywords = ["雨", "哭泣", "难过", "伤心", "泪", "悲伤"]
        sun_keywords = ["开心", "快乐", "阳光", "美好", "幸福", "笑", "喜悦"]
        
        effect_type = None
        for k in rain_keywords:
            if k in text:
                effect_type = "rain"
                break
        
        if not effect_type:
            for k in sun_keywords:
                if k in text:
                    effect_type = "sun"
                    break
                    
        self.effect_manager.set_effect(effect_type, self.rect())
        
        if effect_type:
            if not self.effect_timer.isActive():
                self.effect_timer.start()
        else:
            self.effect_timer.stop()
            self.update() # Clear last frame of effect

    def update_effect(self):
        self.effect_manager.update(self.rect())
        self.update()

    def on_save(self):
        text = self.text_input.toPlainText()
        if not text.strip():
            return
            
        score, keywords = self.emotion_engine.analyze(text)
        self.db_manager.add_entry(text, score, keywords)
        
        # Update UI based on score
        self.transition_color_by_score(score)
        self.generate_and_transition_background(score, keywords)
        
        self.text_input.clear()
        self.text_input.setPlaceholderText(f"已封存。情感倾向: {score:.2f} 关键词: {', '.join(keywords)}")
        
    def generate_and_transition_background(self, score: float, keywords: list):
        """Mock API call to generate background image, then fade it in"""
        # Here we generate a simple gradient or solid color image as placeholder
        # In a real app, this would be an async call to DALL-E or Stability AI
        img = QImage(self.width(), self.height(), QImage.Format.Format_ARGB32)
        painter = QPainter(img)
        
        # Determine base color for placeholder image
        if score < 0.5:
            base_r, base_g, base_b = 100, 150, 255
        else:
            base_r, base_g, base_b = 255, 150, 100
            
        # Add some random variation
        r = max(0, min(255, base_r + random.randint(-50, 50)))
        g = max(0, min(255, base_g + random.randint(-50, 50)))
        b = max(0, min(255, base_b + random.randint(-50, 50)))
        
        painter.fillRect(img.rect(), QColor(r, g, b, 255))
        
        # Draw keywords on the placeholder
        painter.setPen(Qt.GlobalColor.white)
        font = painter.font()
        font.setPointSize(16)
        painter.setFont(font)
        painter.drawText(img.rect(), Qt.AlignmentFlag.AlignCenter, " + ".join(keywords))
        painter.end()
        
        # Start animation
        self._next_bg = QPixmap.fromImage(img)
        
        self.img_anim.stop()
        self.img_anim.setStartValue(0.0)
        self.img_anim.setEndValue(1.0)
        self.img_anim.start()

    def show_history(self):
        if not hasattr(self, 'history_widget') or self.history_widget is None:
            self.history_widget = HistoryWidget(self.db_manager)
            self.history_widget.closed.connect(self.on_history_closed)
            
        self.history_widget.show()
        self.history_widget.activateWindow()
        
        # When opening history, hide the main window?
        # User requirement implies returning to fireplace after closing history,
        # so maybe we can keep main window open or hide it.
        # Let's assume we hide main window to focus on history, then back to fireplace.
        self.hide()

    def on_history_closed(self):
        # When history is closed, go back to fireplace (mini mode)
        self.minimize_to_fireplace()

    def transition_color_by_score(self, score: float):
        """Map score 0.0-1.0 to color and animate transition"""
        # 0.0 (极冷蓝) -> 0.5 (中性米白) -> 1.0 (暖阳橘)
        if score < 0.5:
            # 0.0 - 0.5: Blue to White/Greenish
            ratio = score / 0.5
            r = int(100 + ratio * 145) # 100 -> 245
            g = int(150 + ratio * 95)  # 150 -> 245
            b = int(255 - ratio * 10)  # 255 -> 245
        else:
            # 0.5 - 1.0: White to Orange/Pink
            ratio = (score - 0.5) / 0.5
            r = int(245 + ratio * 10)  # 245 -> 255
            g = int(245 - ratio * 95)  # 245 -> 150
            b = int(245 - ratio * 145) # 245 -> 100
            
        current_alpha = self._bg_color.alpha()
        target_color = QColor(r, g, b, current_alpha)
        
        self.color_anim.stop()
        self.color_anim.setStartValue(self._bg_color)
        self.color_anim.setEndValue(target_color)
        self.color_anim.start()

    def minimize_to_fireplace(self):
        # Save position to restore later
        self.saved_pos = self.pos()
        
        # Position fireplace where the main window was (roughly bottom center of it)
        fireplace_x = self.x() + (self.width() - self.fireplace_widget.width()) // 2
        fireplace_y = self.y() + self.height() - self.fireplace_widget.height()
        
        self.fireplace_widget.move(fireplace_x, fireplace_y)
        self.fireplace_widget.show()
        self.hide()

    def restore_from_fireplace(self):
        self.fireplace_widget.hide()
        self.show()
        # Ensure it's active
        self.activateWindow()

    def close_application(self):
        """Gracefully close the entire application"""
        self.fireplace_widget.close()
        self.close()
        QApplication.quit()

