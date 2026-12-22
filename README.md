# Контроллер насоса

Самодельное устройство: само наполняет бочку водой из колодца и бережёт насос.

Описание устройства лежит в [index.qmd](index.qmd). Из этого файла собираются сайт и PDF.

| Папка | Что внутри |
|---|---|
| [schemes](schemes) | Схемы и рисунки в SVG и скрипт `draw.py`, который их рисует |
| [typst](typst) | Оформление PDF |
| [site](site) | Оформление сайта: светлая и тёмная темы |

## Как собрать на своём компьютере

Установите [Quarto](https://quarto.org). Команда `quarto preview` открывает сайт в браузере, `quarto render` собирает сайт и PDF в папку `_site`.

Чтобы добавить страницу, создайте файл `.qmd` и допишите его в меню в `_quarto.yml`.

После правки схем в `draw.py`:

```
pip install fonttools
python schemes/draw.py
```

Шрифт PDF [Liberation Serif](https://github.com/liberationfonts/liberation-fonts) лежит в `typst/fonts` и распространяется по лицензии SIL OFL 1.1. Шрифт схем [osifont](https://github.com/hikikomori82/osifont) распространяется по лицензии GNU GPL 3 с исключением для шрифтов.
