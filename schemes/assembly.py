"""Рисует сборочный чертёж коробки, таблицу проводов, монтаж диодов и разъёмов, спецификацию.

Запуск: python assembly.py
Размеры в миллиметрах. Детали расставлены в координатах монтажной панели,
начало в её левом верхнем углу. Размеры деталей взяты из даташитов.
"""
from draw import CAP, CMAP, GLYPHS, SUBST, Sheet, THIN

BOLD, LINE = 0.7, 0.35
GREY, WHITE = "#e8e8e8", "#fff"
NAME = "Контроллер насоса"

# ---- корпус и панель
BOX_W, BOX_H, BOX_D = 300, 400, 170
BASE_D = 142                 # глубина без дверцы, по аналогу IEK
PANEL_W, PANEL_H = 241, 348  # предположительно
PANEL_X, PANEL_Y = 29.5, 26  # панель от левого верхнего угла корпуса
PANEL_Z = 16                 # предположительно, от задней стенки

# ---- короба: x, y, ширина, высота, напряжение, где подпись (доля длины)
DUCTS = (
    (12, 5, 216, 25, "12 В", 0.88), (5, 136, 209, 25, "12 В", 0.88), (214, 30, 25, 288, "12 В", 0.4),
    (27, 166, 160, 25, "220 В", 0.85), (12, 318, 195, 25, "220 В", 0.61), (2, 166, 25, 152, "220 В", 0.4),
)  # углы панели свободны: там винты, которыми панель держится в корпусе
RAILS = ((8, 83, 204), (29, 253, 184))  # x, ось, длина
TOP, LOW_AXIS = RAILS[0][1], RAILS[1][1]

# ---- детали: x, ширина, высота, ось рейки
CLIP, CLIP_H = 9, 45  # упор Rexant 12-2901: ширина вдоль рейки, высота
CELL, CAP_W = 4.2, 2  # клемма, заглушка
XT_H = 60.8
PARTS = {
    "K1": (10, 29.5, 72, TOP), "K4": (47, 29.5, 72, TOP), "KT1": (89, 48, 58, TOP),
    "XT2": (148, 2 * CLIP + 10 * CELL + CAP_W, XT_H, TOP),
    "XT1": (29, CLIP + 6 * CELL + CAP_W, XT_H, LOW_AXIS),  # справа клеммы держит QF1, упора нет
    "QF1": (65.2, 35, 85, LOW_AXIS), "QF2": (100.2, 36, 80, LOW_AXIS),
    "K2": (142, 17.5, 84, LOW_AXIS), "K3": (168.5, 17.5, 84, LOW_AXIS),  # между K2 и K3 9 мм
    "G1": (191.5, 17.5, 90, LOW_AXIS),  # по бокам 5 мм, сверху 40 мм, снизу 20 мм для охлаждения
}
# ---- низ корпуса: x от левого края, диаметр отверстия, что стоит
GLANDS = ((55, 20, "XP1"), (100, 20, "XS1"))                      # кабельные вводы
SOCKETS = ((185, 17, "XS2"), (225, 13, "XS3"), (260, 13, "XS4"))  # гнёзда датчиков
FLANGE = {17: 25, 13: 19.5}  # наружный диаметр гнезда
GLAND_Z = 75
# ---- кронштейны сверху: уголок 40×40×40×2 с отверстием «капля» под шуруп 5 мм, головка 10 мм по ГОСТ 1144-80
LUGS = (75, 225)             # оси от левого края корпуса
LUG, LUG_T, PAD = 40, 2, 3   # полка и ширина, толщина, резина под полкой
KEY_LOW, KEY_UP, KEY_D, KEY_S = 14, 26, 12, 6  # центры от угла: широкая часть и верх паза; диаметр, ширина паза
LUG_HOLE = (24, 28, 4.5)     # отверстия под винты М4: между центрами, от стены, диаметр

# ---- провода: цепь, откуда, куда
BROWN, BLUE, GREEN, WHITE_W = "ПуГВ 1,5 коричневый", "ПуГВ 1,5 синий", "ПуГВ 1,5 жёлто-зелёный", "ПуГВ 0,75 белый"
MAINS = (
    ("L", "XT1:1", "QF1:1", BROWN), ("N", "XT1:2", "QF1:3", BLUE),
    ("L1", "QF1:2", "QF2:1", BROWN), ("N1", "QF1:4", "QF2:3", BLUE),
    ("L2", "QF2:2", "K2:1", BROWN), ("N2", "QF2:4", "K2:3", BLUE),
    ("L2", "K2:1", "G1:4", BROWN), ("N2", "K2:3", "G1:3", BLUE),
    ("L3", "K2:2", "K3:1", BROWN), ("N3", "K2:4", "K3:3", BLUE),
    ("L4", "K3:2", "XT1:4", BROWN), ("N4", "K3:4", "XT1:5", BLUE),
    ("PE", "XT1:3", "XT1:6", GREEN),
)
LOW = tuple((c, a, b, WHITE_W) for c, a, b in (
    ("1", "G1:1", "XT2:1"), ("1", "XT2:1", "XT2:4"), ("1", "XT2:4", "XT2:6"),
    ("0", "G1:2", "XT2:8"), ("0", "XT2:8", "XT2:9"), ("0", "XT2:9", "XT2:10"),
    ("0", "XT2:8", "K3:A2"), ("0", "K3:A2", "K2:A2"), ("0", "XT2:9", "KT1:2"),
    ("0", "XT2:10", "K1:13"), ("0", "XT2:10", "K4:13"),
    ("2", "XT2:2", "K1:9"), ("3", "XT2:3", "K1:14"), ("3", "XT2:3", "K1:5"),
    ("4", "XT2:5", "KT1:7"), ("4", "XT2:5", "K1:10"), ("5", "K1:6", "KT1:8"),
    ("6", "KT1:5", "K2:A1"), ("6", "K2:A1", "K4:14"), ("7", "XT2:7", "K3:A1"),
    ("8", "KT1:4", "K4:9"), ("8", "K4:9", "K4:10"), ("9", "KT1:1", "K4:1"), ("9", "K4:1", "K4:2"),
))
SOCKET_WIRES = tuple((c, a, b, WHITE_W) for c, a, b in (
    ("1", "XS2:1", "XT2:1"), ("2", "XS2:2", "XT2:2"), ("3", "XS2:3", "XT2:3"),
    ("1", "XS3:1", "XT2:4"), ("4", "XS3:2", "XT2:5"), ("1", "XS4:1", "XT2:6"), ("7", "XS4:3", "XT2:7"),
))
DIODES = (("3, 0", "K1:14", "K1:13", "VD1, полоской к 14"), ("6, 0", "K4:14", "K4:13", "VD2, полоской к 14"))
FIELD = (
    ("Вилка XP1, ПВС 3×1,5", (("L", "XP1, штырь", "XT1:1", "Коричневая"), ("N", "XP1, штырь", "XT1:2", "Синяя"), ("PE", "XP1, земля", "XT1:3", "Жёлто-зелёная"))),
    ("Розетка XS1, ПВС 3×1,5", (("L4", "XS1, гнездо", "XT1:4", "Коричневая"), ("N4", "XS1, гнездо", "XT1:5", "Синяя"), ("PE", "XS1, земля", "XT1:6", "Жёлто-зелёная"))),
    ("Колодец, КГтп-ХЛ 3×0,75", (("1", "SL1", "XP2:1", "Первая"), ("2", "SL1 и SL2", "XP2:2", "Вторая"), ("3", "SL2", "XP2:3", "Третья"))),
    ("Бочка, SL3, ПВС 2×0,75", (("1", "SL3, чёрный", "XP3:1", "Первая"), ("4", "SL3, голубой", "XP3:2", "Вторая"))),
    ("Бочка, SL4, ПВС 2×0,75", (("1", "SL4", "XP4:1", "Первая"), ("7", "SL4", "XP4:3", "Вторая"))),
)

