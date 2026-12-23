"""Рисует рисунки инструкции по сборке: этапы, проверка на столе, провода 220 В, концы проводов, датчики.

Запуск: python assembly_guide.py
Размеры в миллиметрах. Места деталей, короба и список проводов берутся из assembly.py.
"""
from assembly import CELL, CLIP, DUCTS, MAINS, PARTS, XT_H, View, dim_h
from draw import THIN, Sheet, decision, flow, pipe, process, water

BROWN, BLUE, GREEN = "#8a4b14", "#1f5fbf", "#3c8a2e"
GREY, LINE = "#e8e8e8", 0.35


def lines(s, x, y, rows, size=3, anchor="start", step=4.6):
    for i, t in enumerate(rows):
        s.text(x, y + step * i, t, size, anchor)


# ---------------------------------------------------------------- этапы

def stages():
    s = Sheet(0, 0, 184, 202, "Этапы сборки")
    x, side, note = 62, 142, 142
    process(s, x, 10, 76, 14, "1. Проверить на столе", "реле, таймер и датчики, 12 В")
    flow(s, (x, 17), (x, 24)); decision(s, x, 37, "Всё сработало?")
    flow(s, (x + 34, 37), (side - 27, 37)); process(s, side, 37, 54, 14, "Найти ошибку или", "заменить деталь")
    flow(s, (side, 30), (side, 10), (x + 38, 10))
    flow(s, (x, 50), (x, 59)); process(s, x, 66, 76, 14, "2. Заказать вторую очередь", "и детали для коробки")
    flow(s, (x, 73), (x, 80)); process(s, x, 87, 76, 14, "3. Собрать корпус: рейки,", "короба, отверстия, кронштейны")
    flow(s, (x, 94), (x, 101)); process(s, x, 108, 76, 14, "4. Проложить провода", "220 В, затем 12 В")
    flow(s, (x, 115), (x, 122)); process(s, x, 129, 76, 14, "5. Проверить тестером,", "вилка вынута")
    flow(s, (x, 136), (x, 143)); process(s, x, 150, 76, 14, "6. Включить без насоса,", "вместо него лампа")
    flow(s, (x, 157), (x, 164)); process(s, x, 171, 76, 14, "7. Испытать с насосом", "в ёмкости с водой")
    flow(s, (x, 178), (x, 185)); process(s, x, 192, 76, 14, "8. Установить на месте", "и настроить")
    process(s, side, 104, 62, 14, "Измерить бочку, колодец,", "заказать кабели")
    flow(s, (side, 111), (side, 118.5), (x, 118.5))
    for tx, ty, t in ((x + 38, 35, "нет"), (x + 3, 56, "да")):
        s.text(tx, ty, t, 3)
    for y, rows in ((64, ("Детали нужны только", "после проверки на столе")), (127, ("При ошибке вернуться", "к этапу 4")), (148, ("При ошибке сразу", "вынуть вилку"))):
        s.line((x + 38, y + 2), (note - 26, y + 2), w=THIN, dash="2 1")
        lines(s, note - 24, y + 0.5, rows)
    s.save("guide-stages.svg")


# ---------------------------------------------------------------- проверка на столе

def screw(s, x, y, t):
    """Зажим с номером."""
    s.path(f"M{x - 2.6} {y}a2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0z", LINE, fill="#fff")
    s.text(x, y + 1.25, t, 2.5, "middle")


def clamp(s, x, y, w, h, t, tx=0, ty=0):
    """Рычажный зажим, номер равен номеру цепи."""
    s.rect(x, y, w, h, 0.5, GREY)
    s.text(x + w / 2 + tx, y + h / 2 + 1.5 + ty, t, 3, "middle")


def sensor(s, x, y, name):
    s.rect(x - 8, y, 16, 9)
    s.text(x, y + 6.2, name, 3.5, "middle")


def bench_diode(s, x, y1, y2):
    """Диод между проводами зажимов 14 (сверху) и 13 (снизу), полоска вверху."""
    m = (y1 + y2) / 2
    s.line((x, y1), (x, y2), w=LINE); s.dot(x, y1, 0.6); s.dot(x, y2, 0.6)
    s.rect(x - 1.5, m - 2.8, 3, 5.6, LINE, "#fff"); s.rect(x - 1.5, m - 1.9, 3, 1, 0, "#000")


