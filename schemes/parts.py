"""Рисует внешний вид деталей для страницы «Детали». Запуск: python parts.py

Размеры и вид взяты из документации изготовителей и карточек продавцов, рисунки свои.
"""
import math
from draw import Sheet, THIN

WHITE, LIGHT, GREY, DARK = "#fafafa", "#ececec", "#c4c4c4", "#4a4a4a"
STEEL, RED, BLUE, YELLOW = "#d3d7da", "#d7352b", "#2c63b8", "#e3e02a"
LINE = 0.3


class View:
    """Вид детали: координаты в миллиметрах самой детали, k задаёт масштаб."""

    def __init__(self, sheet, x, y, k):
        self.s, self.x, self.y, self.k = sheet, x, y, k

    def at(self, x, y):
        return self.x + x * self.k, self.y + y * self.k

    def poly(self, *pts, fill=WHITE, w=LINE):
        self.s.path("M" + "L".join("%.2f %.2f" % self.at(*p) for p in pts) + "z", w, fill=fill)

    def box(self, x, y, w, h, fill=WHITE, r=0, lw=LINE):
        if not r:
            return self.poly((x, y), (x + w, y), (x + w, y + h), (x, y + h), fill=fill, w=lw)
        k = self.k
        a, b = self.at(x + r, y)
        self.s.path(f"M{a:.2f} {b:.2f}h{(w - 2 * r) * k:.2f}a{r * k} {r * k} 0 0 1 {r * k} {r * k}v{(h - 2 * r) * k:.2f}"
                    f"a{r * k} {r * k} 0 0 1 {-r * k} {r * k}h{-(w - 2 * r) * k:.2f}a{r * k} {r * k} 0 0 1 {-r * k} {-r * k}"
                    f"v{-(h - 2 * r) * k:.2f}a{r * k} {r * k} 0 0 1 {r * k} {-r * k}z", lw, fill=fill)

    def ellipse(self, x, y, rx, ry=None, fill=WHITE, w=LINE):
        (a, b), rx = self.at(x, y), rx * self.k
        ry = rx if ry is None else ry * self.k
        self.s.path(f"M{a - rx:.2f} {b:.2f}a{rx:.2f} {ry:.2f} 0 1 0 {2 * rx:.2f} 0a{rx:.2f} {ry:.2f} 0 1 0 {-2 * rx:.2f} 0z", w, fill=fill)

    def line(self, *pts, w=LINE):
        self.s.line(*(self.at(*p) for p in pts), w=w)

    def curve(self, d, w, stroke="#000"):
        """d: список команд (буква, точки) в миллиметрах детали."""
        self.s.path("".join(c + " ".join("%.2f %.2f" % self.at(*p) for p in pts) for c, pts in d), w, stroke=stroke)

    def screw(self, x, y, r=3):
        self.ellipse(x, y, r, fill=STEEL)
        for a in (45, 135):
            c, q = r * 0.65 * math.cos(math.radians(a)), r * 0.65 * math.sin(math.radians(a))
            self.line((x - c, y - q), (x + c, y + q), w=0.35)

    def text(self, x, y, t, size=2, anchor="middle"):
        self.s.text(*self.at(x, y), t, size, anchor)

    def width(self, x1, x2, y, t, up=False):
        """Размер по горизонтали, y: уровень размерной линии."""
        (a, b), (c, _) = self.at(x1, y), self.at(x2, y)
        self.s.line((a, b), (c, b), w=THIN)
        self.s.arrow(a, b, 180, 2); self.s.arrow(c, b, 0, 2)
        for x in (a, c):
            self.s.line((x, b - (2.5 if up else 1)), (x, b + (1 if up else 2.5)), w=THIN)
        self.s.text((a + c) / 2, b - 1, t, 2.8, "middle")

    def height(self, y1, y2, x, t):
        (a, b), (_, c) = self.at(x, y1), self.at(x, y2)
        self.s.line((a, b), (a, c), w=THIN)
        self.s.arrow(a, b, -90, 2); self.s.arrow(a, c, 90, 2)
        for y in (b, c):
            self.s.line((a - 1, y), (a + 2.5, y), w=THIN)
        self.s.text(a - 1, (b + c) / 2, t, 2.8, "middle", -90)


