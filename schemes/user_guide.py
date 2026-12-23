"""Рисует рисунки инструкции по эксплуатации.

Запуск: pip install fonttools && python user_guide.py
Коробка строится по расстановке деталей из assembly.py.
"""
from assembly import BOX_H, BOX_W, CELL, CLIP, DUCTS, GLANDS, PANEL_H, PANEL_W, PANEL_X, PANEL_Y, PARTS, SOCKETS, View
from draw import THIN, Sheet, decision, flow, label, process, terminator

GREY, LIGHT, DARK, LAMP = "#ddd", "#f4f4f4", "#777", "#2f9e44"


def note(s, x, y, x2, y2, *lines, left=False):
    """Выноска: точка на детали, полка и надпись у её конца."""
    s.dot(x, y, 0.5)
    s.line((x, y), (x2, y2), w=THIN)
    for i, t in enumerate(lines):
        s.text(x2 + (-1 if left else 1), y2 + 1 + 4.6 * i, t, 3, "end" if left else "start")


def box():
    """Коробка с открытой дверцей: что видно и что можно трогать."""
    s = Sheet(0, 0, 186, 168, "Коробка с открытой дверцей")
    b = View(s, 36, 4, 0.36)
    b.box(0, 0, BOX_W, BOX_H, 0.5); b.box(5, 5, BOX_W - 10, BOX_H - 10, THIN)
    p = View(s, *b.at(PANEL_X, PANEL_Y), 0.36)
    p.box(0, 0, PANEL_W, PANEL_H, THIN)
    for x, y, w, h, *_ in DUCTS:
        p.box(x, y, w, h, THIN, LIGHT)
    for ref, (x, w, h, axis) in PARTS.items():
        top = axis - h / 2
        if ref.startswith("XT"):
            count = 6 if ref == "XT1" else 10
            for i in range(count):
                p.box(x + CLIP + CELL * i, top, CELL, h, 0.15)
            continue
        if ref == "KT1":
            p.box(x + 4, top, 40, h, THIN)
            p.box(x, axis - 24, 48, 48, 0.35, GREY)
            p.box(x + 4, axis - 20, 40, 16, THIN, "#333"); p.box(x + 6, axis + 1, 36, 9, THIN)
            p.label(x + 24, axis + 16.5, ref, 2.5)
            continue
        p.box(x, top, w, h, 0.35)
        if ref.startswith("QF"):
            p.box(x, axis - 22, w, 45, THIN, LIGHT)
            p.box(x + 5, axis + 2, w - 10, 13, THIN, DARK)
            p.label(x + w / 2, axis - 31 if ref == "QF1" else axis - 10, ref, 2.5)
            if ref == "QF1":
                p.ring(x + 9, axis - 11, 4, 0.35, "#fff")
        elif ref in ("K2", "K3"):
            p.box(x, axis - 22, w, 45, THIN, LIGHT); p.box(x + 5.5, axis - 1, 6.5, 6.5, 0.1, LAMP)
            p.label(x + w / 2, axis + 14, ref, 2.5)
        elif ref == "G1":
            p.box(x, axis - 22, w, 45, THIN, LIGHT); p.label(x + w / 2, axis + 14, ref, 2.5)
            p.box(x + 5.5, axis - 1, 6.5, 6.5, 0.1, LAMP)
        else:
            p.box(x + 4, axis - 16, w - 8, 32, THIN, LIGHT); p.label(x + w / 2, axis, ref, 2.5)
    for x, d, _ in GLANDS:
        b.box(x - 12, BOX_H, 24, 11); b.box(x - 4, BOX_H + 11, 8, 14, THIN)
    for x, d, _ in SOCKETS:
        b.box(x - 10, BOX_H, 20, 5); b.box(x - 8, BOX_H + 5, 16, 14, THIN, LIGHT); b.box(x - 3.5, BOX_H + 19, 7, 6, THIN)
    at = lambda ref, u, v: p.at(PARTS[ref][0] + u, PARTS[ref][3] + v)
    # слева
    note(s, *at("K1", 12, -30), 32, 24, "Реле K1 и K4", left=True)
    note(s, *at("QF1", 9, -11), 32, 86, "УЗО QF1:", "кнопка «Тест»,", "рычаг", left=True)
    x, y = at("QF1", 9, 8); s.dot(x, y, 0.5); s.line((x, y), (32, 86), w=THIN)
    note(s, *at("QF2", 12, 8), 32, 118, "Рычаг", "автомата QF2", left=True)
    # справа
    note(s, *at("KT1", 30, -12), 147, 24, "Табло таймера KT1")
    note(s, *at("KT1", 38, 5), 147, 36, "Переключатели", "времени")
    note(s, *at("K2", 9, 2), 147, 50, "Лампа K2:", "команда насосу")
    note(s, *at("K3", 9, 2), 147, 76, "Лампа K3:", "аварийный", "поплавок не поднят")
    note(s, *at("G1", 9, 2), 147, 116, "Лампа G1:", "есть 12 В")
    for (x, _, _), t in zip(GLANDS + SOCKETS, ("вилка", "насос", "колодец", "SL3", "SL4")):
        b.label(x, BOX_H + 32, t, 2.8)
    for (x, _, _), t in zip(GLANDS + SOCKETS, ("XP1", "XS1", "XP2", "XP3", "XP4")):
        b.label(x, BOX_H + 43, t, 2.8)
    s.save("use-box.svg")