# ---- спецификация: раздел, строки (формат, обозначение, наименование, кол., примечание, ключ позиции)
SPEC = (
    ("Документация", (
        ("А3", "КН.01 СБ", "Сборочный чертёж", "", "3 листа", None),
        ("А3", "КН.01 Э3", "Схема электрическая принципиальная", "", "", None),
        ("А4", "КН.01 ПЭ3", "Перечень элементов", "", "", None),
    )),
    ("Детали", (
        ("БЧ", "КН.01.01", "Рейка DIN 35×7,5, L = 204", "1", "", "rail1"),
        ("БЧ", "КН.01.02", "Рейка DIN 35×7,5, L = 184", "1", "", "rail2"),
        ("БЧ", "КН.01.03", "Кронштейн, уголок 40×40×40×2", "2", "Лист\u00a03", "lug"),
    )),
    ("Стандартные изделия", (
        ("", "", "Винт М4×10 ГОСТ 17473-80", "4", "Рейки", "screw"),
        ("", "", "Винт М4×20 ГОСТ 17473-80", "4", "КН.01.03", "screw16"),
        ("", "", "Гайка М4 ГОСТ 5915-70", "8", "", None),
        ("", "", "Шайба 4 ГОСТ 11371-78", "12", "", None),
    )),
    ("Прочие изделия", (
        ("", "", "Блок питания HDR-15-12, Mean Well", "1", "G1", "G1"),
        ("", "", "Ввод кабельный MG 20", "2", "XP1, XS1", "mg20"),
        ("", "", "Вилка VX10-B-IP44, ЭРА", "1", "XP1", "XP1"),
        ("", "", "Винт М4×12 полиамидный", "12", "С\u00a0гайкой", "nylon"),
        ("", "", "Выключатель автоматический mcb4763-2-06C-pro, EKF", "1", "QF2", "QF2"),
        ("", "", "Диод 1N4007", "2", "VD1, VD2", "VD"),
        ("", "", "Заглушка sak-st-1.5/2.5-3, EKF", "2", "", None),
        ("", "", "Клемма plc-jxb-st-1.5-3, EKF", "16", "XT1, XT2", "XT"),
        ("", "", "Контактор 22.32.0.012.4320, Finder", "2", "K2, K3", "K23"),
        ("", "", "Корпус ЩМПп 400×300×170 AYK304017, AY-KA", "1", "С панелью", "box"),
        ("", "", "Наконечник НШВИ 0,75–8", "70", "", None),
        ("", "", "Наконечник НШВИ 1,5–8", "40", "", None),
        ("", "", "Разъём SP13, 2 контакта", "1", "XP3, XS3", "XS3"),
        ("", "", "Разъём SP13, 4 контакта", "1", "XP4, XS4", "XS4"),
        ("", "", "Разъём SP17, 3 контакта", "1", "XP2, XS2", "XS2"),
        ("", "", "Реле MY4NJ DC12V", "2", "K1, K4;\nс\u00a0PYF14A", "K14"),
        ("", "", "Розетка RST16-21-44, Stekker", "1", "XS1", "XS1"),
        ("", "", "Таймер DH48S-1Z, OMCH", "1", "KT1; DC12V,\nс\u00a0колодкой", "KT1"),
        ("", "", "УЗО F202 A-16/0,01, ABB", "1", "QF1", "QF1"),
        ("", "", "Упор концевой на DIN-рейку", "3", "", "clip"),
        ("", "", "Шуруп 5×50 с\u00a0дюбелем", "2", "По стене", "wall"),
    )),
    ("Материалы", (
        ("", "", "Короб перфорированный 25×40", "1,3", "м", "duct"),
        ("", "", "Провод ПВС 3×1,5", "5", "XP1, XS1;\nм, уточнить", None),
        ("", "", "Провод ПуГВ 1×0,75 белый", "@low", "м", None),
        ("", "", "Провод ПуГВ 1×1,5 коричневый", "@brown", "м", None),
        ("", "", "Провод ПуГВ 1×1,5 синий", "@blue", "м", None),
        ("", "", "Провод ПуГВ 1×1,5 жёлто-зелёный", "@green", "м", None),
        ("", "", "Резина самоклеящаяся 40×3", "0,1", "м", "rubber"),
        ("", "", "Трубка ПВХ, внутри Ø4", "1", "м", "tube"),
        ("", "", "Трубка термоусадочная Ø2", "0,2", "м, 2 цвета", "sleeve"),
        ("", "", "Трубка термоусадочная Ø3", "0,3", "м", "sleeve3"),
    )),
)


def positions():
    pos, n = {}, 0
    for title, rows in SPEC[1:]:
        for row in rows:
            n += 1
            if row[5]:
                pos[row[5]] = n
    return pos


POS = positions()


def length(wires):
    """Метры провода: путь по коробам вдоль осей и 15 см запаса на каждый провод.

    Провода 220 В от нижнего зажима к верхнему идут через нижний, левый и верхний короба.
    """
    total = 0
    places = PARTS | {ref: (x - PANEL_X, 0, 0, BOX_H - PANEL_Y) for x, _, ref in SOCKETS}
    for _, a, b, kind in wires:
        (xa, wa, _, ya), (xb, wb, _, yb) = places[a.split(":")[0]], places[b.split(":")[0]]
        if kind in (BROWN, BLUE) and {a[:3], b[:3]} != {"XT1", "QF1"}:
            total += xa + wa / 2 + xb + wb / 2 - 29 + 220 + 150
        else:
            total += abs(xa + wa / 2 - xb - wb / 2) + abs(ya - yb) + 100 + 150
    return total / 1000


def text_width(t, size):
    return sum(GLYPHS[CMAP[ord(SUBST.get(c, (c, 0))[0])]].width for c in t) * size / CAP


def wrap(t, size, width):
    lines = [""]
    for word in t.split(" "):
        new = (lines[-1] + " " + word).strip()
        if text_width(new, size) <= width:
            lines[-1] = new
        else:
            lines.append(word)
    return lines


# ---------------------------------------------------------------- рамка и основные надписи

def grid(s, x0, y0, items):
    """Линии основной надписи: координаты от левого нижнего угла вверх."""
    for x1, y1, x2, y2, w in items:
        s.line((x0 + x1, y0 - y1), (x0 + x2, y0 - y2), w=w)


def frame_a3(s, code):
    s.rect(20, 5, 395, 287, BOLD)
    s.rect(20, 5, 70, 14, BOLD)  # графа 26, повёрнута на 180°
    s.text(55, 9.5, code, 5, "middle", 180)


def signatures(s, put, y0, names):
    for x, t in ((3.5, "Изм."), (12, "Лист"), (28.5, "№ докум."), (47.5, "Подп."), (60, "Дата")):
        put(x, y0 + 1.2, t, 2.2)
    for y, t in names:
        put(1, y + 1.3, t, 2.5, "start")


