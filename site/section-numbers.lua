-- Дописывает номер к ссылке на раздел, пункт, приложение, рисунок или таблицу другой страницы:
-- [разделе](parts.qmd#выбор-по-узлам) станет «разделе 8», [таблица](assembly-guide.qmd#tbl-bench) станет «таблица П2.4».
local numbers = require("numbers")

local WORDS = { "^раздел", "^пункт", "^приложени", "^рисун", "^таблиц" }

function Link(link)
  local text = pandoc.utils.stringify(link.content)
  if text:find("%s") then return nil end
  for _, word in ipairs(WORDS) do
    if text:match(word) then
      local file, id = link.target:match("^([%w%-]+%.qmd)#(.+)$")
      if not file then return nil end
      local number = numbers.page(file).ids[id] or error("Нет " .. file .. "#" .. id)
      link.content:insert(pandoc.Str("\u{a0}" .. number))
      return link
    end
  end
end
