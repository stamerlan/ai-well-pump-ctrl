"""Рисует перечень элементов к принципиальной схеме: лист А4, ГОСТ 2.701-2008 и ГОСТ 2.104-2006 (форма 2).

Запуск: python bom.py
"""
from draw import Sheet, THIN

ROWS = (
    ("G1", "Блок питания HDR-15-12, Mean Well", "1", ""),
    None,
    ("K1, K4", "Реле MY4NJ DC12V", "2", "С колодкой PYF14A"),
    ("K2, K3", "Контактор 22.32.0.012.4320, Finder", "2", ""),
    ("KT1", "Таймер DH48S-1Z DC12V, OMCH", "1", "С колодкой"),
    None,
    ("M1", "Насос вибрационный «Ручеёк»", "1", "Имеется"),
    None,
    ("QF1", "УЗО F202 A-16/0,01, ABB", "1", "2CSF202101R0160"),
    ("QF2", "Выключатель автоматический ВА 47-63, EKF", "1", "mcb4763-2-06C-pro"),
    None,
    ("SL1, SL2,", "Датчик уровня с герконом, 45 мм, M10", "3", ""),
    ("SL4", "", "", ""),
    ("SL3", "Выключатель поплавковый FS-3, UNIPUMP", "1", "Кабель 3 м"),
    None,
    ("VD1, VD2", "Диод 1N4007", "2", ""),
    None,
    ("XP1", "Вилка VX10-B-IP44, ЭРА", "1", "На кабель"),
    ("XS1", "Розетка RST16-21-44, Stekker", "1", "На кабель"),
    ("XP2, XS2", "Разъём SP17, 3 контакта", "1", "Вилка и гнездо"),
    ("XP3, XS3", "Разъём SP13, 2 контакта", "1", "Вилка и гнездо"),
    ("XP4, XS4", "Разъём SP13, 4 контакта", "1", "Вилка и гнездо"),
    ("XT1, XT2", "Клемма plc-jxb-st-1.5-3, EKF", "16", "XT1 6 шт., XT2 10 шт."),
)
CODE, NAME, KIND = "КН.01 ПЭ3", "Контроллер насоса", "Перечень элементов"
LEFT, RIGHT, TOP, BOTTOM = 20, 205, 5, 292
BOLD = 0.7


def table(s):
    """Графы 20, 110, 10 и 45 мм, шапка 15 мм, строки 8 мм."""
    xs = [LEFT, LEFT + 20, LEFT + 130, LEFT + 140, RIGHT]
    end = BOTTOM - 40
    count = int((end - TOP - 15) // 8)
    last = TOP + 15 + 8 * count
    for x in xs[1:-1]:
        s.line((x, TOP), (x, last), w=BOLD)
    s.line((LEFT, TOP + 15), (RIGHT, TOP + 15), w=BOLD)
    for i in range(1, count + 1):
        s.line((LEFT, TOP + 15 + 8 * i), (RIGHT, TOP + 15 + 8 * i), w=BOLD if i == count else THIN)
    mid = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    s.text(mid[0], TOP + 6.5, "Поз. обо-", 3.5, "middle"); s.text(mid[0], TOP + 12, "значение", 3.5, "middle")
    s.text(mid[1], TOP + 9.3, "Наименование", 3.5, "middle")
    s.text(mid[2], TOP + 9.3, "Кол.", 3.5, "middle")
    s.text(mid[3], TOP + 9.3, "Примечание", 3.5, "middle")
    for i, row in enumerate(ROWS, 1):  # первая строка пустая
        if row:
            y = TOP + 15 + 8 * i + 5.7
            s.text(xs[0] + 1, y, row[0], 3.2); s.text(xs[1] + 2, y, row[1], 3.5)
            s.text(mid[2], y, row[2], 3.5, "middle"); s.text(xs[3] + 1.5, y, row[3], 3.2)


def title_block(s):
    """Основная надпись 185×40 мм. Фамилии, подписи и даты вписывают от руки."""
    seg = lambda x1, y1, x2, y2, w=BOLD: s.line((LEFT + x1, BOTTOM - y1), (LEFT + x2, BOTTOM - y2), w=w)
    seg(0, 40, 185, 40)
    for x in (17, 40, 55, 65):
        seg(x, 0, x, 40)
    seg(7, 25, 7, 40)
    seg(65, 25, 185, 25); seg(0, 25, 65, 25); seg(0, 30, 65, 30)
    for y in (5, 10, 15, 20, 35):
        seg(0, y, 65, y, THIN)
    seg(135, 0, 135, 25); seg(135, 20, 185, 20); seg(135, 15, 185, 15)
    seg(150, 15, 150, 25); seg(165, 15, 165, 25)
    for x in (140, 145):
        seg(x, 15, x, 20, THIN)
    put = lambda x, y, t, size=2.5, anchor="middle": s.text(LEFT + x, BOTTOM - y, t, size, anchor)
    for x, t in ((3.5, "Изм."), (12, "Лист"), (28.5, "№ докум."), (47.5, "Подп."), (60, "Дата")):
        put(x, 26.2, t, 2.2)
    for y, t in ((20, "Разраб."), (15, "Пров."), (5, "Н. контр."), (0, "Утв.")):
        put(1, y + 1.3, t, 2.5, "start")
    for x, t in ((142.5, "Лит."), (157.5, "Лист"), (175, "Листов")):
        put(x, 21.2, t)
    put(175, 16, "1", 3.5)  # единственный лист не нумеруют
    put(125, 30, CODE, 5)
    put(100, 14, NAME, 5); put(100, 6, KIND, 3.5)


sheet = Sheet(0, 0, 210, 297, f"{NAME}. {KIND}")
sheet.rect(LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP, BOLD)
table(sheet)
title_block(sheet)
sheet.save("bom.svg")