def note(s, x, y, x2, text, y2=None):
    """Выноска: точка на детали и надпись справа или слева от x2."""
    y2 = y if y2 is None else y2
    s.dot(x, y, 0.45)
    s.line((x, y), (x2, y2), w=THIN)
    left = x2 < x
    for i, t in enumerate(text.split("\n")):
        s.text(x2 + (-1 if left else 1), y2 + 1 + 4 * i, t, 2.8, "end" if left else "start")


def title(s, x, t):
    s.text(x, 6, t, 3.5, "middle")


def protection():
    s = Sheet(0, 0, 165, 76, "УЗО и автомат")
    v = View(s, 34, 16, 0.62)
    title(s, 45, "QF1, УЗО ABB")
    v.box(0, 0, 35, 85); v.box(0, 21, 35, 43, LIGHT)
    for x in (9, 26):
        v.screw(x, 7, 4); v.screw(x, 78, 4)
    v.box(0, 21, 35, 2.6, RED, lw=0.1)
    v.ellipse(8.5, 28, 4, 2.4); v.box(24, 26, 6, 2.6, "#2f9e44")
    v.text(2, 38, "F202 A", 1.9, "start"); v.text(2, 43, "10 mA", 1.7, "start")
    v.box(16, 34, 19, 18, WHITE); v.box(17, 37, 17, 13, BLUE); v.line((17, 45), (34, 45))
    v.width(0, 35, -5, "35"); v.height(0, 85, -5, "85")
    note(s, *v.at(8.5, 28), 60, "кнопка «Тест»", 27)
    note(s, *v.at(27, 43), 60, "синий рычаг", 43)
    v = View(s, 116, 16, 0.62)
    title(s, 127, "QF2, автомат EKF")
    v.box(0, 0, 36, 80); v.line((18, 0), (18, 80)); v.box(0, 18, 36, 44, LIGHT)
    for x in (9, 27):
        v.screw(x, 8, 4.4); v.screw(x, 72, 4.4)
        v.box(x - 3, 25, 6, 2, "#2f9e44", lw=0.1)
    v.text(3, 35, "C 6", 2.4, "start")
    v.box(2, 40, 15, 11, "#777"); v.box(19, 40, 15, 11, "#777"); v.box(2, 47, 32, 4, "#777")
    v.width(0, 36, -5, "36"); v.height(0, 80, -5, "80")
    note(s, *v.at(29, 26), 142, "индикатор", 27)
    note(s, *v.at(31, 45), 142, "серый рычаг,", 40); s.text(143, 45, "общий на", 2.8); s.text(143, 49, "два полюса", 2.8)
    s.save("part-protection.svg")


def din_side(v, pts, y1, fill=WHITE):
    """Вид сбоку: корпус и DIN-рейка слева от него."""
    v.poly(*pts, fill=fill)
    v.s.path("M%.2f %.2fv%.2f" % (*v.at(-1, y1), 35 * v.k), 1.1, stroke="#888")


def contactor():
    s = Sheet(0, 0, 165, 72, "Контактор")
    v = View(s, 48, 15, 0.6)
    title(s, 53, "Спереди"); title(s, 135, "Сбоку")
    v.box(0, 0, 17.5, 84); v.box(0, 19.5, 17.5, 45, LIGHT)
    v.line((0, 11), (17.5, 11)); v.line((0, 73.5), (17.5, 73.5))
    for x in (5, 12.7):
        v.screw(x, 6.8, 2.6); v.screw(x, 77.7, 2.6)
    v.screw(5, 15.8, 2.6); v.screw(5, 69.2, 2.6)
    v.box(7, 41, 2.4, 2.4, "#2f9e44"); v.box(11.5, 41, 4, 2.4, WHITE)
    v.text(8.75, 33, "22.32", 1.9); v.text(8.75, 54, "12 V", 1.9)
    v.width(0, 17.5, -5, "17,5"); v.height(0, 84, -5, "84")
    note(s, *v.at(12.7, 6.8), 64, "1, 3: контакты", 17)
    note(s, *v.at(5, 15.8), 64, "A1: катушка", 26)
    note(s, *v.at(13.5, 42.2), 64, "индикатор", 40.5)
    note(s, *v.at(5, 69.2), 64, "A2: катушка", 55)
    note(s, *v.at(12.7, 77.7), 64, "2, 4: контакты", 64)
    v = View(s, 118, 15, 0.6)
    din_side(v, [(0, 0), (25, 0), (25, 11), (44, 11), (44, 19.5), (57, 19.5), (57, 64.5), (44, 64.5), (44, 73.5), (25, 73.5), (25, 84), (0, 84)], 25)
    v.width(0, 57, -5, "57")
    note(s, *v.at(-1, 55), 112, "DIN-рейка", 58)
    s.save("part-contactor.svg")