def bench():
    s = Sheet(0, 8, 199, 132, "Соединения для проверки на столе")
    T = s.text
    top, low = 14, 126
    # общие зажимы 1 и 0
    s.rect(28, top - 3, 154, 6, 0.5, GREY); T(105, top + 1.2, "зажим 1: +12 В", 3, "middle")
    s.rect(28, low - 3, 154, 6, 0.5, GREY); T(105, low + 1.2, "зажим 0: общий, минус", 3, "middle")
    # адаптер
    s.rect(2, 58, 22, 24); lines(s, 13, 66, ("Адаптер", "12 В, 1 А", "с вилкой"), 2.8, "middle", 5)
    s.line((13, 58), (13, top), (28, top)); s.line((13, 82), (13, low), (28, low))
    T(15, 55, "+", 3.5); T(15, 87.5, "–", 3.5)
    # колодец и K1
    x = 38
    s.line((x, top + 3), (x, 25)); sensor(s, x, 25, "SL1"); s.line((x, 34), (x, 42))
    clamp(s, x - 6, 42, 12, 6, "2"); s.line((x, 48), (x, 56)); sensor(s, x, 56, "SL2"); s.line((x, 65), (x, 72))
    clamp(s, x - 6, 72, 12, 22, "3")
    s.rect(60, 38, 22, 70); T(71, 70, "K1", 4, "middle")
    s.line((x + 6, 45), (60, 45)); s.line((x + 6, 76), (60, 76)); s.line((x + 6, 90), (60, 90))
    s.line((60, 102), (48, 102), (48, low - 3))
    bench_diode(s, 54, 90, 102); T(45.5, 100.5, "VD1", 2.8, "end")
    for y, t in ((45, "9"), (76, "5"), (90, "14"), (102, "13")):
        screw(s, 60, y, t)
    # SL3 и таймер
    s.line((111, top + 3), (111, 25)); sensor(s, 111, 25, "SL3"); s.line((111, 34), (111, 42))
    T(113, 22.5, "чёрный", 2.5); T(113, 38.8, "голубой", 2.5)
    clamp(s, 100, 42, 22, 6, "4")
    s.line((100, 45), (82, 45)); s.line((114, 48), (114, 58))
    s.rect(100, 58, 24, 50); T(112, 80, "KT1", 4, "middle")
    s.line((82, 74), (100, 74)); s.line((112, 108), (112, low - 3))
    s.line((124, 90), (148, 90)); s.line((124, 64), (148, 64)); s.line((124, 77), (148, 77))
    screw(s, 82, 45, "10"); screw(s, 82, 74, "6"); screw(s, 100, 74, "8"); screw(s, 114, 58, "7"); screw(s, 112, 108, "2")
    for y, t in ((64, "4"), (77, "1"), (90, "5")):
        screw(s, 124, y, t)
    # K4
    s.rect(148, 52, 20, 56); T(159, 82, "K4", 4, "middle")
    for a, b in ((64, 57), (77, 70)):  # перемычки 9–10 и 1–2
        s.line((148, a), (142, a), (142, b), (148, b)); s.dot(142, a, 0.6)
    s.line((148, 102), (134, 102), (134, low - 3)); bench_diode(s, 141, 90, 102)
    T(131.5, 100.5, "VD2", 2.8, "end")
    for y, t in ((57, "10"), (64, "9"), (70, "2"), (77, "1"), (90, "14"), (102, "13")):
        screw(s, 148, y, t)
    # аварийное реле: запасное вместо K3
    s.line((178, top + 3), (178, 25)); sensor(s, 178, 25, "SL4"); s.line((178, 34), (178, 74))
    s.rect(172, 74, 20, 34); T(184, 90, "вместо", 2.8, "middle"); T(184, 95.5, "K3", 4, "middle")
    s.line((178, 108), (178, low - 3))
    s.line((178, 68), (196, 68), (196, 113), (178, 113), w=LINE); s.dot(178, 68, 0.6); s.dot(178, 113, 0.6)
    s.rect(194.5, 86, 3, 5.6, LINE, "#fff"); s.rect(194.5, 87, 3, 1, 0, "#000")
    screw(s, 178, 74, "14"); screw(s, 178, 108, "13")
    T(195, 65.5, "диод", 2.8, "end")
    T(28, 137, "Расположение зажимов на рисунке условное, номера смотреть на колодке.", 3)
    s.save("guide-bench.svg")


# ---------------------------------------------------------------- провода 220 В

