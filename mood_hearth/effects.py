import random
from abc import ABC, abstractmethod
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen
from PyQt6.QtCore import QPointF, QRect, Qt

class Effect(ABC):
    @abstractmethod
    def update(self, rect: QRect):
        pass

    @abstractmethod
    def draw(self, painter: QPainter):
        pass

class RainEffect(Effect):
    def __init__(self, rect: QRect):
        self.drops = []
        self.num_drops = 100
        for _ in range(self.num_drops):
            self.drops.append(self._create_drop(rect))

    def _create_drop(self, rect: QRect):
        x = random.randint(0, rect.width())
        y = random.randint(0, rect.height())
        speed = random.uniform(5, 10)
        length = random.uniform(5, 15)
        opacity = random.randint(50, 150)
        return {"x": x, "y": y, "speed": speed, "length": length, "opacity": opacity}

    def update(self, rect: QRect):
        for drop in self.drops:
            drop["y"] += drop["speed"]
            if drop["y"] > rect.height():
                drop["y"] = -drop["length"]
                drop["x"] = random.randint(0, rect.width())

    def draw(self, painter: QPainter):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for drop in self.drops:
            pen = QPen(QColor(200, 220, 255, drop["opacity"]))
            pen.setWidth(2)
            painter.setPen(pen)
            painter.drawLine(int(drop["x"]), int(drop["y"]), int(drop["x"]), int(drop["y"] + drop["length"]))
        painter.restore()

class SunFlowerEffect(Effect):
    def __init__(self, rect: QRect):
        self.elements = []
        self.num_elements = 15
        
        # Sun position (top right corner generally)
        self.sun_pos = QPointF(rect.width() - 40.0, 40.0)
        self.sun_angle = 0.0

        for _ in range(self.num_elements):
            self.elements.append(self._create_element(rect))

    def _create_element(self, rect: QRect):
        # Create flowers floating
        x = random.randint(0, rect.width())
        y = random.randint(rect.height() // 2, rect.height())
        speed_y = random.uniform(-0.5, -1.5) # Float upwards slowly
        size = random.uniform(10, 20)
        color = QColor(random.randint(200, 255), random.randint(100, 200), random.randint(100, 200), 180)
        return {"x": float(x), "y": float(y), "speed_y": speed_y, "size": size, "color": color, "angle": random.uniform(0, 360)}

    def update(self, rect: QRect):
        self.sun_angle += 0.5
        if self.sun_angle >= 360:
            self.sun_angle = 0
            
        for el in self.elements:
            el["y"] += el["speed_y"]
            el["angle"] += 1.0
            if el["y"] < -el["size"]:
                el["y"] = float(rect.height() + el["size"])
                el["x"] = float(random.randint(0, rect.width()))

    def draw(self, painter: QPainter):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw Sun
        painter.save()
        painter.translate(self.sun_pos)
        painter.rotate(self.sun_angle)
        sun_color = QColor(255, 220, 100, 200)
        painter.setBrush(QBrush(sun_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(-20, -20, 40, 40)
        
        # Draw rays
        for i in range(8):
            painter.rotate(45)
            painter.drawRect(25, -2, 10, 4)
        
        painter.restore()

        # Draw Flowers
        for el in self.elements:
            painter.save()
            painter.translate(el["x"], el["y"])
            painter.rotate(el["angle"])
            
            painter.setBrush(QBrush(el["color"]))
            painter.setPen(Qt.PenStyle.NoPen)
            
            # Simple flower shape (5 petals)
            s = el["size"]
            for _ in range(5):
                painter.rotate(72)
                painter.drawEllipse(int(s/4), 0, int(s/2), int(s/2))
            
            # Center
            painter.setBrush(QBrush(QColor(255, 255, 200)))
            painter.drawEllipse(int(-s/4), int(-s/4), int(s/2), int(s/2))
            
            painter.restore()
            
        painter.restore()

class EffectManager:
    def __init__(self):
        self.current_effect = None
        self.effect_type = None

    def set_effect(self, effect_type: str, rect: QRect):
        if self.effect_type == effect_type:
            return
        
        self.effect_type = effect_type
        if effect_type == "rain":
            self.current_effect = RainEffect(rect)
        elif effect_type == "sun":
            self.current_effect = SunFlowerEffect(rect)
        else:
            self.current_effect = None

    def update(self, rect: QRect):
        if self.current_effect:
            self.current_effect.update(rect)

    def draw(self, painter: QPainter):
        if self.current_effect:
            self.current_effect.draw(painter)
