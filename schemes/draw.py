"""Рисует рисунки и схемы документа в SVG. Размеры в миллиметрах.

Запуск: pip install fonttools && python draw.py
Надписи переводятся в контуры, поэтому схемы одинаково выглядят на сайте и в PDF.
Шрифт osifont: https://github.com/hikikomori82/osifont
"""
import math
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = Path(__file__).parent
FONT = TTFont(HERE / "osifont.ttf")
GLYPHS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap()
_b = BoundsPen(GLYPHS)
GLYPHS[CMAP[ord("Н")]].draw(_b)
CAP = _b.bounds[3]
# этих русских букв в шрифте нет: берём похожую, у Э и э отражаем
SUBST = {"ё": ("ë", False), "Ё": ("Ë", False), "э": ("є", True), "Э": ("Є", True)}

THICK, THIN = 0.5, 0.25


class Sheet:
    """Рисунок: x, y, w, h задают видимую область."""

    def __init__(self, x, y, w, h, title):
        self.box, self.title, self.items = (x, y, w, h), title, []

    def path(self, d, w=THICK, dash=None, fill="none", stroke="#000"):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"{extra}/>')

    def line(self, *pts, w=THICK, dash=None):
        self.path("M" + "L".join(f"{x:g} {y:g}" for x, y in pts), w, dash)

    def rect(self, x, y, w, h, lw=THICK, fill="none"):
        self.path(f"M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}z", lw, fill=fill)

    def dot(self, x, y, r=0.8):
        self.items.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="#000"/>')

    def arrow(self, x, y, angle, size=3):
        a = math.radians(angle)
        pts = [(x, y)]
        for s in (-1, 1):
            b = a + math.pi + s * 0.2
            pts.append((x + size * math.cos(b), y + size * math.sin(b)))
        self.path("M" + "L".join(f"{p:.2f} {q:.2f}" for p, q in pts) + "z", 0.1, fill="#000")

    def text(self, x, y, s, size=3.5, anchor="start", rotate=0):
        """size: высота прописной буквы, y: базовая линия."""
        k = size / CAP
        glyphs, width = [], 0
        for ch in s:
            src, mirror = SUBST.get(ch, (ch, False))
            name = CMAP[ord(src)]
            glyphs.append((name, mirror, width))
            width += GLYPHS[name].width
        x0 = {"start": 0, "middle": -width / 2, "end": -width}[anchor]
        pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for name, mirror, pos in glyphs:
            g = GLYPHS[name]
            t = (-k, 0, 0, -k, (x0 + pos + g.width) * k, 0) if mirror else (k, 0, 0, -k, (x0 + pos) * k, 0)
            g.draw(TransformPen(pen, t))
        r = f" rotate({rotate})" if rotate else ""
        self.items.append(f'<path transform="translate({x:g} {y:g}){r}" d="{pen.getCommands()}" fill="#000" stroke="none"/>')

    def save(self, name):
        body = "\n".join(self.items)
        x, y, w, h = self.box
        (HERE / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" '
            f'width="{w}mm" height="{h}mm" role="img"><title>{self.title}</title>\n'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>\n{body}\n</svg>\n', encoding="utf-8")


def pipe(s, *pts):
    """Трубопровод: двойная линия."""
    d = "M" + "L".join(f"{x:g} {y:g}" for x, y in pts)
    s.path(d, 2.2)
    s.path(d, 1.5, stroke="#fff")


def water(s, x1, x2, y):
    s.line((x1, y), (x2, y), w=THIN)
    m = x1 + 5
    s.path(f"M{m - 1.5} {y - 2.6}h3l-1.5 2.6z", THIN)
    for i in (1, 2):
        s.line((m - 3 + i, y + i), (m + 3 - i, y + i), w=THIN)


def callout(s, x, y, x2, y2, n, left=False):
    """Номер позиции на полке линии-выноски."""
    e = -8 if left else 8
    s.dot(x, y, 0.5)
    s.line((x, y), (x2, y2), (x2 + e, y2), w=THIN)
    s.text(x2 + e / 2, y2 - 1, str(n), 5, "middle")


def system():
    s = Sheet(20, 20, 182, 212, "Состав системы")
    # дом
    s.line((40, 150), (40, 90)); s.line((130, 90), (130, 150))
    s.line((35, 90), (85, 24), (135, 90), (35, 90)); s.line((74, 90), (74, 150))
    # земля
    s.line((24, 150), (136, 150)); s.line((178, 150), (201, 150))
    for x in list(range(26, 136, 6)) + list(range(182, 201, 6)):
        s.line((x, 150), (x - 3, 153), w=THIN)
    # колодец
    for x in (136, 174):
        s.rect(x, 138, 4, 78)
        for y in range(141, 216, 4):
            s.line((x, y), (x + 4, y - 3), w=THIN)
    s.line((136, 216), (178, 216))
    water(s, 140, 174, 170)
    # бочка
    s.line((67, 52), (67, 86), (97, 86), (97, 52))
    water(s, 67, 97, 65)
    # трубы
    s.path("M67 57L42 60.7", 1.5); s.path("M67.3 57L42 60.7", 0.9, stroke="#fff"); s.arrow(37, 61.4, 171.5, 5)  # старая переливная трубка
    pipe(s, (161, 195), (161, 40), (78, 40), (78, 55)); s.arrow(161, 100, -90, 5)
    # насос и защитная труба
    s.line((146, 176), (146, 211), w=THICK); s.line((168, 176), (168, 211), w=THICK)
    s.rect(153, 194, 11, 13, fill="#ddd")
    # датчик в колодце
    s.line((149.5, 177), (149.5, 193), w=0.8)
    for y in (179, 189):
        s.rect(147.7, y, 3.6, 2.4, 0.35, "#000")
    # коробка, в ней УЗО и автомат
    s.rect(83, 110, 39, 18); s.text(111, 120.5, "12 В, реле", 2.5, "middle")
    s.rect(85, 113, 14, 12); s.text(92, 118, "УЗО,", 2.5, "middle"); s.text(92, 122.5, "автомат", 2.5, "middle")
    s.line((74, 119), (85, 119), w=0.8)
    s.text(75, 107, "~220 В", 2.5)
    s.line((122, 116), (156, 116), (156, 194), w=0.8)
    s.line((122, 122), (149.5, 122), (149.5, 177), dash="3 1.5")
    # поплавки в бочке
    s.line((111, 110), (111, 78), (100, 78), (100, 50), (84, 50), (84, 67), dash="3 1.5")
    s.line((92, 50), (92, 58), dash="3 1.5")
    s.rect(81.5, 67, 5, 2.4, 0.35, "#000"); s.rect(89.5, 58, 5, 2.4, 0.35, "#000")
    for x, y, t in ((57, 146, "Дом"), (102, 146, "Веранда"), (82, 83, "Бочка"), (52, 87, "Чердак"), (157, 222, "Колодец")):
        s.text(x, y, t, 3.5, "middle")
    callout(s, 160, 203, 184, 208, 1)
    callout(s, 149.5, 184, 130, 178, 2, True)
    callout(s, 84, 68, 142, 76, 3)
    callout(s, 92, 59, 142, 59, 4)
    callout(s, 116, 124, 119, 138, 5)
    callout(s, 90, 124, 92, 138, 6)
    callout(s, 48, 59.8, 42, 50, 7, True)
    callout(s, 161, 90, 178, 82, 8)
    callout(s, 168, 186, 184, 180, 9)
    # линии
    s.line((26, 228), (38, 228), w=0.8); s.text(41, 229.5, "220 В")
    s.line((66, 228), (78, 228), dash="3 1.5"); s.text(81, 229.5, "12 В, датчики")
    pipe(s, (122, 228), (134, 228)); s.text(137, 229.5, "вода")
    s.save("system.svg")


def contact(s, x, y, closed=False, delay=False):
    """Контакт высотой 10 мм на вертикальной линии: замыкающий или размыкающий."""
    s.line((x, y + 10), (x, y + 8))
    if closed:
        s.line((x, y), (x, y + 2), (x + 2.6, y + 2)); s.line((x, y + 8), (x + 2.6, y + 1))
    else:
        s.line((x, y), (x, y + 2)); s.line((x, y + 8), (x - 3, y + 2))
    if delay:  # замедление при срабатывании
        for dy in (-0.4, 0.4):
            s.line((x + 1.2, y + 5 + dy), (x + 6, y + 5 + dy), w=THIN)
        s.path(f"M{x + 7} {y + 2.8}A2.4 2.4 0 0 0 {x + 7} {y + 7.2}", THIN)


def coil(s, x, y):
    s.rect(x - 6, y, 12, 6)


def float_drive(s, x, y, closed=False):
    """Поплавковый привод контакта по ГОСТ 2.721, слева от контакта."""
    s.line((x + (1.1 if closed else -1.6), y + 5), (x - 10, y + 5), dash="1.6 0.9")
    s.line((x - 10, y + 5), (x - 10, y + 8))
    s.path(f"M{x - 15} {y + 11}A5.7 5.7 0 0 1 {x - 5} {y + 11}A5.7 5.7 0 0 1 {x - 15} {y + 11}z")


def control():
    s = Sheet(22, 30, 190, 198, "Логика управления насосом")
    T = s.text
    # силовая часть
    T(26, 45.8, "~220 В"); s.line((26, 48), (41, 48)); s.line((26, 38), (41, 38))
    T(27, 36.5, "N", 3); T(27, 52, "L", 3)
    s.rect(41, 33, 16, 20); T(49, 42, "QF1", 3.5, "middle"); T(49, 48.5, "УЗО", 3.5, "middle")
    s.line((57, 38), (62, 38)); s.line((57, 48), (62, 48))
    s.rect(62, 33, 16, 20); T(70, 42, "QF2", 3.5, "middle"); T(70, 48.5, "автомат", 2.8, "middle")
    s.line((78, 38), (155, 38), (155, 55)); s.line((78, 48), (130, 48), (130, 55))
    # оба провода насоса разрываются: вилку можно вставить любой стороной
    for y, k in ((55, "K2"), (70, "K3")):
        contact(s, 130, y); contact(s, 155, y); s.line((128.5, y + 5), (153.5, y + 5), dash="1.6 0.9")
        T(125, y + 6.5, k + ".1", 3.5, "end"); T(159, y + 6.5, k + ".2")
    for x in (130, 155):
        s.line((x, 65), (x, 70)); s.line((x, 80), (x, 90))
    s.rect(120, 90, 45, 11); T(142.5, 97.2, "M1 Насос", 3.5, "middle")
    s.line((84, 48), (84, 68)); s.line((93, 38), (93, 68)); s.dot(84, 48); s.dot(93, 38)
    s.rect(70, 68, 30, 20); T(85, 76.5, "G1 Блок", 3.5, "middle"); T(85, 83.5, "питания", 3.5, "middle")
    s.line((70, 73), (28, 73), (28, 200), (186, 200)); T(58, 72, "0 В", 3)
    s.line((70, 83), (42, 83), (42, 110), (186, 110)); T(56, 82, "+12 В", 3)
    # запас воды в колодце
    a, b, c, e, d = 52, 112, 138, 162, 186
    s.dot(a, 110); s.line((a, 110), (a, 116)); contact(s, a, 116); float_drive(s, a, 116)
    T(a + 4, 121, "SL1"); T(a + 4, 125.5, "«стоп»", 2.8)
    s.line((a, 126), (a, 142)); s.dot(a, 136); s.line((a, 136), (a + 25, 136), (a + 25, 142))
    contact(s, a, 142); float_drive(s, a, 142); T(a + 4, 147, "SL2"); T(a + 4, 151.5, "«пуск»", 2.8)
    contact(s, a + 25, 142); T(a + 29, 148.5, "K1.1")
    s.line((a + 25, 152), (a + 25, 158), (a, 158)); s.dot(a, 158)
    s.line((a, 152), (a, 178)); coil(s, a, 178); T(a + 8, 182.5, "K1"); s.line((a, 184), (a, 200)); s.dot(a, 200)
    # таймер и пуск насоса
    s.dot(b, 110); s.line((b, 110), (b, 116)); contact(s, b, 116, True); float_drive(s, b, 116, True)
    T(b + 5, 117.5, "SL3 рабочий", 3)
    T(b + 5, 122.5, "вкл. ниже 60 %", 2.8); T(b + 5, 127, "откл. выше 90 %", 2.8)
    s.line((b, 126), (b, 170)); s.dot(b, 132); s.line((b, 132), (c, 132), (c, 137))
    contact(s, c, 137); T(c + 4, 143.5, "K1.2"); s.line((c, 147), (c, 156))
    contact(s, c, 156, True, True); T(c + 10, 162.5, "KT1.1"); s.line((c, 166), (c, 178))
    # таймер со входом «пауза»: замкнутый K4.1 останавливает отсчёт
    s.rect(b - 12, 170, 24, 16); T(b + 4, 176.5, "KT1", 3.5, "middle"); T(b - 11, 183, "пауза", 2.5)
    s.line((b - 12, 172.5), (b - 20, 172.5), (b - 20, 173)); contact(s, b - 20, 173, True)
    s.line((b - 20, 183), (b - 20, 183.5), (b - 12, 183.5)); T(b - 23, 179.5, "K4.1", 3.5, "end")
    s.line((b, 186), (b, 200)); s.dot(b, 200)
    coil(s, c, 178); T(c + 8, 182.5, "K2"); s.line((c, 184), (c, 200)); s.dot(c, 200)
    # K4 включается вместе с K2
    s.dot(c, 172); s.line((c, 172), (e, 172), (e, 178))
    coil(s, e, 178); T(e + 8, 182.5, "K4"); s.line((e, 184), (e, 200)); s.dot(e, 200)
    # авария
    s.line((d, 110), (d, 116)); contact(s, d, 116, True); float_drive(s, d, 116, True); T(d + 5, 121, "SL4"); T(d + 5, 125.5, "аварийный", 2.8)
    s.line((d, 126), (d, 178)); coil(s, d, 178); T(d + 8, 182.5, "K3"); s.line((d, 184), (d, 200))
    # назначение цепей
    xs = (34, 96, 126, 175, 209)
    for x, w, lines in zip(xs, [q - p for p, q in zip(xs, xs[1:])],
                           (("Запас воды", "в колодце"), ("Предел", "времени"), ("Пуск насоса", "и отсчёта времени"), ("Защита", "от перелива"))):
        s.rect(x, 210, w, 16)
        for i, t in enumerate(lines):
            T(x + w / 2, 216.5 + 5.5 * i, t, 3, "middle")
    s.save("relay-logic.svg")


def mark(s, x, y, x2, text, y2=None):
    """Отметка уровня с выноской."""
    y2 = y if y2 is None else y2
    s.line((x, y), (x + 8, y), (x + 14, y2), (x2, y2), w=THIN)
    s.path(f"M{x + 2.5} {y - 2.4}L{x + 4} {y}L{x + 5.5} {y - 2.4}", THIN)
    s.text(x + 16, y2 - 1, text, 3)


def levels():
    s = Sheet(0, 0, 196, 80, "Уровни воды")
    s.text(24, 7, "Бочка", 3.5, "middle"); s.text(118, 7, "Колодец", 3.5, "middle")
    s.line((8, 12), (8, 76), (40, 76), (40, 12), w=0.7)
    for y, y2, t in ((19, 17, "переливная трубка"), (25, 25, "SL4 авария"), (31, 33, "90 %: SL3 откл."),
                     (45, 45, "60 %: SL3 вкл."), (53, 53, "50 %: запас в бочке")):
        s.line((8, y), (40, y), w=THIN, dash="2 1")
        mark(s, 40, y, 95, t, y2)
    s.line((104, 12), (104, 76), (132, 76), (132, 12), w=0.7)
    s.rect(112, 56, 12, 15, fill="#ddd"); s.text(118, 65, "Насос", 2.5, "middle")
    for y, t in ((36, "SL2 «пуск»"), (50, "SL1 «стоп»")):
        s.line((104, y), (132, y), w=THIN, dash="2 1")
        mark(s, 132, y, 179, t)
    s.line((176, 36), (176, 50), w=THIN); s.arrow(176, 36, -90); s.arrow(176, 50, 90)
    s.text(178, 44, "10–15 см", 2.8)
    s.save("water-levels.svg")


def work_float():
    """Три положения рабочего поплавка SL3."""
    s = Sheet(0, 0, 184, 96, "Рабочий поплавок SL3")
    y90, y75, y60 = 24, 34, 44
    for x, level, angle, title, state in ((22, 54, 75, "Ниже 60 %", "SL3 замкнут"),
                                          (78, y75, 0, "От 60 до 90 %", "SL3 не меняется"),
                                          (134, 19, -60, "Выше 90 %", "SL3 разомкнут")):
        s.line((x, 12), (x, 78), (x + 42, 78), (x + 42, 12), w=0.7)
        for y in (y90, y60):
            s.line((x, y), (x + 42, y), w=THIN, dash="2 1")
        s.line((x, level), (x + 42, level), w=0.5)
        s.path(f"M{x + 36.5} {level - 2.6}L{x + 38} {level}L{x + 39.5} {level - 2.6}", THIN)
        # кабель закреплён на стенке посередине между уровнями
        px, ca, sa = x + 9, math.cos(math.radians(angle)), math.sin(math.radians(angle))
        s.line((px, 12), (px, y75)); s.dot(px, y75)
        at = lambda u, v: (px + u * ca - v * sa, y75 + u * sa + v * ca)
        s.line((px, y75), at(10, 0))
        box = [at(10, -1.5), at(13, -3), at(20, -3), at(20, 3), at(13, 3), at(10, 1.5)]
        s.path("M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in box) + "z", fill="#ddd")
        s.text(x + 21, 85, title, 3.5, "middle"); s.text(x + 21, 91.5, state, 3.5, "middle")
    s.text(20, y90 + 1, "90 %", 3, "end"); s.text(20, y60 + 1, "60 %", 3, "end")
    s.save("work-float.svg")


def flow(s, *pts):
    """Линия потока со стрелкой на конце."""
    s.line(*pts)
    (x1, y1), (x2, y2) = pts[-2:]
    s.arrow(x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)))