def stamp_first(s, code, kind, scale, sheets):
    """Форма 1, 185×55 мм."""
    x0, y0 = 230, 292
    grid(s, x0, y0, [(0, 55, 185, 55, BOLD), (0, 0, 0, 55, BOLD)]
         + [(x, 0, x, 55, BOLD) for x in (17, 40, 55, 65)]
         + [(7, 30, 7, 55, BOLD), (0, 30, 65, 30, BOLD), (0, 35, 65, 35, BOLD)]
         + [(0, y, 65, y, THIN) for y in (5, 10, 15, 20, 25, 40, 45, 50)]
         + [(65, 40, 185, 40, BOLD), (65, 15, 185, 15, BOLD), (135, 0, 135, 40, BOLD), (135, 35, 185, 35, BOLD),
            (135, 20, 185, 20, BOLD), (150, 20, 150, 40, BOLD), (167, 20, 167, 40, BOLD), (155, 15, 155, 20, BOLD),
            (140, 20, 140, 35, THIN), (145, 20, 145, 35, THIN)])
    put = lambda x, y, t, size=2.5, anchor="middle": s.text(x0 + x, y0 - y, t, size, anchor)
    signatures(s, put, 30, ((25, "Разраб."), (20, "Пров."), (15, "Т. контр."), (5, "Н. контр."), (0, "Утв.")))
    for x, t in ((142.5, "Лит."), (158.5, "Масса"), (176, "Масштаб")):
        put(x, 36.2, t)
    put(176, 25.5, scale, 3.5)
    put(136, 16.2, "Лист 1", anchor="start"); put(156, 16.2, f"Листов {sheets}", anchor="start")
    put(125, 45, code, 5); put(100, 30, NAME, 4); put(100, 23, kind, 3.5)


def stamp_next(s, x0, code, number):
    """Форма 2а, 185×15 мм: последующие листы."""
    y0 = 292
    grid(s, x0, y0, [(0, 15, 185, 15, BOLD), (0, 0, 0, 15, BOLD), (175, 0, 175, 15, BOLD), (175, 8, 185, 8, BOLD),
                     (0, 5, 65, 5, BOLD), (0, 10, 65, 10, THIN)] + [(x, 0, x, 15, BOLD) for x in (7, 17, 40, 55, 65)])
    put = lambda x, y, t, size=2.5, anchor="middle": s.text(x0 + x, y0 - y, t, size, anchor)
    signatures(s, put, 0, ())
    put(120, 5, code, 5); put(180, 10, "Лист", 2.2); put(180, 2.2, str(number), 3.5)


# ---------------------------------------------------------------- вспомогательное для видов

class View:
    """Вид: миллиметры изделия в миллиметры листа."""

    def __init__(self, s, x, y, k):
        self.s, self.x, self.y, self.k = s, x, y, k

    def at(self, x, y):
        return self.x + x * self.k, self.y + y * self.k

    def box(self, x, y, w, h, lw=LINE, fill=WHITE):
        a, b = self.at(x, y)
        self.s.rect(round(a, 3), round(b, 3), round(w * self.k, 3), round(h * self.k, 3), lw, fill)

    def poly(self, pts, lw=LINE, fill=WHITE):
        self.s.path("M" + "L".join("%.2f %.2f" % self.at(*p) for p in pts) + "z", lw, fill=fill)

    def ring(self, x, y, r, lw=THIN, fill="none"):
        (a, b), r = self.at(x, y), r * self.k
        self.s.path(f"M{a - r:.2f} {b:.2f}a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2 * r:.2f} 0z", lw, fill=fill)

    def line(self, *pts, w=LINE, dash=None):
        self.s.line(*(self.at(*p) for p in pts), w=w, dash=dash)

    def label(self, x, y, t, size=3.5, rotate=0):
        a, b = self.at(x, y)
        if rotate:
            self.s.text(a + size / 2, b, t, size, "middle", rotate)
        else:
            self.s.text(a, b + size / 2, t, size, "middle")


def dim_h(s, x1, x2, y, t, y1, y2=None, size=2.5, tx=None):
    """Горизонтальный размер на высоте y, выносные линии от y1 и y2."""
    for x, e in ((x1, y1), (x2, y1 if y2 is None else y2)):
        s.line((x, e), (x, y + (1.5 if y > e else -1.5)), w=THIN)
    s.line((x1, y), (x2, y), w=THIN)
    s.arrow(x1, y, 180, 2.2); s.arrow(x2, y, 0, 2.2)
    s.text((x1 + x2) / 2 if tx is None else tx, y - 0.8, t, size, "middle")


def dim_v(s, y1, y2, x, t, x1, x2=None, size=2.5):
    for y, e in ((y1, x1), (y2, x1 if x2 is None else x2)):
        s.line((e, y), (x + (1.5 if x > e else -1.5), y), w=THIN)
    s.line((x, y1), (x, y2), w=THIN)
    s.arrow(x, y1, -90, 2.2); s.arrow(x, y2, 90, 2.2)
    s.text(x - 0.8, (y1 + y2) / 2, t, size, "middle", -90)


def callout(s, x, y, sx, sy, n, left=False):
    """Номер позиции на полке, точка на детали."""
    s.dot(x, y, 0.5)
    s.line((x, y), (sx, sy), (sx + (-6 if left else 6), sy), w=THIN)
    s.text(sx + (-3 if left else 3), sy - 1, str(n), 3.5, "middle")


# ---------------------------------------------------------------- лист 1

def socket(v, x, d, wall):
    """Гнездо в нижней стенке: снаружи фланец и резьба, внутри корпус с контактами."""
    f = FLANGE[d]
    v.box(x - f / 2, wall, f, 3); v.box(x - d / 2, wall + 3, d, 7)
    v.box(x - d / 2, wall - 13, d, 9, THIN)


def bracket(v, x, y):
    """Кронштейн спереди: x ось, y низ уголка."""
    v.box(x - LUG / 2, y - LUG, LUG, LUG)
    v.box(x - LUG / 2, y - LUG_T, LUG, LUG_T, THIN)
    r, h = KEY_D / 2, KEY_S / 2
    dy = (r * r - h * h) ** 0.5
    k = v.k
    (a, b), (c, d) = v.at(x - h, y - KEY_LOW - dy), v.at(x + h, y - KEY_UP)
    v.s.path(f"M{a:.2f} {b:.2f}L{a:.2f} {d:.2f}A{h * k:.2f} {h * k:.2f} 0 0 1 {c:.2f} {d:.2f}L{c:.2f} {b:.2f}"
             f"A{r * k:.2f} {r * k:.2f} 0 1 1 {a:.2f} {b:.2f}z", LINE)


def bracket_side(v, x, y, wall=4):
    """Кронштейн сбоку: x плоскость стены, y верх корпуса. Уголок, резина, винт с гайкой."""
    v.box(x, y - PAD, LUG, PAD, THIN, GREY)
    top = y - PAD
    v.poly([(x, top - LUG), (x + LUG_T, top - LUG), (x + LUG_T, top - LUG_T), (x + LUG, top - LUG_T), (x + LUG, top), (x, top)])
    z = x + LUG_HOLE[1]
    v.box(z - 4, top - LUG_T - 3, 8, 3, THIN)
    v.box(z - 2, y + wall, 4, 7, THIN); v.box(z - 4.5, y + wall, 9, 1, THIN); v.box(z - 3.5, y + wall + 1, 7, 3.2, THIN)


