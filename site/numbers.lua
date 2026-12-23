-- Номера разделов, рисунков и таблиц на всех страницах.
-- Поле number-offset говорит, сколько разделов стоит перед страницей.
-- У приложений оно больше 99: 100 у приложения 1, 101 у приложения 2 и так далее.

local M = {}
local APPENDIX = 100
local cache = {}

-- 11 станет «11», 102 станет «Приложение 2», 102 и 3 станет «П2.3»
function M.format(first, ...)
  local rest = {...}
  local head = tostring(first)
  if first > APPENDIX then head = (#rest > 0 and "П" or "Приложение ") .. (first - APPENDIX) end
  return table.concat({ head, table.unpack(rest) }, ".")
end

function M.is_appendix(first) return first > APPENDIX end

-- Номер в заголовке раздела: «11» или «Приложение 2.»
function M.title(first) return M.format(first) .. (first > APPENDIX and "." or "") end

-- Разделы и номера всего, на что можно сослаться на странице.
function M.page(file)
  if cache[file] then return cache[file] end
  local input = assert(io.open(pandoc.path.join({ quarto.project.directory or ".", file }), "r"))
  local text = input:read("a"):gsub("\r\n", "\n")
  input:close()
  local doc = pandoc.read(text, "markdown")
  local offset = doc.meta["number-offset"]
  local first = offset and tonumber(pandoc.utils.stringify(offset)) or 0
  local second, count = 0, { fig = 0, tbl = 0 }
  local page = { sections = pandoc.List(), ids = {} }
  cache[file] = page

  local function float(id)
    local kind = id:match("^(%a+)%-")
    if not count[kind] then return end
    count[kind] = count[kind] + 1
    page.ids[id] = M.format(first, count[kind])
  end
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level <= 2 then
      if block.level == 1 then
        first, second, count = first + 1, 0, { fig = 0, tbl = 0 }
      else
        second = second + 1
      end
      local number = block.level == 1 and M.title(first) or M.format(first, second)
      -- слово «приложение» в ссылке уже есть, дописать нужно только номер
      page.ids[block.identifier] = block.level == 1 and tostring(first > APPENDIX and first - APPENDIX or first) or number
      page.sections:insert({ id = block.identifier, number = number, level = block.level, text = pandoc.utils.stringify(block) })
    elseif block.t == "Table" then
      float(block.identifier ~= "" and block.identifier or pandoc.utils.stringify(block.caption.long):match("{#(tbl%-[%w%-]+)") or "")
    else
      block:walk({ Image = function(image) float(image.identifier) end })
    end
  end
  return page
end

return M