def label(s, x, y, lines):
    for i, t in enumerate(lines):
        s.text(x, y + 1.7 + 5.6 * (i - (len(lines) - 1) / 2), t, 3.5, "middle")


def process(s, x, y, w, h, *lines):
    s.rect(x - w / 2, y - h / 2, w, h)
    label(s, x, y, lines)


def decision(s, x, y, *lines):
    s.path(f"M{x - 34} {y}L{x} {y - 13}L{x + 34} {y}L{x} {y + 13}z")
    label(s, x, y, lines)


def terminator(s, x, y, w, *lines):
    r = 5
    s.path(f"M{x - w / 2 + r} {y - r}H{x + w / 2 - r}A{r} {r} 0 0 1 {x + w / 2 - r} {y + r}"
           f"H{x - w / 2 + r}A{r} {r} 0 0 1 {x - w / 2 + r} {y - r}z")
    label(s, x, y, lines)


def algorithm():
    """Символы и линии по ГОСТ 19.701-90: вход сверху или слева, выход снизу или справа."""
    s = Sheet(14, 2, 168, 209, "Алгоритм управления насосом")
    x, r, back = 70, 140, 176
    terminator(s, x, 9, 56, "Подано 220 В")
    flow(s, (x, 14), (x, 24)); process(s, x, 31, 60, 14, "Выключить насос,", "сбросить таймер")
    flow(s, (x, 38), (x, 44)); decision(s, x, 57, "Уровень ниже", "60 %? (SL3)")
    flow(s, (x, 70), (x, 87)); decision(s, x, 100, "Есть запас воды", "в колодце? (K1)")
    flow(s, (x + 34, 100), (r - 21, 100)); process(s, r, 100, 42, 14, "Выключить насос,", "таймер на паузу")
    flow(s, (r + 21, 100), (168, 100), (168, 75), (x, 75))
    flow(s, (x, 113), (x, 120)); process(s, x, 127, 60, 14, "Включить насос,", "таймер считает")
    flow(s, (x, 134), (x, 142)); decision(s, x, 155, "Уровень выше", "90 %? (SL3)")
    flow(s, (x, 168), (x, 175)); decision(s, x, 188, "Время вышло?", "(KT1)")
    flow(s, (x + 34, 188), (r - 21, 188)); process(s, r, 188, 42, 10, "Выключить насос")
    flow(s, (r, 193), (r, 199)); terminator(s, r, 204, 48, "Ждать человека")
    # возвраты
    flow(s, (x, 201), (x, 207), (20, 207), (20, 81), (x, 81))
    s.line((x + 34, 57), (back, 57)); s.dot(back, 57)
    flow(s, (x + 34, 155), (back, 155), (back, 19), (x, 19))
    for tx, ty, t in ((x + 38, 55, "нет"), (x + 3, 73, "да"), (x + 37, 98, "нет"), (x + 3, 118, "да"),
                      (x + 38, 153, "да"), (x + 3, 173, "нет"), (x + 37, 186, "да"), (x + 3, 205.5, "нет")):
        s.text(tx, ty, t, 3)
    s.save("algorithm.svg")


if __name__ == "__main__":
    system()
    algorithm()
    control()
    levels()
    work_float()