def front(s, x, y):
    b = View(s, x, y, 0.5)
    for x0 in LUGS:
        bracket(b, x0, -PAD)
        b.box(x0 - LUG / 2, -PAD, LUG, PAD, THIN, GREY)
        for side in (-0.5, 0.5):
            b.box(x0 + side * LUG_HOLE[0] - 4, -PAD - LUG_T - 3, 8, 3, THIN)
    b.box(0, 0, BOX_W, BOX_H, 0.5); b.box(4, 4, BOX_W - 8, BOX_H - 8, THIN)
    p = View(s, *b.at(PANEL_X, PANEL_Y), 0.5)
    p.box(0, 0, PANEL_W, PANEL_H, LINE)
    for x0, y0, w, h, t, part in DUCTS:
        p.box(x0, y0, w, h, LINE, GREY)
        if h > w:
            p.label(x0 + w / 2, y0 + h * part, t, 2.5, -90)
        else:
            p.label(x0 + w * part, y0 + h / 2, t, 2.5)
    for x0, axis, w in RAILS:
        p.box(x0, axis - 17.5, w, 35, THIN); p.line((x0, axis - 13), (x0 + w, axis - 13), w=0.15); p.line((x0, axis + 13), (x0 + w, axis + 13), w=0.15)
    for ref, (x0, w, h, axis) in PARTS.items():
        top = axis - h / 2
        if ref.startswith("XT"):
            count = 6 if ref == "XT1" else 10
            for i in range(count):
                p.box(x0 + CLIP + CELL * i, top, CELL, h, THIN)
            p.box(x0 + CLIP + CELL * count, top, CAP_W, h, THIN)
            for u in (x0, x0 + w - CLIP)[:1 if ref == "XT1" else 2]:
                p.box(u, axis - CLIP_H / 2, CLIP, CLIP_H, THIN)
            mid = x0 + CLIP + CELL * count / 2
            p.box(mid - 9.5, axis - 6, 19, 12, 0, WHITE); p.label(mid, axis, ref, 3)
            p.label(x0 + CLIP + 2, top - 5, "1", 2.5); p.label(x0 + CLIP + CELL * (count - 0.5), top - 5, str(count), 2.5)
            continue
        p.box(x0 + (4 if ref == "KT1" else 0), top, 40 if ref == "KT1" else w, h)
        n, d, d2 = {"K1": (4, 3.6, 10), "K4": (4, 3.6, 10), "QF1": (2, 8, None), "QF2": (2, 8, None)}.get(ref, (2, 5.5, None))
        if ref == "KT1":  # колодка видна сверху и снизу из-под таймера
            p.box(x0, axis - 24, 48, 48)
            p.box(x0 + 3, axis - 21, 42, 17, THIN); p.box(x0 + 6, axis + 3, 36, 12, THIN)
            p.label(x0 + 24, axis - 12.5, ref, 3.5)
            continue
        for v in (d, h - d) + ((d2, h - d2) if d2 else ()):
            for i in range(n):
                p.ring(x0 + w * (i + 0.5) / n, top + v, 2.4)
        if ref in ("K2", "K3"):
            for v in (13.5, h - 13.5):
                p.ring(x0 + w / 4, top + v, 2.4)
        p.box(x0, axis - 22.5, w, 45, THIN)
        p.label(x0 + w / 2, axis - (10 if ref.startswith("QF") else 0), ref, 3.5)
        if ref.startswith("QF"):
            p.box(x0 + 4, axis + 2, w - 8, 10, THIN)
    for ref in ("K1", "K4"):
        x0, w, h, axis = PARTS[ref]
        diode(p, x0, w, axis + h / 2)
    for gx, d, _ in GLANDS:
        r = d * 0.6
        b.box(gx - r, BOX_H, 2 * r, 6); b.box(gx - r * 0.8, BOX_H + 6, 1.6 * r, 6)
        b.box(gx - r, BOX_H - 10, 2 * r, 6, THIN)
    for gx, d, ref in SOCKETS:
        socket(b, gx, d, BOX_H)
        b.label(gx - FLANGE[d] / 2 - 8, BOX_H + 6, ref, 3)
    return b, p


def diode(v, x0, w, edge, lw=THIN):
    """Диод DO-41 под нижним краем колодки: от зажима 14 (второй слева) к 13 (третий)."""
    a, c, y = x0 + w * 1.5 / 4, x0 + w * 2.5 / 4, edge + 5
    v.line((a, edge - 1.2), (a, y), (c, y), (c, edge - 1.2), w=lw)
    mid = (a + c) / 2
    v.box(mid - 2.6, y - 1.35, 5.2, 2.7, lw)
    v.box(mid - 1.9, y - 1.35, 0.9, 2.7, 0, "#000")
    return mid, y


def cables(s, b):
    """Вилка и розетка на кабелях с обрывом, контур упрощённый."""
    for gx, _, ref in GLANDS[:2]:
        for y1, y2 in ((BOX_H + 12, BOX_H + 23), (BOX_H + 28, BOX_H + 40)):
            for side in (-4, 4):
                b.line((gx + side, y1), (gx + side, y2), w=LINE)
        for y in (BOX_H + 23, BOX_H + 28):
            x1, y1 = b.at(gx - 5, y)
            s.path(f"M{x1:.2f} {y1:.2f}q1.25 -1.6 2.5 0t2.5 0", THIN)
        end = BOX_H + (86 if ref == "XP1" else 100)
        if ref == "XP1":
            for side in (-9.5, 9.5):
                b.box(gx + side - 2.4, end, 4.8, 19)
        b.box(gx - 6, BOX_H + 40, 12, 10)
        b.poly([(gx - 6, BOX_H + 50), (gx + 6, BOX_H + 50), (gx + 19, BOX_H + 60), (gx + 19, end), (gx - 19, end), (gx - 19, BOX_H + 60)])
        if ref == "XS1":
            for side in (-9.5, 9.5):
                b.line((gx + side - 2.4, end), (gx + side - 2.4, end - 19), (gx + side + 2.4, end - 19), (gx + side + 2.4, end), w=THIN, dash="1.5 0.8")
        b.label(gx, BOX_H + 70, ref, 3)


def section(s, x, y):
    """Разрез по таймеру и автомату: задняя стенка слева, дверца справа."""
    b = View(s, x, y, 0.5)
    b.box(0, 0, BASE_D, BOX_H, 0.5); b.box(4, 4, BASE_D - 4, BOX_H - 8, THIN)
    b.box(BASE_D, 0, BOX_D - BASE_D, BOX_H, 0.5)
    b.poly([(BASE_D, 6), (BOX_D - 4, 6), (BOX_D - 4, BOX_H - 6), (BASE_D, BOX_H - 6)], THIN)
    bracket_side(b, 0, 0)
    p = View(s, *b.at(PANEL_Z, PANEL_Y), 0.5)
    p.box(-1.5, 0, 1.5, PANEL_H, LINE, "#000")
    for x0, y0, w, h, *_ in DUCTS:
        if x0 < 113 < x0 + w:
            p.box(0, y0, 40, h, LINE, GREY)
    for _, axis, _ in RAILS:
        p.poly([(0, axis - 13), (7.5, axis - 13), (7.5, axis - 17.5), (6.5, axis - 17.5), (6.5, axis - 14), (0, axis - 14)], 0.15, "#000")
        p.poly([(0, axis + 13), (7.5, axis + 13), (7.5, axis + 17.5), (6.5, axis + 17.5), (6.5, axis + 14), (0, axis + 14)], 0.15, "#000")
    a = RAILS[0][1]
    p.box(3.5, a - 29, 21.6, 58); p.box(25, a - 22.4, 73.2, 44.8); p.box(98.2, a - 24, 6, 48)  # 84,1 мм по даташиту
    for v in (4, 10):
        p.box(104.2, a + v, 4.9, 3, THIN)
    p.label(61, a, "KT1")
    a = RAILS[1][1]
    p.poly([(2.5, a - 40), (48.5, a - 40), (48.5, a - 22.5), (68.5, a - 22.5), (68.5, a + 22.5), (48.5, a + 22.5), (48.5, a + 40), (2.5, a + 40)])
    p.box(68.5, a - 3, 6, 8, THIN); p.label(34, a, "QF2")
    socket(b, GLAND_Z, SOCKETS[0][1], BOX_H)
    return b, p


def bottom(s, x, y):
    """Вид снизу: дверца вверху, задняя стенка внизу."""
    v = View(s, x, y, 0.2)
    v.box(0, 0, BOX_W, BOX_D, 0.5); v.line((0, BOX_D - BASE_D), (BOX_W, BOX_D - BASE_D))
    for gx, d, _ in GLANDS + SOCKETS:
        v.ring(gx, BOX_D - GLAND_Z, d / 2, LINE)
        v.line((gx - 15, BOX_D - GLAND_Z), (gx + 15, BOX_D - GLAND_Z), w=0.15); v.line((gx, BOX_D - GLAND_Z - 15), (gx, BOX_D - GLAND_Z + 15), w=0.15)
    return v