def relay():
    s = Sheet(0, 0, 165, 68, "Реле и колодка")
    title(s, 42, "Реле MY4NJ"); title(s, 118, "Колодка PYF14A")
    v = View(s, 30, 17, 1.0)
    v.box(0, 0, 21.5, 28, "#dfeaf5", 1); v.box(4, 3, 13.5, 14, STEEL)
    v.box(6, 5, 9.5, 7, "#c98b4a"); v.box(0, 28, 21.5, 7, DARK)
    for x in (3.5, 8.3, 13.2, 18):
        v.box(x - 0.6, 35, 1.2, 6, STEEL)
    v.text(10.75, 23, "MY4NJ", 2.4); v.text(10.75, 26.8, "DC12V", 2)
    note(s, *v.at(19.5, 12), 57, "прозрачный", 27); s.text(58, 32, "корпус", 2.8)
    note(s, *v.at(18, 39), 57, "14 плоских", 54); s.text(58, 59, "выводов", 2.8)
    v = View(s, 108, 14, 0.7)
    v.box(0, 0, 29.5, 72, DARK, 1); v.box(3.5, 20, 22.5, 30, "#333")
    for r in range(4):
        for c in range(4):
            if r < 3 or c in (0, 3):
                v.box(6 + 5.2 * c, 24 + 6 * r, 1.8, 3.6, "#111", lw=0.15)
    for y, cols in ((4.5, (1, 2, 3)), (13, range(4)), (58.5, range(4)), (67, (0, 1, 2))):
        for c in cols:
            v.screw(4.5 + 6.8 * c, y, 2.3)
    v.ellipse(4.5, 4.5, 1.8, fill=WHITE); v.ellipse(24.9, 67, 1.8, fill=WHITE)
    note(s, *v.at(22, 34), 133, "гнёзда реле", 34)
    note(s, *v.at(24.9, 58.5), 133, "винты", 55)
    s.save("part-relay.svg")


def timer():
    s = Sheet(0, 0, 165, 58, "Таймер")
    title(s, 38, "Спереди"); title(s, 122, "Сбоку, с колодкой")
    v = View(s, 21, 17, 0.72)
    v.box(0, 0, 48, 48, GREY, 2); v.box(3, 3, 42, 19, "#3a1414")
    s.text(*v.at(24, 17.5), "0000", 7.5, "middle"); s.items[-1] = s.items[-1].replace('fill="#000"', 'fill="#ff5a4d"')
    v.box(5, 26, 38, 15, DARK)
    for i, t in enumerate("00H30"):
        v.box(7.5 + 7 * i, 29.5, 5, 8, WHITE); v.text(10 + 7 * i, 35.6, t, 2.4)
    v.text(24, 46, "DH48S-1Z", 1.8)
    v.width(0, 48, -5, "48"); v.height(0, 48, -5, "48")
    note(s, *v.at(41, 12), 60, "табло", 25)
    note(s, *v.at(41, 33), 60, "переключатели", 40); s.text(61, 45, "времени", 2.8)
    v = View(s, 96, 17, 0.5)
    v.box(0, 0, 6, 48, GREY); v.box(6, 1.6, 78, 44.8, "#e9e4d6"); v.box(84, -1, 32, 50, DARK, 1)
    for y in (5, 43):
        v.box(88, y - 3, 7, 6, STEEL)
    v.s.path("M%.2f %.2fv%.2f" % (*v.at(117.5, 6.5), 35 * v.k), 1.1, stroke="#888")
    v.width(0, 84, -7, "84")
    x, y = v.at(100, 30); s.dot(x, y, 0.45); s.line((x, y), (146, 46), w=THIN); s.text(146, 50, "колодка, 8 выводов", 2.8, "middle")
    s.save("part-timer.svg")


