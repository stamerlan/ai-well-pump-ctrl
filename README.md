# Контроллер насоса

Самодельное устройство: само наполняет бочку водой из колодца и бережёт насос.

Каждый файл становится страницей сайта, нумерация разделов сквозная:

- [index.qmd](index.qmd): описание устройства, разделы 1–4;
- [evaluation.qmd](evaluation.qmd): оценка конструкции и требования безопасности, разделы 5 и 6;
- [measurements.qmd](measurements.qmd): измерения на месте, раздел 7;
- [parts.qmd](parts.qmd): выбор деталей, раздел 8;
- [calculations.qmd](calculations.qmd): проверочные расчёты, раздел 9;
- [schematic.qmd](schematic.qmd): принципиальная схема и перечень элементов, раздел 10;
- [assembly.qmd](assembly.qmd): сборочный чертёж, таблица проводов и спецификация, раздел 11;
- [order-list.qmd](order-list.qmd): перечень для заказа, приложение 1;
- [assembly-guide.qmd](assembly-guide.qmd): инструкция по сборке и испытания, приложение 2;
- [user-guide.qmd](user-guide.qmd): инструкция по эксплуатации, приложение 3;
- [datasheets.qmd](datasheets.qmd): даташиты, приложение 4.

Все страницы вместе собирает в один PDF файл [well-pump-controller.qmd](well-pump-controller.qmd).

| Папка | Что внутри |
|---|---|
| [schemes](schemes) | Схемы и рисунки в SVG и скрипты, которые их рисуют: `draw.py` схемы, `parts.py` детали, `bom.py` перечень элементов, `assembly.py` сборочный чертёж, таблица проводов и спецификация, `assembly_guide.py` и `user_guide.py` рисунки инструкций. В [schemes/kicad](schemes/kicad) исходник принципиальной схемы для KiCad 10, перед открытием установите оттуда шрифт `osifontRu.ttf` |
| [datasheets](datasheets) | Даташиты в PDF, имя файла совпадает с маркировкой детали. Права на них у изготовителей, источники указаны в приложении 4 |
| [typst](typst) | Оформление PDF |
| [site](site) | Оформление сайта: светлая и тёмная темы |

## Как собрать на своём компьютере

Установите [Quarto](https://quarto.org). Команда `quarto preview` открывает сайт в браузере, `quarto render` собирает сайт и PDF в папку `_site`.

Чтобы добавить страницу, создайте файл `.qmd`, допишите его в меню в `_quarto.yml` и одной строкой в `well-pump-controller.qmd`. В поле `number-offset` укажите, сколько разделов стоит перед страницей. У приложений отсчёт идёт от 100: у приложения 1 стоит 100, у приложения 2 стоит 101. Номера в ссылках вида `[разделе](parts.qmd#выбор-по-узлам)`, `[приложении](user-guide.qmd#инструкция-по-эксплуатации)` и `[таблица](assembly-guide.qmd#tbl-bench)` допишутся сами. Содержание на сайте и в PDF соберётся само.

После правки рисунков запустите нужный скрипт:

```
pip install fonttools
python schemes/draw.py
```

После правки принципиальной схемы в KiCad выведите её в SVG без фона, чёрно-белой, и сохраните как `schemes/schematic.svg`.

Шрифт PDF [Liberation Serif](https://github.com/liberationfonts/liberation-fonts) лежит в `typst/fonts` и распространяется по лицензии SIL OFL 1.1. Шрифт схем [osifont](https://github.com/hikikomori82/osifont) распространяется по лицензии GNU GPL 3 с исключением для шрифтов. `osifontRu.ttf` это тот же шрифт, в него добавлены буквы э и ё.