NOTES = (
    "1. * Размеры для справок.",
    "2. ** Размеры предположительные. До сверления сверить их с купленным корпусом и разложить детали на панели.",
    "3. От панели до закрытой дверцы должно быть не меньше 140 мм, иначе не поместится таймер. За панелью нужно не меньше 10 мм под гайки.",
    f"4. Рейки и короба крепить к монтажной панели, вынув её из корпуса. Рейки крепить винтами поз. {POS['screw']}, гайки сзади. Короба крепить винтами поз. {POS['nylon']}. Размеры реек и коробов даны в инструкции по сборке. Короба не должны закрывать винты крепления панели.",
    "5. Отверстия в нижней стенке делать по листу\u00a03.",
    "6. Клеммы XT1 и XT2 считать слева направо.",
    "7. Провода соединять по листу 2. На оба конца надеть наконечник и метку с номером цепи, к гнёздам XS2–XS4 провода паять. Для колодок K1, K4 и KT1 наконечник выбрать по их зажимам.",
    "8. Провода 220 В и 12 В вести только в своих коробах. Провода 220 В не должны касаться панели.",
    f"9. Провода 12 В, которые идут к K2, K3 и G1 вне короба, закрыть трубкой поз. {POS['tube']}.",
    "10. Провода цепей 8 и 9 делать как можно короче.",
    "11. Диоды VD1 и VD2 ставить на колодки K1 и K4 полоской к зажиму 14, лист\u00a03.",
    f"12. Коробку вешать кронштейнами поз. {POS['lug']} на два шурупа поз. {POS['wall']}, между ними 150 мм. Снимать движением вверх, без отвёртки. Пока вставляют разъёмы, придерживать коробку сверху рукой.",
    "13. Заднюю стенку не сверлить.",
)


def drawing():
    s = Sheet(0, 0, 420, 297, f"{NAME}. Сборочный чертёж")
    frame_a3(s, "КН.01 СБ"); stamp_first(s, "КН.01 СБ", "Сборочный чертёж", "1:2", 3)
    FX, FY = 64, 29
    b, p = front(s, FX, FY)
    right, low = FX + BOX_W / 2, FY + BOX_H / 2
    panel_y = FY + PANEL_Y / 2
    dim_h(s, FX, right, FY + 6.5, "300*", FY + 6.5, tx=FX + 9)
    dim_v(s, FY, low, 37, "400*", FX)
    dim_v(s, panel_y, p.at(0, TOP)[1], 51, str(TOP), p.at(0, 0)[0], p.at(8, 0)[0])
    dim_v(s, panel_y, p.at(0, LOW_AXIS)[1], 44, str(LOW_AXIS), p.at(0, 0)[0], p.at(29, 0)[0])
    dim_h(s, p.at(0, 0)[0], p.at(PANEL_W, 0)[0], b.at(0, 383.5)[1], f"{PANEL_W}**", p.at(0, PANEL_H)[1])
    # номера позиций: точка на панели, полка, позиция
    for px, py, sx, key in ((38, 57, 118, "K14"), (75, 57, 118, "K14"), (83, 95, 128, "rail1"), (129, 67, 148, "KT1"),
                            (181, 57, 158, "XT"), (205.5, 67, 190, "clip"), (222, 14, 204, "duct")):
        callout(s, *p.at(px, py), sx, 18, POS[key])
    for px, py, sy, key in ((254, 90, 75, "box"), (200, 236, 146, "G1"), (163, 266, 160, "rail2"), (154, 291, 186, "K23"), (180, 291, 186, "K23")):
        callout(s, *p.at(px, py), right + 6, sy, POS[key])
    for px, py, sx, key in ((25.5, 383, 70, "mg20"), (42, 279, 84, "XT"), (82, 291, 107, "QF1"), (118, 289, 128, "QF2"),
                            (157, 382, 162, "XS2"), (197, 382, 181, "XS3"), (232, 382, 198, "XS4")):
        callout(s, *p.at(px, py), sx, 244, POS[key], px < 150)
    cables(s, b)
    for gx, y, sx, left, key in ((40, 470, 72, True, "XP1"), (114, 470, 127, False, "XS1")):
        callout(s, *b.at(gx, y), sx, 260, POS[key], left)
    # выносной элемент В, сам он на листе 3
    kx, ky = PARTS["K1"][0] + PARTS["K1"][1] / 2, RAILS[0][1] + PARTS["K1"][2] / 2
    p.ring(kx, ky, 8.5)
    ex, ey = p.at(kx - 8.5, ky)
    s.line((ex, ey), (74, ey + 4), (67, ey + 4), w=THIN); s.text(70.5, ey + 3, "В", 4, "middle")
    callout(s, *b.at(LUGS[1] + 16, -35), 196, 11, POS["lug"])
    # линия разреза Б–Б и стрелка вида А
    cx = p.at(118, 0)[0]
    for y1, y2, ya in ((FY - 9.5, FY - 5, FY - 8), (low + 7.5, low + 12, low + 10.5)):
        s.line((cx, y1), (cx, y2), w=0.9)
        s.line((cx, ya), (cx + 6, ya), w=THIN); s.arrow(cx + 6, ya, 0, 2.5)
        s.text(cx - 4, y2, "Б", 4)
    s.line((right - 4, low + 14), (right - 4, low + 2), w=THIN); s.arrow(right - 4, low + 2, -90, 2.5)
    s.text(right, low + 10, "А", 4)
    # разрез
    SX = 241
    q, r = section(s, SX, FY)
    s.text(SX + BOX_D / 4, FY - 11, "Б–Б", 5, "middle")
    dim_h(s, SX, SX + BOX_D / 2, FY + 9, "170*", FY + 9)
    callout(s, *q.at(35, -PAD / 2), SX + 26, FY - 9, POS["rubber"])
    dim_v(s, r.at(0, 0)[1], r.at(0, PANEL_H)[1], SX - 5, f"{PANEL_H}**", r.at(0, 0)[0])
    dim_h(s, r.at(0, 0)[0], r.at(109, 0)[0], r.at(0, 40)[1], "109**", r.at(0, 45)[1], r.at(0, RAILS[0][1] - 24)[1])
    dim_h(s, r.at(0, 0)[0], q.at(BOX_D - 4, 0)[0], r.at(0, 115)[1], "не меньше 140**", r.at(0, 120)[1])
    # вид снизу
    AX, AY = 139, 255
    v = bottom(s, AX, AY)
    s.text(AX + 63, AY + 6, "А (1:5)", 5)
    edge, y = 0, AY - 4
    for gx, *_ in GLANDS + SOCKETS:
        dim_h(s, v.at(edge, 0)[0], v.at(gx, 0)[0], y, str(gx - edge), AY if edge == 0 else v.at(0, BOX_D - GLAND_Z - 15)[1], v.at(0, BOX_D - GLAND_Z - 15)[1])
        edge = gx
    dim_v(s, v.at(0, BOX_D - GLAND_Z)[1], v.at(0, BOX_D)[1], AX - 5, str(GLAND_Z), v.at(40, 0)[0], AX)
    for i, t in enumerate(("Отверстия:", "⌀20: XP1, XS1", "⌀17: XS2", "⌀13: XS3, XS4")):
        s.text(AX + 63, AY + 14 + 5 * i, t.replace("⌀", "Ø"), 3)
    # технические требования
    y = FY - 4
    for note in NOTES:
        for i, t in enumerate(wrap(note, 3, 78)):
            s.text(333, y, t, 3); y += 5
        y += 1.2
    return s


# ---------------------------------------------------------------- лист 2