def pin(name):
    """Зажим: x, y в координатах панели и сторона (−1 сверху, 1 снизу)."""
    ref, n = name.split(":")
    x, w, h, axis = PARTS[ref]
    n = int(n)
    if ref == "XT1":
        return x + CLIP + CELL * (n - 0.5), axis - XT_H / 2 + 5, -1
    if ref == "G1":
        return x + w * (0.25 if n == 3 else 0.75), axis + h / 2 - 5.5, 1
    d = 8 if ref.startswith("QF") else 5.5
    side = -1 if n in (1, 3) else 1
    return x + w * (0.25 if n in (1, 2) else 0.75), axis + side * (h / 2 - d), side


def mains():
    k = 0.85
    s = Sheet(0, 5, 184, 150, "Провода 220 В на панели")
    v = View(s, 1, 6 - 150 * k, k)
    for x, y, w, h, t, _ in DUCTS[3:]:
        v.box(x, y, w, h, THIN, "#f2f2f2")
    v.box(29, 214.5, 184, 35, THIN)
    for ref in ("XT1", "QF1", "QF2", "K2", "K3", "G1"):
        x, w, h, axis = PARTS[ref]
        if ref == "XT1":
            for u in (x, x + w - CLIP):
                v.box(u, axis - 22, CLIP, 44, THIN)
            for i in range(6):
                v.box(x + CLIP + CELL * i, axis - h / 2, CELL, h, THIN)
                v.label(x + CLIP + CELL * (i + 0.5), axis - h / 2 + 13, str(i + 1), 2.5)
            v.box(x + CLIP + 2, axis - 6, 6 * CELL - 4, 12, 0, "#fff")
        else:
            v.box(x, axis - h / 2, w, h, LINE)
        v.label(x + w / 2, axis, ref, 3.5 if ref != "G1" else 3)
    # дорожки: в верхнем коробе, в левом, в нижнем
    order = (11, 12, 3, 4, 5, 6, 9, 10, 7, 8)
    top = {1: 175, 2: 172.8}
    top.update({n: 170.6 - 1.9 * i for i, n in enumerate(order)})
    left = {n: 25 - 2.2 * i for i, n in enumerate(order)}
    low = {n: 289 + 2.2 * i for i, n in enumerate(order)}
    shift = {(5, "K2:1"): -1.5, (7, "K2:1"): 1.5, (6, "K2:3"): -1.5, (8, "K2:3"): 1.5}
    ends = []
    for n, (net, a, b, colour) in enumerate(MAINS, 1):
        stroke, dash = (GREEN, "3 1 1 1") if net == "PE" else (BROWN, None) if net[0] == "L" else (BLUE, "2.2 1")
        (xa, ya, sa), (xb, yb, sb) = pin(a), pin(b)
        xa += shift.get((n, a), 0); xb += shift.get((n, b), 0)
        if net == "PE":
            pts = [(xa, ya), (xa, ya - 13), (xb, yb - 13), (xb, yb)]
        elif n in (1, 2):
            pts = [(xa, ya), (xa, top[n]), (xb, top[n]), (xb, yb)]
        else:
            if sa < 0:  # начать с нижнего зажима
                (xa, ya), (xb, yb) = (xb, yb), (xa, ya)
            pts = [(xa, ya), (xa, low[n]), (left[n], low[n]), (left[n], top[n]), (xb, top[n]), (xb, yb)]
        s.path("M" + "L".join("%.2f %.2f" % v.at(*p) for p in pts), 0.55, dash, stroke=stroke)
        for (x, y), side in ((pts[0], pts[1][1] - pts[0][1]), (pts[-1], pts[-2][1] - pts[-1][1])):
            px, py = v.at(x, y)
            s.dot(px, py, 0.9)
            ends.append((n, x, y, 1 if side > 0 else -1))
    # номера проводов
    for n, x, y, side in ends:
        ty = 283 if side > 0 else {1: 185.2, 11: 185.2, 2: 188.9, 12: 188.9, 13: 192}[n] if x < 70 else 181.5
        px, py = v.at(x, ty)
        w = 2.2 * len(str(n)) + 0.8
        s.rect(px - w / 2, py - 1.7, w, 3.4, 0, "#fff"); s.text(px, py + 1.25, str(n), 2.5, "middle")
    # кабели вилки и розетки
    x0 = PARTS["XT1"][0] + CLIP
    yb = 232 + XT_H / 2 - 5
    for i in range(6):
        v.line((x0 + CELL * (i + 0.5), yb), (x0 + CELL * (i + 0.5), 276), w=0.55)
        s.dot(*v.at(x0 + CELL * (i + 0.5), yb), 0.9)
    for i, t in ((0, "XP1"), (3, "XS1")):
        px, py = v.at(x0 + CELL * (i + 1.5), 281.5)
        s.line(v.at(x0 + CELL * (i + 0.3), 276), v.at(x0 + CELL * (i + 2.7), 276), w=0.55)
        s.text(px, py, t, 2.8, "middle")
    y = 151
    for x, colour, dash, t in ((4, BROWN, None, "коричневый"), (48, BLUE, "2.2 1", "синий"), (82, GREEN, "3 1 1 1", "жёлто-зелёный")):
        s.path(f"M{x} {y}h12", 0.7, dash, stroke=colour); s.text(x + 14, y + 1.2, t, 3)
    s.text(127, y + 1.2, "1–13: номера на листе 2", 3)
    s.save("guide-mains.svg")


