-- Дописывает номер раздела к ссылке: [разделе](order-list.qmd#перечень-для-заказа) станет «разделе 13».
-- Номер считается по полю number-offset нужной страницы.

local function number(file, id)
  local path = pandoc.path.join({ quarto.project.directory or ".", file })
  local input = assert(io.open(path, "r"))
  local doc = pandoc.read((input:read("a"):gsub("\r\n", "\n")), "markdown")
  input:close()
  local offset = doc.meta["number-offset"]
  local first = offset and tonumber(pandoc.utils.stringify(offset)) or 0
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level == 1 then
      first = first + 1
      if block.identifier == id then return tostring(first) end
    end
  end
  error("Нет раздела " .. file .. "#" .. id)
end

function Link(link)
  if not pandoc.utils.stringify(link.content):match("^раздел%S*$") then return nil end
  local file, id = link.target:match("^([%w%-]+%.qmd)#(.+)$")
  if not file then return nil end
  link.content:insert(pandoc.Str("\u{a0}" .. number(file, id)))
  return link
end