class Table:
    """Таблица: ширины граф, строки по 6 мм. Строка из одного текста становится подзаголовком."""

    def __init__(self, s, x, y, cols, size=3, step=6):
        self.s, self.x, self.y, self.top, self.size, self.step = s, x, y, y, size, step
        self.widths, self.w = [c[1] for c in cols], sum(c[1] for c in cols)
        self.parts = []  # участки с графами
        self.row([c[0] for c in cols], 8)
        s.line((x, y), (x + self.w, y), w=BOLD); s.line((x, self.y), (x + self.w, self.y), w=BOLD)

    def row(self, cells, step=None):
        s, step, x = self.s, step or self.step, self.x
        base = self.y + step / 2 + self.size / 2
        for i, (w, t) in enumerate(zip(self.widths, cells)):
            s.text(x + w / 2 if i < 2 else x + 2, base, t, self.size, "middle" if i < 2 else "start")
            if i:
                s.line((x, self.y), (x, self.y + step), w=LINE)
            x += w
        self.y += step
        s.line((self.x, self.y), (self.x + self.w, self.y), w=THIN)

    def title(self, t):
        self.s.text(self.x + self.w / 2, self.y + self.step / 2 + self.size / 2, t, self.size, "middle")
        self.y += self.step
        self.s.line((self.x, self.y), (self.x + self.w, self.y), w=LINE)

    def close(self):
        self.s.rect(self.x, self.top, self.w, self.y - self.top, BOLD)


def pins(s, x, y):
    """Где на деталях нужные выводы. Вид спереди, без масштаба."""
    s.text(x, y, "Где находятся выводы", 3.5)
    y += 7
    def part(px, w, name, up, down, note=""):
        s.rect(px, y + 5, w, 40, LINE)
        for rows, base, sign in ((up, y + 10, 1), (down, y + 40, -1)):
            for r, row in enumerate(rows):
                for i, t in enumerate(row):
                    if t:
                        cx, cy = px + w * (i + 0.5) / len(row), base + sign * 8 * r
                        s.path(f"M{cx - 2.9:.2f} {cy:.2f}a2.9 2.9 0 1 0 5.8 0a2.9 2.9 0 1 0 -5.8 0z", THIN)
                        s.text(cx, cy + 1.2, t, 2.4, "middle")
        s.text(px + w / 2, y + 26.5, name, 3.2, "middle")
        s.text(px + w / 2, y + 3, note, 2.5, "middle")
    part(x, 17, "QF1", (("1", "3"),), (("2", "4"),))
    part(x + 21, 17, "QF2", (("1", "3"),), (("2", "4"),))
    part(x + 42, 17, "K2, K3", (("1", "3"), ("A1", "")), (("2", "4"), ("A2", "")))
    part(x + 63, 17, "G1", (("1", "2"),), (("3", "4"),))
    part(x + 84, 32, "K1*, K4*", (("", "", "2", "1"), ("", "", "6", "5")), (("", "14", "13", ""), ("", "", "10", "9")))
    part(x + 120, 32, "KT1*", (("6", "5", "4", "3"),), (("7", "8", "1", "2"),))
    s.text(x, y + 51, "* Расположение взято из даташитов Omron на колодки PYF14A-E и PF085A.", 2.8)
    s.text(x, y + 56, "До монтажа сверить с номерами на купленных колодках.", 2.8)


def wires():
    s = Sheet(0, 0, 420, 297, f"{NAME}. Таблица проводов")
    frame_a3(s, "КН.01 СБ"); stamp_next(s, 230, "КН.01 СБ", 2)
    s.text(25, 25.5, "Провода внутри коробки", 3.5)
    t = Table(s, 25, 28, (("№", 10), ("Цепь", 15), ("Откуда", 28), ("Куда", 28), ("Провод", 62), ("Готово", 20)))
    n = 0
    for title, rows in (("220 В", MAINS), ("12 В", LOW), ("Диоды", DIODES)):
        t.title(title)
        for row in rows:
            n += 1
            t.row([str(n), *row, ""])
    t.close()
    s.text(228, 11.5, "Кабели снаружи", 3.5)
    t = Table(s, 228, 14, (("№", 10), ("Цепь", 15), ("Откуда", 38), ("Куда", 28), ("Жила", 62), ("Готово", 20)))
    for title, rows in FIELD:
        t.title(title)
        for row in rows:
            n += 1
            t.row([str(n), *row, ""])
    t.close()
    s.text(228, t.y + 9, "От гнёзд датчиков до клемм", 3.5)
    t = Table(s, 228, t.y + 11.5, (("№", 10), ("Цепь", 15), ("Откуда", 38), ("Куда", 28), ("Провод", 62), ("Готово", 20)))
    for row in SOCKET_WIRES:
        n += 1
        t.row([str(n), *row, ""])
    t.close()
    pins(s, 228, t.y + 11)
    return s


# ---------------------------------------------------------------- лист 3

def steps(s, x, y, items, width):
    for i, item in enumerate(items, 1):
        for t in wrap(f"{i}. {item}", 3, width):
            s.text(x, y, t, 3); y += 5
        y += 1.5
    return y


def diode_detail(s, x, y):
    """Выносной элемент В: низ колодки реле с диодом, y: верхний край."""
    _, w, h, _ = PARTS["K1"]
    cut, k = 54, 2.5
    v = View(s, x, y - cut * k, k)
    v.line((0, cut), (0, h), (w, h), (w, cut), w=0.5)
    a, c = v.at(0, cut)
    step = w * k / 8
    s.path(f"M{a:.2f} {c:.2f}q{step / 2:.2f} -2 {step:.2f} 0" + f"t{step:.2f} 0" * 7, THIN)
    left, right, low = w * 1.5 / 4, w * 2.5 / 4, h + 6
    for up, names in ((10, ("12", "11", "10", "9")), (3.6, ("4", "14", "13", ""))):
        for i, t in enumerate(names):
            v.ring(w * (i + 0.5) / 4, h - up, 2.4, LINE, WHITE)
            if t:
                v.label(w * (i + 0.5) / 4, h - up, t, 3)
    for px, side in ((left, -1), (right, 1)):  # вывод диода в трубке, рядом провод с наконечником
        v.box(px - 0.75, h - 0.6, 1.5, low - h + 1.35, LINE, GREY)
    mid = (left + right) / 2
    v.box(left - 0.75, low - 0.75, mid - 2.6 - left + 0.75, 1.5, LINE, GREY); v.box(mid + 2.6, low - 0.75, right + 0.75 - mid - 2.6, 1.5, LINE, GREY)
    v.box(mid - 2.6, low - 1.35, 5.2, 2.7, LINE)
    v.box(mid - 1.9, low - 1.35, 0.9, 2.7, 0, "#000")
    callout(s, *v.at(mid + 1.2, low + 0.6), x + w * k - 10, y + 70, POS["VD"])
    callout(s, *v.at(right, h + 2.5), x + w * k + 3, y + 53, POS["sleeve"])
    bx, by = v.at(mid - 1.45, low + 1.35)
    s.line((bx, by), (x + 14, y + 70), (x - 2, y + 70), w=THIN)
    s.text(x - 1, y + 69, "Полоска", 3)


