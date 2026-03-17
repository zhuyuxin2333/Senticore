import random
from PyQt6.QtWidgets import QWidget, QMenu, QApplication
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QRectF
from PyQt6.QtGui import QPainter, QColor, QRadialGradient, QBrush, QPainterPath, QAction

class FireplaceWidget(QWidget):
    clicked = pyqtSignal() # Signal when clicked
    extinguished = pyqtSignal() # Signal when fire is put out (app should close)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.resize(100, 120)
        
        # Particle system for fire
        self.particles = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_fire)
        self.timer.start(30) # ~30 FPS
        
        # State for extinguishing
        self.is_extinguishing = False
        self.smoke_particles = []

        # Dragging
        self._drag_pos = None
        self._click_start = None

    def _update_fire(self):
        if self.is_extinguishing:
            # 1. Update existing fire particles (shrink and die faster)
            remaining_fire = []
            for p in self.particles:
                p['y'] -= p['speed'] * 0.5 # Slow down upward movement
                p['x'] += random.uniform(-0.5, 0.5)
                p['life'] -= 5.0 # Die much faster
                p['size'] -= 0.5 # Shrink faster
                
                if p['life'] > 0 and p['size'] > 0:
                    remaining_fire.append(p)
            self.particles = remaining_fire
            
            # 2. Generate new smoke/steam if needed
            # Burst of steam at the beginning or trickle
            if len(self.smoke_particles) < 40 and random.random() < 0.3:
                 self.smoke_particles.append(self._create_smoke())
            
            # 3. Update smoke (rise and fade faster)
            remaining_smoke = []
            for s in self.smoke_particles:
                s['y'] -= s['speed'] * 1.5 # Rise faster
                s['x'] += random.uniform(-1.0, 1.0)
                s['size'] += 0.5 # Expand faster
                s['opacity'] -= 8 # Fade out much faster (200 / 8 ~= 25 frames ~= 0.5s)
                if s['opacity'] > 0:
                    remaining_smoke.append(s)
            self.smoke_particles = remaining_smoke
            
            # 4. Check if everything is gone
            if not self.smoke_particles and not self.particles:
                self.extinguished.emit()
                
            self.update()
            return

        # Normal Fire Loop
        # Add new particles
        if len(self.particles) < 60:
            self.particles.append(self._create_particle())
        
        # Update existing
        new_particles = []
        for p in self.particles:
            p['y'] -= p['speed']
            p['x'] += random.uniform(-0.5, 0.5)
            p['life'] -= 1.5
            p['size'] -= 0.15
            
            if p['life'] > 0 and p['size'] > 0:
                new_particles.append(p)
                
        self.particles = new_particles
        self.update()

    def _create_particle(self):
        # Spawn near bottom center
        base_x = self.width() // 2
        base_y = self.height() - 25
        return {
            'x': float(base_x + random.uniform(-10, 10)),
            'y': float(base_y + random.uniform(-5, 5)),
            'size': random.uniform(8, 16),
            'life': random.uniform(50, 100),
            'speed': random.uniform(1.5, 3.5),
            'color_offset': random.uniform(0, 30)
        }
        
    def _create_smoke(self):
        base_x = self.width() // 2
        base_y = self.height() - 30
        return {
            'x': float(base_x + random.uniform(-15, 15)),
            'y': float(base_y + random.uniform(-5, 5)),
            'size': random.uniform(10, 20),
            'speed': random.uniform(1.0, 2.0),
            'opacity': 200
        }

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w, h = self.width(), self.height()
        
        # 1. Draw Hearth Structure (Stone/Brick arch)
        path = QPainterPath()
        # Base rect
        painter.setBrush(QBrush(QColor(50, 45, 45)))
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Main fireplace body
        body_rect = QRectF(10.0, h - 40.0, w - 20.0, 30.0)
        painter.drawRoundedRect(body_rect, 5, 5)
        
        # Top mantelpiece
        painter.setBrush(QBrush(QColor(70, 60, 55)))
        mantel_rect = QRectF(5.0, h - 45.0, w - 10.0, 8.0)
        painter.drawRoundedRect(mantel_rect, 2, 2)
        
        # Inner dark chamber
        painter.setBrush(QBrush(QColor(20, 15, 15)))
        chamber_rect = QRectF(20.0, h - 35.0, w - 40.0, 20.0)
        painter.drawRoundedRect(chamber_rect, 3, 3)

        # 2. Draw Logs
        painter.save()
        painter.translate(w//2, h-25)
        painter.setBrush(QBrush(QColor(101, 67, 33))) # Dark Wood
        
        # Left log
        painter.save()
        painter.rotate(-20)
        painter.drawRoundedRect(QRectF(-15, -4, 30, 8), 2, 2)
        painter.restore()
        
        # Right log
        painter.save()
        painter.rotate(20)
        painter.drawRoundedRect(QRectF(-15, -4, 30, 8), 2, 2)
        painter.restore()
        
        painter.restore()

        # 3. Draw Fire Particles
        for p in self.particles:
            life_ratio = p['life'] / 100.0
            
            # Color gradient: Yellow (hot) -> Orange -> Red -> Smoke (cool)
            if life_ratio > 0.7:
                # Core hot
                r, g, b = 255, 255, 100 + int(p['color_offset'])
            elif life_ratio > 0.4:
                # Mid flame
                r, g, b = 255, 160, 50
            else:
                # Top smoke/fading
                r, g, b = 200, 60, 60
                
            alpha = int(255 * life_ratio) if life_ratio < 1.0 else 255
            color = QColor(r, g, b, alpha)
            
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QPoint(int(p['x']), int(p['y'])), int(p['size']), int(p['size']))
            
        # 4. Draw Smoke (Steam) if extinguishing
        for s in self.smoke_particles:
            color = QColor(200, 200, 200, int(s['opacity']))
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QPoint(int(s['x']), int(s['y'])), int(s['size']), int(s['size']))

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        water_action = QAction("💧 浇水", self)
        water_action.triggered.connect(self.start_extinguishing)
        menu.addAction(water_action)
        menu.exec(event.globalPos())
        
    def start_extinguishing(self):
        self.is_extinguishing = True
        # Speed up timer for animation
        self.timer.setInterval(20) # 50 FPS
        
        # Burst some steam immediately
        for _ in range(20):
             self.smoke_particles.append(self._create_smoke())
             
        # Set a timer to force close after 1.5 seconds if animation isn't done
        QTimer.singleShot(1500, self.extinguished.emit)

    # --- Mouse Interaction ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._click_start = event.globalPosition().toPoint()
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._click_start:
            # Check if it was a click (not a drag)
            delta = (event.globalPosition().toPoint() - self._click_start).manhattanLength()
            if delta < 5 and not self.is_extinguishing:
                self.clicked.emit()
            
        self._drag_pos = None
        self._click_start = None
        event.accept()