def level_sensor():
    s = Sheet(0, 0, 165, 106, "Датчик уровня")
    title(s, 38, "В сборе"); title(s, 114, "Как перевернуть поплавок")
    for x0, down in ((38, False), (114, True)):
        v = View(s, x0, 23, 0.85)  # размеры по даташиту SEN-SSI45
        v.curve([("M", [(0, -5.5)]), ("C", [(0, -13), (8, -9), (10, -15)])], 1.4, "#777")
        v.box(-5, -5.5, 10, 15, STEEL)
        for y in (-4, -2, 0, 2):
            v.line((-5, y), (5, y), w=0.2)
        v.box(-9, 3, 18, 4.5, STEEL); v.box(-7, 7.5, 14, 2, RED); v.box(-9, 9.5, 18, 5, STEEL)
        v.box(-4, 14.5, 8, 40, STEEL)
        if down:
            s.line(v.at(0, 54.5), v.at(0, 95), w=THIN, dash="3 1 0.6 1")
            v.box(-14, 57, 28, 28, "#e6e9eb", 4); v.line((-14, 71), (14, 71)); v.box(-6, 90, 12, 2, GREY)
            note(s, *v.at(6, 91), 127, "1. снять кольцо", 100)
            note(s, *v.at(12, 62), 134, "2. перевернуть", 70); s.text(135, 75, "поплавок", 2.8)
        else:
            v.box(-14, 18.5, 28, 28, "#e6e9eb", 4); v.line((-14, 32.5), (14, 32.5)); v.box(-6, 49.5, 12, 2, GREY)
            v.width(-14, 14, 63, "28", up=True); v.height(9.5, 54.5, -20, "45")
            note(s, *v.at(4, 0), 56, "резьба M10", 20)
            note(s, *v.at(5, 8.5), 56, "прокладка", 30)
            note(s, *v.at(12, 28), 56, "поплавок с магнитом", 46)
            note(s, *v.at(5.5, 50.5), 56, "стопорное кольцо", 66)
    s.save("part-level-sensor.svg")


def cable_float():
    s = Sheet(0, 0, 165, 68, "Поплавок на кабеле")
    v = View(s, 108, 7, 0.5)
    # жилы, потом кабель поверх них
    for y, c in ((84, "#7a4a21"), (95, "#111"), (106, "#3aa0d8")):
        v.curve([("M", [(-100, 95)]), ("L", [(-122, y)])], 1.1, c)
        s.dot(*v.at(-122, y), 0.6)
    v.curve([("M", [(-98, 95)]), ("C", [(-60, 95), (-70, 45), (-40, 45)]), ("L", [(-10, 45)])], 2.6, "#222")
    v.box(-52, 28, 34, 34, "#f08a24", 5); v.line((-45, 28), (-45, 62)); v.line((-25, 28), (-25, 62))
    v.poly((-14, 40), (6, 32), (6, 58), (-14, 50), fill=YELLOW)
    v.box(4, 5, 100, 80, YELLOW, 12); v.box(12, 12, 84, 66, BLUE, 9)
    for y, t in ((84, "коричневый: изолировать"), (95, "чёрный"), (106, "голубой")):
        s.text(45, v.at(0, y)[1] + 1.2, t, 2.8, "end")
    note(s, *v.at(-35, 33), 78, "груз на кабеле", 10)
    s.save("part-cable-float.svg")