def dials():
    """Переключатели таймера: рабочее время и время для проверки."""
    s = Sheet(0, 0, 186, 52, "Как выставить время на таймере")
    for x0, code, name in ((22, "30M00", "30 минут, работа"), (112, "02M00", "2 минуты, проверка")):
        s.rect(x0, 4, 52, 36, 0.5, GREY)
        s.rect(x0 + 3, 7, 46, 12, THIN, "#333")
        s.text(x0 + 26, 15.2, "табло", 3, "middle"); s.items[-1] = s.items[-1].replace('fill="#000"', 'fill="#fff"')
        for i, t in enumerate(code):
            x = x0 + 4.5 + 9 * i
            s.rect(x, 24.5, 7, 9, 0.35, "#fff"); s.text(x + 3.5, 31.3, t, 4.5, "middle")
            for y, sign in ((23, -1), (35, 1)):
                s.path(f"M{x + 2} {y}h3l-1.5 {1.4 * sign}z", 0.1, fill="#000")
        s.text(x0 + 26, 47, name, 3.5, "middle")
    s.save("use-timer.svg")


def fault_tree():
    """Поиск причины по лампам, символы по ГОСТ 19.701-90."""
    s = Sheet(0, 0, 186, 202, "Насос не качает: поиск причины по лампам")
    x, r = 44, 140
    terminator(s, x, 9, 56, "Насос не качает воду")
    ys = [31, 64, 97, 130]
    asks = (("Лампа G1", "горит?"), ("Лампа K3", "горит?"), ("Табло таймера", "светится?"), ("Лампа K2", "горит?"))
    no = (("Нет питания:", "строка 1"), ("Сработала защита", "от перелива: строка 2"),
          ("Бочка полная, это норма.", "Если она не полная: строка 3"), None)
    flow(s, (x, 14), (x, ys[0] - 13))
    for i, y in enumerate(ys):
        decision(s, x, y, *asks[i])
        if no[i]:
            flow(s, (x + 34, y), (r - 33, y)); process(s, r, y, 66, 15, *no[i])
            s.text(x + 32, y - 1.5, "нет", 3); s.text(x + 3, y + 17, "да", 3)
            flow(s, (x, y + 13), (x, ys[i + 1] - 13))
    # K2 не горит: вышло время или насос ждёт воду
    y = ys[3]
    flow(s, (x + 34, y), (r - 34, y)); s.text(x + 37, y - 1.5, "нет", 3)
    decision(s, r, y, "Отсчёт дошёл", "до конца?")
    s.text(x + 3, y + 17, "да", 3); s.text(r + 3, y + 17, "да", 3); s.text(r + 35, y - 1.5, "нет", 3)
    flow(s, (x, y + 13), (x, 152)); process(s, x, 159.5, 60, 15, "Вода не доходит", "до бочки: строка 6")
    flow(s, (r, y + 13), (r, 152)); process(s, r, 159.5, 60, 15, "Вышло время:", "строка 5")
    flow(s, (r + 34, y), (180, y), (180, 173), (r, 173), (r, 179))
    process(s, r, 189, 84, 20, "Цифры стоят: насос ждёт воду,", "это норма. Если вода есть: строка 4.", "Цифры меняются: строка 15")
    s.save("use-fault-tree.svg")


def plug(s, x, y, name, what, contacts, pairs):
    """Вилка кабеля со стороны штырей; pairs: пары контактов и датчик."""
    R = 15
    s.path(f"M{x - R} {y}a{R} {R} 0 1 0 {2 * R} 0a{R} {R} 0 1 0 {-2 * R} 0z", 0.5, fill=LIGHT)
    s.rect(x - 1.5, y - R, 3, 2.5, 0.35, "#fff")  # ключ
    at = {n: (x + a, y + b) for n, a, b in contacts}
    used = {n for pair in pairs for n in pair[:2]}
    for n, (a, b) in at.items():
        s.path(f"M{a - 1.7:.2f} {b:.2f}a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0 -3.4 0z", 0.35, fill="#000" if n in used else "#fff")
        side = 1 if a >= x else -1
        s.text(a + side * 3, b + 1.4, n, 3.5, "start" if side > 0 else "end")
    s.text(x, y - R - 8, name, 3.5, "middle"); s.text(x, y - R - 3, what, 3, "middle")
    for i, (p, q, ref) in enumerate(pairs):
        s.text(x, y + R + 7 + 6 * i, f"{p} и {q}: датчик {ref}", 3.5, "middle")


def probes():
    s = Sheet(0, 0, 186, 66, "Контакты датчиков на вилках кабелей")
    plug(s, 32, 31, "XP2", "колодец", (("1", -5, -4), ("3", 5, -4), ("2", 0, 6)), (("1", "2", "SL1"), ("2", "3", "SL2")))
    plug(s, 93, 31, "XP3", "бочка, рабочий поплавок", (("1", 5, 0), ("2", -5, 0)), (("1", "2", "SL3"),))
    plug(s, 154, 31, "XP4", "бочка, аварийный поплавок", (("1", 5, -5.5), ("2", -5, -5.5), ("3", -5, 5.5), ("4", 5, 5.5)), (("1", "3", "SL4"),))
    s.save("use-probes.svg")


if __name__ == "__main__":
    for draw in (box, dials, fault_tree, probes):
        draw()