def connector_detail(s, x, y):
    """Разъём в нижней стенке, разрез: коробка сверху, кабель снизу. y: стенка."""
    v = View(s, x, y, 1.5)
    v.box(-22, 0, 44, 3, LINE, GREY)
    v.box(-6.5, -10, 13, 13, LINE)               # корпус гнезда внутри
    v.box(-9.75, -4, 19.5, 4, LINE)              # гайка
    v.box(-9.75, 3, 19.5, 1.2, 0, "#000")        # прокладка
    v.box(-9.75, 4.2, 19.5, 2.8, LINE); v.box(-6.5, 7, 13, 7, LINE)
    for px in (-3, 3):
        v.box(px - 0.8, -14, 1.6, 4, LINE)
        v.box(px - 1.4, -23, 2.8, 10, THIN, WHITE)
        v.line((px, -23), (px, -29), w=LINE)
    v.box(-9, 19, 18, 13, LINE); v.box(-6.5, 32, 13, 17, LINE); v.box(-7.5, 49, 15, 13, LINE)
    v.box(-3, 62, 6, 9, LINE)
    v.line((0, -31), (0, 73), w=THIN, dash="5 1 0.8 1")
    for px, py, sy, t in ((-3, -18, -31, "Трубка поз. " + str(POS["sleeve3"])), (-8, -2, -15, "Гайка"), (-15, 1.5, 1.5, "Стенка"),
                          (-8, 3.6, 18, "Прокладка"), (-7, 25, 34, "Вилка кабеля"), (-6, 55, 55, "Гайка кабеля")):
        a, b = v.at(px, py)
        s.dot(a, b, 0.5); s.line((a, b), (x - 36, y + sy), (x - 60, y + sy), w=THIN)
        s.text(x - 60, y + sy - 1, t, 3)


def face(s, x, y, ref, series, contacts):
    """Вилка со стороны штырей, ключ вверху. contacts: номер, положение, цепь."""
    s.path(f"M{x - 14.5:.2f} {y:.2f}a14.5 14.5 0 1 0 29 0a14.5 14.5 0 1 0 -29 0z", 0.5)
    s.rect(x - 1.5, y - 14.5, 3, 2.5, LINE)
    for num, cx, cy, net in contacts:
        s.dot(x + cx, y + cy, 1.3)
        s.text(x + cx, y + cy - 2.4, num, 3, "middle")
        s.text(x + cx, y + cy + 5, net, 2.5, "middle")
    s.text(x, y - 21, ref, 3.5, "middle"); s.text(x, y - 16, series, 2.8, "middle")


def hole(s, x, y, d, flat, t, both=False):
    """Отверстие в масштабе 1:1: у SP13 с лыской, у SP17 с двумя (flat: размер между ними)."""
    r = d / 2
    if both:
        c = flat / 2
        h = (r * r - c * c) ** 0.5
        s.path(f"M{x - h:.2f} {y - c:.2f}L{x + h:.2f} {y - c:.2f}A{r} {r} 0 0 1 {x + h:.2f} {y + c:.2f}"
               f"L{x - h:.2f} {y + c:.2f}A{r} {r} 0 0 1 {x - h:.2f} {y - c:.2f}z", 0.5)
        dim_v(s, y - c, y + c, x + r + 7, str(flat).replace(".", ","), x + h)
    elif flat:
        c = flat - r
        h = (r * r - c * c) ** 0.5
        s.path(f"M{x - h:.2f} {y - c:.2f}A{r} {r} 0 1 0 {x + h:.2f} {y - c:.2f}z", 0.5)
        dim_v(s, y - c, y + r, x + r + 7, str(flat).replace(".", ","), x + h, x)
    else:
        s.path(f"M{x - r} {y}a{r} {r} 0 1 0 {d} 0a{r} {r} 0 1 0 {-d} 0z", 0.5)
    s.line((x - r - 3, y), (x + r + 3, y), w=0.15); s.line((x, y - r - 3), (x, y + r + 3), w=0.15)
    for i, line in enumerate(t):
        s.text(x, y + r + 9 + 5 * i, line, 3, "middle")


DIODE_STEPS = (
    f"Надеть на выводы диода трубку поз. {POS['sleeve']}: красную со стороны полоски, синюю с другой.",
    "Вывод с красной трубкой поставить под винт 14, с синей под винт 13. Провод схемы ставить под тот же винт.",
    "Пока вторые концы проводов не подключены, проверить тестером в режиме диода: плюс на 13, минус на 14, должно быть 0,5–0,7 В. Наоборот цепь разомкнута.",
    "Перепутанный диод при включении реле замкнёт 12 В и может испортить датчик. Пока проверка не пройдена, питание не включать.",
)
SOCKET_STEPS = (
    "Нижняя стенка: для SP17 не толще 3 мм, для SP13 не толще 3,5 мм.",
    "Центры отверстий взять с вида А, лист 1. В отверстии под SP13 нужна лыска, под SP17 две лыски, как на рисунке: без них гнездо проворачивается.",
    "Гнездо ставить с прокладкой снаружи.",
    "Провода припаять до установки панели. Номера контактов сверить с номерами на самом разъёме.",
    "Диаметр кабеля: 5–8 мм для SP13 (исполнение II), 6–10 мм для SP17. На зиму вилки закрыть крышками.",
)


def bracket_detail(s, x, y):
    """Кронштейн КН.01.03 в масштабе 1:1: спереди и сверху."""
    s.text(x + 28, y - 9, f"Кронштейн поз. {POS['lug']} (1:1)", 5, "middle")
    v = View(s, x, y + LUG, 1)
    bracket(v, LUG / 2, 0)
    dim_h(s, x, x + LUG, y - 2, "40", y)
    dim_v(s, y + LUG - KEY_UP, y + LUG, x - 10, str(KEY_UP), x + LUG / 2, x)
    dim_v(s, y + LUG - KEY_LOW, y + LUG, x - 4, str(KEY_LOW), x + LUG / 2, x)
    a, b = v.at(LUG / 2 + 4.24, -KEY_LOW - 4.24)
    s.line((a, b), (x + 44, y + 17), (x + 52, y + 17), w=THIN); s.text(x + 48, y + 16, f"Ø{KEY_D}", 2.5, "middle")
    a, b = v.at(LUG / 2 + KEY_S / 2, -KEY_UP + 2)
    s.line((a, b), (x + 44, y + 9), (x + 52, y + 9), w=THIN); s.text(x + 48, y + 8, f"паз {KEY_S}", 2.5, "middle")
    # полка сверху, стена вверху
    step, off, d = LUG_HOLE
    t = y + LUG + 6
    w = View(s, x, t, 1)
    w.box(0, 0, LUG, LUG); w.box(0, 0, LUG, LUG_T, THIN)
    for side in (-0.5, 0.5):
        cx = LUG / 2 + side * step
        w.ring(cx, off, d / 2, LINE)
        w.line((cx - 4, off), (cx + 4, off), w=0.15); w.line((cx, off - 4), (cx, off + 4), w=0.15)
    dim_v(s, t, t + off, x - 4, str(off), x, x + 8 - d / 2)
    dim_h(s, x + 8, x + 8 + step, t + 18, str(step), t + off - d / 2)
    a, b = w.at(LUG / 2 + step / 2 + d / 2, off)
    s.line((a, b), (x + 44, t + 22), (x + 60, t + 22), w=THIN); s.text(x + 52, t + 21, "2 отв. Ø4,5", 2.5, "middle")


def hanging_detail(s, x, y):
    """Коробка на стене, разрез по винту кронштейна, масштаб 1:1. y: верх корпуса."""
    s.text(x + 24, y - 50, "Подвеска на стене (1:1)", 5, "middle")
    v = View(s, x, y, 1)
    v.box(-5, -LUG - 5, 5, LUG + 20, 0, GREY); v.line((0, -LUG - 5), (0, 15), w=LINE)
    v.line((55, 0), (0, 0), (0, 14), w=0.5); v.line((55, 4), (4, 4), (4, 14), w=THIN)
    bracket_side(v, 0, 0)
    cy = -PAD - KEY_UP
    v.poly([(LUG_T, cy - 5), (LUG_T + 2.4, cy - 3.8), (LUG_T + 3.5, cy), (LUG_T + 2.4, cy + 3.8), (LUG_T, cy + 5)])
    for side in (-2.5, 2.5):
        v.line((-5, cy + side), (LUG_T, cy + side), w=THIN, dash="1.5 0.8")
    for px, py, sx, sy, key in ((4, cy, 14, -36, "wall"), (LUG_T / 2, -12, 14, -20, "lug"), (28, -PAD - LUG_T - 1.5, 38, -16, "screw16"), (36, -PAD / 2, 60, -8, "rubber")):
        callout(s, *v.at(px, py), x + sx, y + sy, POS[key])
    for t, line in enumerate(("Шуруп не дотягивать на 3 мм.", "Коробку надеть широкой частью", "отверстия и опустить на 12 мм.", "Оси кронштейнов в 75 мм", "от боков коробки.")):
        s.text(x + 62, y - 34 + 5 * t, line, 3)