# ---------------------------------------------------------------- конец провода

def wire_end():
    s = Sheet(0, 8, 184, 53, "Подготовка конца провода")
    titles = (("1. Надеть метку,", "снять изоляцию"), ("2. Надеть наконечник,", "жилы у края гильзы"), ("3. Обжать", "и потянуть рукой"), ("4. Вставить до упора,", "затянуть, потянуть"))
    y = 28
    for i, t in enumerate(titles):
        x = 4 + 46 * i
        lines(s, x + 20, 52, t, 3, "middle", 5)
        s.path(f"M{x} {y - 3}h18v6h-18", LINE, fill="#fff")                       # изоляция
        s.path(f"M{x} {y - 3}q-1.5 1.5 0 3t0 3", THIN)
        s.rect(x + 4, y - 4, 8, 8, LINE, GREY); s.text(x + 8, y + 1.3, "L1", 2.8, "middle")
        if i == 0:
            for d in (-1.8, -0.6, 0.6, 1.8):
                s.line((x + 18, y + d), (x + 34, y + d), w=LINE)
            dim_h(s, x + 18, x + 34, y + 12, "≈10", y + 3)
            s.line((x + 8, y - 4), (x + 12, y - 11), (x + 23, y - 11), w=THIN); s.text(x + 13, y - 12, "метка", 2.8)
        else:
            s.path(f"M{x + 15} {y - 4.5}h7l3 2.3h12v4.4h-12l-3 2.3h-7z", LINE, fill="#ddd")
            if i == 1:
                for d in (-1.2, 0, 1.2):
                    s.line((x + 25, y + d), (x + 37, y + d), w=THIN, dash="1.2 0.8")
                dim_h(s, x + 25, x + 37, y + 12, "8", y + 2.2)
            else:
                for u in (27, 29.5, 32, 34.5):
                    s.line((x + u, y - 2.2), (x + u, y + 2.2), w=LINE)
            if i == 3:
                s.path(f"M{x + 25} {y - 13}h15v26h-15v-9.6h12.5v-6.8h-12.5z", 0.5, fill="#fff")
                s.path(f"M{x + 15} {y - 4.5}h7l3 2.3h12v4.4h-12l-3 2.3h-7z", LINE, fill="#ddd")
                s.rect(x + 29, y - 17, 5, 14.6, LINE, "#fff"); s.line((x + 30, y - 15), (x + 33, y - 15), w=LINE)
    s.save("guide-wire-end.svg")


# ---------------------------------------------------------------- датчики

def level_sensor(s, x, y):
    """Датчик на планке: x ось, y середина поплавка."""
    s.rect(x - 1, y - 7, 2, 14, LINE, "#fff")
    s.rect(x - 4, y - 3, 8, 6, LINE, "#ddd")
    s.rect(x - 2.5, y - 9, 5, 2, LINE, "#fff")


