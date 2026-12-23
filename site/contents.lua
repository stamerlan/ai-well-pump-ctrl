-- Собирает общее содержание сайта: страницы из меню _quarto.yml и их разделы.
-- Список уходит в страницу как JSON, левую панель из него строит site/panel.html.
local numbers = require("numbers")

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return nil end
  local input = assert(io.open(pandoc.path.join({ quarto.project.directory or ".", "_quarto.yml" }), "r"))
  local config = pandoc.read("---\n" .. input:read("a") .. "\n---\n", "markdown").meta
  input:close()
  local pages = pandoc.List()
  for _, item in ipairs(config.website.sidebar.contents) do
    local href = pandoc.utils.stringify(item.href)
    pages:insert({ href = href:gsub("%.qmd$", "") .. ".html", sections = numbers.page(href).sections })
  end
  local json = quarto.json.encode(pages):gsub("</", "<\\/")
  quarto.doc.include_text("after-body", '<script type="application/json" id="site-contents">' .. json .. "</script>")
end
