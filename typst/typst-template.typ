// Оформление PDF по ГОСТ 2.105-95:
// Liberation Serif 14 (размеры букв как у Times New Roman, файлы в fonts), номер страницы внизу справа, рисунки и таблицы нумеруются по разделам.
// Разделы 101, 102 и дальше это приложения: «Приложение 2», «П2.1».
#let number(..n) = {
  let (first, ..rest) = n.pos()
  let head = if first <= 100 { str(first) } else if rest.len() == 0 { "Приложение " + str(first - 100) } else { "П" + str(first - 100) }
  (head, ..rest.map(str)).join(".")
}

#let gost(title: none, doc) = {
  set page(
    paper: "a4",
    margin: (left: 30mm, right: 15mm, top: 20mm, bottom: 25mm),
    numbering: "1",
    number-align: right + bottom,
  )
  set text(font: "Liberation Serif", size: 14pt, lang: "ru")
  set par(justify: true, first-line-indent: (amount: 12.5mm, all: true), leading: 0.6em, spacing: 0.6em)

  set heading(numbering: number)
  show heading: it => {
    set text(size: 14pt, weight: "bold", hyphenate: false)
    set par(justify: false)
    if it.level == 1 and counter(heading).get().first() > 100 {
      // приложение начинается с новой страницы, его номер и заголовок стоят по центру
      pagebreak(weak: true)
      block(below: 5mm, sticky: true, width: 100%, align(center)[
        #set par(first-line-indent: 0mm)
        #counter(heading).display(it.numbering) \ #v(1mm) #upper(it.body)
      ])
    } else {
      let body = if it.level == 1 { upper(it.body) } else { it.body }
      block(above: if it.level == 1 { 9mm } else { 7mm }, below: 5mm, sticky: true,
        pad(left: 12.5mm, [#counter(heading).display(it.numbering) #body]))
    }
  }
  // нумерация рисунков и таблиц внутри раздела: 5.1, 5.2
  let by-section(n) = context number(counter(heading).get().first(), n)
  set figure(numbering: by-section)
  show heading.where(level: 1): it => {
    for kind in ("quarto-float-fig", "quarto-float-tbl") { counter(figure.where(kind: kind)).update(0) }
    it
  }

  // у ссылки номер раздела берётся по месту рисунка, таблицы или формулы, а не по месту ссылки
  show ref: it => {
    let el = it.element
    if el == none or el.func() not in (figure, math.equation) { return it }
    let loc = el.location()
    let count = if el.func() == figure { el.counter } else { counter(math.equation) }
    let number = number(counter(heading).at(loc).first(), count.at(loc).first())
    let empty = it.supplement in (auto, none, [])
    link(loc, if empty { number } else [#it.supplement~#number])
  }
  // формула по центру, номер справа: (12.1)
  show math.equation.where(block: true): it => context {
    let mark = [(#number(counter(heading).get().first(), counter(math.equation).get().first()))]
    block(width: 100%, above: 4mm, below: 4mm, grid(columns: (1fr, auto, 1fr), align: (left, center, right + horizon), [], math.equation(math.display(it.body)), mark))
  }
  show heading.where(level: 1): it => { counter(math.equation).update(0); it }

  set list(marker: [–], indent: 12.5mm)
  set table(stroke: 0.5pt, inset: (x: 2mm, y: 1.5mm))
  show table: set par(first-line-indent: 0mm, justify: false)
  show table: set text(size: 12pt, hyphenate: false)
  set table.cell(breakable: false)
  show table.cell.where(y: 1): set align(center)
  set figure.caption(separator: [ — ])
  show figure.caption: set par(first-line-indent: 0mm, justify: false)
  show figure.where(kind: "quarto-float-fig"): set block(above: 6mm, below: 6mm)
  show figure.where(kind: "quarto-float-tbl"): set figure.caption(position: top)
  // Подпись таблицы стоит первой строкой её шапки. Шапка повторяется на каждой странице,
  // и на следующих страницах вместо подписи появляется «Таблица 5.3 (продолжение)».
  show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
  show figure.where(kind: "quarto-float-tbl"): it => context {
    let current = it.counter.display(it.numbering)
    let mark = label("table-start-" + str(it.counter.get().first()) + "-" + str(counter(heading).get().first()))
    let title = context {
      let start = query(mark)
      if start.len() == 0 or here().page() == start.first().location().page() { it.caption } else [Таблица #current (продолжение)]
    }
    show table: t => {
      let (header, ..rows) = t.children
      let first = header.children.first()
      if first.at("colspan", default: 1) == t.columns.len() { return t }
      let i = rows.position(c => c.func() == table.cell)
      let (body, ..args) = rows.at(i).fields()
      rows.at(i) = table.cell(..args, body + [#metadata(none)#mark])
      table(
        columns: t.columns, align: t.align,
        table.header(
          table.cell(colspan: t.columns.len(), align: left, stroke: none, inset: (x: 0mm, top: 0mm, bottom: 2mm), text(size: 14pt, title)),
          ..header.children,
        ),
        ..rows,
      )
    }
    block(above: 6mm, below: 7mm, width: 100%, breakable: true, it.body)
  }

  align(center, text(size: 16pt, weight: "bold", upper(title)))
  v(4mm)
  align(center, text(weight: "bold")[СОДЕРЖАНИЕ])
  v(2mm)
  outline(title: none, depth: 2, indent: 6mm)
  pagebreak()
  doc
}

// Чертёж на отдельном листе: размер листа берётся из SVG, рамка и основная надпись в нём уже есть.
#let sheet(path, heading) = page(width: auto, height: auto, margin: 0mm, numbering: none)[
  #set par(first-line-indent: 0mm, spacing: 0mm)
  #place(hide(heading))
  #image(path)
]