def mounting():
    s = Sheet(0, 0, 420, 297, f"{NAME}. Монтаж диодов и разъёмов")
    frame_a3(s, "КН.01 СБ"); stamp_next(s, 230, "КН.01 СБ", 3)
    s.text(90, 29, "В (2,5:1), крепление диода", 5, "middle")
    diode_detail(s, 53, 42)
    s.text(90, 121, "На K1 стоит VD1, на K4 так же VD2. Номера сверить с колодкой.", 3, "middle")
    steps(s, 28, 131, DIODE_STEPS, 125)
    s.text(236, 16, "Разъём датчика (упрощённо)", 5, "middle")
    connector_detail(s, 248, 72)
    steps(s, 170, 195, SOCKET_STEPS, 118)
    s.text(350, 16, "Вилки со стороны штырей", 5, "middle")
    face(s, 318, 50, "XP2, колодец", "SP17", (("1", -6, -4, "1"), ("3", 6, -4, "3"), ("2", 0, 5, "2")))
    face(s, 352, 50, "XP3, SL3", "SP13", (("2", -5, 0, "4"), ("1", 5, 0, "1")))
    face(s, 386, 50, "XP4, SL4", "SP13", (("2", -5, -6, "–"), ("1", 5, -6, "1"), ("3", -5, 6, "7"), ("4", 5, 6, "–")))
    for i, t in enumerate(("Над штырём номер контакта, под ним номер цепи.", "Ключ вверху. Сверить с номерами на разъёме.")):
        s.text(306, 72 + 5 * i, t, 3)
    s.text(350, 100, "Отверстия (1:1)", 5, "middle")
    hole(s, 325, 122, 17, 15.6, ("Ø17 с двумя лысками, XS2",), True)
    hole(s, 375, 122, 13, 12.3, ("Ø13, XS3 и XS4",))
    bracket_detail(s, 325, 183); hanging_detail(s, 38, 276)
    return s


# ---------------------------------------------------------------- спецификация

def spec_rows():
    amounts = {"@low": LOW + SOCKET_WIRES, "@brown": [w for w in MAINS if w[3] == BROWN], "@blue": [w for w in MAINS if w[3] == BLUE],
               "@green": [w for w in MAINS if w[3] == GREEN]}
    n, out = 0, []
    for i, (title, rows) in enumerate(SPEC):
        out += [None, title, None]
        for fmt, code, name, count, note, _ in rows:
            n += i > 0
            if count in amounts:
                count = f"{max(1, round(length(amounts[count]) + 0.49))}"
            lines = wrap(name, 3.3, 60)
            out.append((fmt, str(n) if i else "", code, lines[0], count, note))
            out += [("", "", "", more, "", "") for more in lines[1:]]
    return out[1:]


def spec_sheet(rows, number, total):
    """Форма 1 и 1а по ГОСТ 2.106-96."""
    s = Sheet(0, 0, 210, 297, f"{NAME}. Спецификация")
    X, top, bottom = 20, 5, 292
    s.rect(X, top, 185, bottom - top, BOLD)
    xs = [X, X + 6, X + 12, X + 20, X + 90, X + 153, X + 163, X + 185]
    end = top + 15 + 8 * len(rows)
    for x in xs[1:-1]:
        s.line((x, top), (x, end), w=BOLD)
    s.line((X, top + 15), (X + 185, top + 15), w=BOLD)
    for i in range(1, len(rows) + 1):
        s.line((X, top + 15 + 8 * i), (X + 185, top + 15 + 8 * i), w=BOLD if i == len(rows) else THIN)
    mid = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    for i, t in ((0, "Формат"), (1, "Зона"), (2, "Поз.")):
        s.text(mid[i] + 1.2, top + 7.5, t, 2.8, "middle", -90)
    for i, t in ((3, "Обозначение"), (4, "Наименование"), (5, "Кол.")):
        s.text(mid[i], top + 9.3, t, 3.3, "middle")
    s.text(mid[6], top + 6.5, "Приме-", 3.3, "middle"); s.text(mid[6], top + 12, "чание", 3.3, "middle")
    for i, row in enumerate(rows):
        y = top + 15 + 8 * i + 5.6
        if isinstance(row, str):
            s.text(mid[4], y, row, 3.5, "middle")
            s.line((mid[4] - text_width(row, 3.5) / 2, y + 1), (mid[4] + text_width(row, 3.5) / 2, y + 1), w=THIN)
        elif row:
            s.text(mid[0], y, row[0], 2.8, "middle"); s.text(mid[2], y, row[1], 3.3, "middle")
            s.text(xs[3] + 2, y, row[2], 3.3); s.text(xs[4] + 1.5, y, row[3], 3.3)
            s.text(mid[5], y, row[4], 3.3, "middle")
            note = row[5].split("\n")
            for k, line in enumerate(note):  # две строки примечания помещаются в одну строку таблицы
                s.text(xs[6] + 1, y + 3.4 * k - 2 * (len(note) - 1), line, 2.8 if len(note) == 1 else 2.5)
    if number > 1:
        stamp_next(s, X, "КН.01", number)
        return s
    # форма 2, 185×40 мм
    grid(s, X, bottom, [(0, 40, 185, 40, BOLD)] + [(x, 0, x, 40, BOLD) for x in (17, 40, 55, 65)]
         + [(7, 25, 7, 40, BOLD), (65, 25, 185, 25, BOLD), (0, 25, 65, 25, BOLD), (0, 30, 65, 30, BOLD)]
         + [(0, y, 65, y, THIN) for y in (5, 10, 15, 20, 35)]
         + [(135, 0, 135, 25, BOLD), (135, 20, 185, 20, BOLD), (135, 15, 185, 15, BOLD), (150, 15, 150, 25, BOLD),
            (165, 15, 165, 25, BOLD), (140, 15, 140, 20, THIN), (145, 15, 145, 20, THIN)])
    put = lambda x, y, t, size=2.5, anchor="middle": s.text(X + x, bottom - y, t, size, anchor)
    signatures(s, put, 25, ((20, "Разраб."), (15, "Пров."), (5, "Н. контр."), (0, "Утв.")))
    for x, t in ((142.5, "Лит."), (157.5, "Лист"), (175, "Листов")):
        put(x, 21.2, t)
    put(157.5, 16, "1", 3.5); put(175, 16, str(total), 3.5)
    put(125, 30, "КН.01", 5); put(100, 11, NAME, 5)
    return s


def specification():
    rows, pages = spec_rows(), []
    while rows:
        size = 32 if pages else 29
        cut = min(size, len(rows))
        while cut < len(rows) and isinstance(rows[cut], tuple) and not any(rows[cut][:3]):
            cut -= 1  # продолжение наименования не переносить на другой лист
        pages.append(rows[:cut] + [None] * (size - cut))
        rows = rows[cut:]
        while rows and rows[0] is None:
            rows = rows[1:]
    return [spec_sheet(page, i, len(pages)) for i, page in enumerate(pages, 1)]


if __name__ == "__main__":
    drawing().save("assembly.svg")
    wires().save("wiring.svg")
    mounting().save("mounting.svg")
    for number, page in enumerate(specification(), 1):
        page.save(f"specification-{number}.svg")