def connector():
    s = Sheet(0, 0, 165, 70, "Разъём датчика")
    title(s, 40, "Вилка на кабель"); title(s, 125, "Гнездо на панель")
    v = View(s, 22, 26, 1.0)  # размеры SP13 по каталогу Weipu
    v.box(-8, 5.5, 10, 7, "#222"); v.box(0, 1.5, 11, 15, BLUE, 1); v.box(11, 2.5, 22, 13, DARK)
    v.box(33, 0, 15, 18, BLUE, 1)
    for y in (3.5, 6.5, 9.5, 12.5, 15.5):
        v.line((34, y), (47, y), w=0.2)
    for y in (6.5, 11.5):
        v.box(44, y - 0.8, 7, 1.6, "#d9b44a", lw=0.2)
    v.width(0, 48, -5, "48")
    v.height(0, 18, -12, "18")
    note(s, *v.at(5, 14), 24, "гайка кабеля", 53); note(s, *v.at(50, 11.5), 66, "штыри", 53)
    v = View(s, 112, 26, 1.0)
    v.box(-10, 2.5, 10, 13, DARK); v.box(0, -0.75, 3, 19.5, DARK); v.box(3, 0.5, 1.2, 17, "#111")
    v.box(4.2, -8, 3, 34, LIGHT); v.box(7.2, 0, 3, 18, DARK); v.box(10.2, 2.5, 3, 13, DARK)
    for y in (6.5, 11.5):
        v.box(13.2, y - 0.8, 4, 1.6, "#d9b44a", lw=0.2)
    note(s, *v.at(5.7, 23), 124, "стенка коробки", 57); note(s, *v.at(16.5, 11.5), 134, "под пайку", 45)
    note(s, *v.at(3.6, 16), 106, "прокладка", 50)
    s.save("part-connector.svg")


def power():
    s = Sheet(0, 0, 165, 72, "Блок питания")
    title(s, 53, "Спереди"); title(s, 136, "Сбоку")
    v = View(s, 48, 15, 0.58)
    v.box(0, 0, 17.5, 90, DARK); v.box(0, 22.4, 17.5, 45.2, "#333")
    for y in (13, 77):
        v.line((0, y), (17.5, y), w=0.2)
    for y in (6.5, 83.5):
        v.ellipse(6, y, 2.4, fill="#111"); v.ellipse(11.5, y, 2.4, fill="#111")
    v.ellipse(10, 31, 2.6, fill=GREY); v.line((8.4, 31), (11.6, 31))
    v.width(0, 17.5, -5, "17,5"); v.height(0, 90, -5, "90")
    note(s, *v.at(11.5, 6.5), 64, "+V, -V: выход 12 В", 19)
    note(s, *v.at(10, 31), 64, "подстройка напряжения", 33)
    note(s, *v.at(11.5, 83.5), 64, "N, L: вход 220 В", 63)
    v = View(s, 120, 15, 0.58)
    din_side(v, [(0, 0), (27, 0), (27, 13), (43, 13), (43, 22.4), (54.5, 22.4), (54.5, 67.6), (43, 67.6), (43, 77), (27, 77), (27, 90), (0, 90)], 27, "#5a5a5a")
    v.width(0, 54.5, -5, "54,5")
    note(s, *v.at(-1, 55), 112, "DIN-рейка", 58)
    s.save("part-power-supply.svg")


def enclosure():
    s = Sheet(0, 0, 165, 76, "Корпус")
    title(s, 42, "Спереди"); title(s, 112, "Сбоку")
    v = View(s, 22, 18, 0.135)
    v.box(0, 0, 300, 400, LIGHT, 14); v.box(10, 10, 280, 380, WHITE, 10)
    s.path("M%.2f %.2fh%.2fv%.2fh%.2fz" % (*v.at(29.5, 26), 241 * v.k, 348 * v.k, -241 * v.k), THIN, dash="2 1")
    for y in (130, 270):
        v.ellipse(262, y, 15, fill=GREY); v.line((262, y - 9), (262, y + 9))
    v.width(0, 300, -35, "300"); v.height(0, 400, -35, "400")
    note(s, *v.at(262, 130), 68, "замок", 30)
    note(s, *v.at(270.5, 330), 68, "монтажная", 60); s.text(69, 65, "панель внутри", 2.8)
    v = View(s, 100, 18, 0.135)
    v.box(0, 0, 142, 400, LIGHT, 5); v.box(142, 0, 28, 400, WHITE, 5)
    v.width(0, 170, -35, "170")
    note(s, *v.at(156, 200), 130, "дверца", 42)
    s.save("part-enclosure.svg")


if __name__ == "__main__":
    for draw in (protection, contactor, relay, timer, level_sensor, cable_float, connector, power, enclosure):
        draw()