def sensors():
    s = Sheet(0, 0, 186, 128, "Крепление датчиков")
    T = s.text
    T(44, 6, "Колодец", 4, "middle"); T(138, 6, "Бочка", 4, "middle")
    # защитная труба и насос
    for x in (22, 62):
        s.line((x, 46), (x, 126), w=0.8)
    s.line((14, 13), (70, 13), w=1.2)  # перекладина
    pipe(s, (52, 100), (52, 10)); s.line((46, 100), (46, 13), w=LINE)
    s.path("M41 100h16v22h-16z", 0.5, fill="#ddd"); T(49, 112.5, "Насос", 3, "middle")
    s.rect(28, 30, 2.4, 66, LINE, GREY)  # планка
    s.line((29, 30), (29, 13), w=LINE)
    for y, name in ((60, "SL2"), (86, "SL1")):
        level_sensor(s, 34, y); s.line((30.4, y - 8), (31.5, y - 8), w=0.8)
    s.path("M34 77V74H40V24", LINE, dash="3 1.5"); s.path("M34 51V48H40", LINE, dash="3 1.5")
    s.rect(38.6, 30, 2.8, 10, LINE, "#000")
    water(s, 22, 62, 57)
    s.line((22, 83), (29, 83), w=THIN, dash="2 1"); s.line((30, 83), (62, 83), w=THIN, dash="2 1")
    s.line((39, 57), (68, 57), w=THIN)
    s.line((62, 83), (68, 83), w=THIN)
    s.line((66, 57), (66, 83), w=THIN); s.arrow(66, 57, -90, 2.2); s.arrow(66, 83, 90, 2.2)
    T(68, 69, "10–15 см", 2.8); T(68, 73.5, "или по месту", 2.8)
    s.line((39, 35), (10, 26), (1, 26), w=THIN); T(1, 25, "стык", 2.8)
    s.line((29, 45), (12, 40), (1, 40), w=THIN); T(1, 39, "планка", 2.8)
    s.line((22, 118), (12, 112), (1, 112), w=THIN); T(1, 111, "труба", 2.8)
    s.line((46, 22), (66, 20), (74, 20), w=THIN); T(66, 19, "трос", 2.8)
    s.line((52, 34), (66, 31), (75, 31), w=THIN); T(66, 30, "шланг", 2.8)
    T(68, 96, "SL1 выше", 2.8); T(68, 100.5, "верха насоса", 2.8)
    s.line((57, 100), (66, 100), w=THIN)
    for y, name in ((60, "SL2"), (86, "SL1")):
        s.line((31, y + 1.5), (14, y + 5), (1, y + 5), w=THIN); T(1, y + 4, name, 3)
    # бочка
    L, R, B = 112, 164, 124
    s.line((L, 28), (L, B), (R, B), (R, 28), w=0.8)
    s.rect(106, 23, 64, 4, LINE, GREY)
    y90, y75, y60, y4 = 52, 67, 82, 40
    for y, t in ((y60, "60 %"), (y90, "90 %")):
        s.line((L, y), (R, y), w=THIN, dash="2 1"); T(R + 2, y + 1.2, t, 3)
    s.line((L, y4), (R, y4), w=THIN, dash="2 1"); lines(s, R + 2, y4 + 1.2, ("авария",), 3)
    T(R + 2, y75 + 1.2, "75 %", 3); s.line((130, y75), (R, y75), w=THIN, dash="0.8 1")
    # SL3 на кабеле
    s.rect(126.6, 27, 2.4, 60, LINE, GREY)
    s.path("M130.5 23V67", 0.8)
    s.rect(128, y75 - 3, 5, 6, 0.5, "#000")
    s.path("M130.5 67L141 79", 0.8)
    s.path("M140 80.4L142.6 78.2L147.5 80.2L151.6 85L147 89L142.8 84.2z", 0.5, fill="#ddd")
    T(150, 93, "SL3", 3, "start")
    s.line((130.5, y75), (117, 74), (108, 74), w=THIN); T(98, 73, "груз", 2.8)
    s.line((108, 74), (98, 74), w=THIN)
    s.line((133, 65.5), (137, 62.2), w=THIN); s.line((143, 77), (147, 73.7), w=THIN)
    s.line((136, 63), (146, 74.5), w=THIN); s.arrow(136, 63, -131, 2.2); s.arrow(146, 74.5, 49, 2.2)
    T(144.5, 70.5, "10–15 см", 2.8)
    # SL4 на жёсткой планке
    s.rect(155.6, 27, 2.4, 14, LINE, GREY)
    level_sensor(s, 153, y4); T(147.5, y4 - 2, "SL4", 3, "end")
    # шланг сверху
    pipe(s, (119, 12), (119, 34)); s.arrow(119, 41, 90, 4)
    s.line((119, 17), (108, 14), (97, 14), w=THIN); T(97, 13, "шланг", 2.8)
    s.line((108, 25), (106, 35), (94, 35), w=THIN); T(94, 34, "планка", 2.8)
    s.save("guide-sensors.svg")


if __name__ == "__main__":
    stages()
    bench()
    mains()
    wire_end()
    sensors()
