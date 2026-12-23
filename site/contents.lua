-- Собирает общее содержание сайта: страницы из меню _quarto.yml и их разделы.
-- Список уходит в страницу как JSON, левую панель из него строит site/panel.html.

local function read(path)
  local file = assert(io.open(path, "r"))
  local text = file:read("a")
  file:close()
  return text
end

local function join(...)
  return pandoc.path.join({...})
end

local function page(root, href)
  local text = read(join(root, href)):gsub("\r\n", "\n")
  local doc = pandoc.read(text, "markdown")
  local name = href:gsub("%.qmd$", "")
  local first = tonumber(doc.meta["number-offset"] and pandoc.utils.stringify(doc.meta["number-offset"]) or 0)
  local second, sections = 0, pandoc.List()
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level <= 2 then
      local number
      if block.level == 1 then
        first, second = first + 1, 0
        number = tostring(first)
      else
        second = second + 1
        number = first .. "." .. second
      end
      sections:insert({ id = block.identifier, number = number, level = block.level, text = pandoc.utils.stringify(block) })
    end
  end
  return { href = name .. ".html", sections = sections }
end

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return nil end
  local root = quarto.project.directory or "."
  local config = pandoc.read("---\n" .. read(join(root, "_quarto.yml")) .. "\n---\n", "markdown").meta
  local pages = pandoc.List()
  for _, item in ipairs(config.website.sidebar.contents) do
    pages:insert(page(root, pandoc.utils.stringify(item.href)))
  end
  local json = quarto.json.encode(pages):gsub("</", "<\\/")
  quarto.doc.include_text("after-body", '<script type="application/json" id="site-contents">' .. json .. "</script>")
end
