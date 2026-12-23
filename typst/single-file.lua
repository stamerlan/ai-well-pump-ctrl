-- PDF один на весь сайт. Ссылки между страницами ведут внутрь него,
-- ссылки на даташиты ведут на сайт, чертежи занимают отдельные листы.
local SITE = "https://stamerlan.github.io/ai-well-pump-ctrl/"

function Link(link)
  if link.target:match("^datasheets/") then
    link.target = SITE .. link.target
    return link
  end
  local anchor = link.target:match("^[%w%-]+%.qmd(#.+)$")
  if anchor then
    link.target = anchor
    return link
  end
end

-- Чертёж: заголовок раздела, сразу за ним рисунок с классом .sheet.
-- Заголовок попадает в содержание, но на листе его не видно: там есть основная надпись.
local function sheet(block)
  local image = block.t == "Para" and #block.content == 1 and block.content[1]
  return image and image.t == "Image" and image.classes:includes("sheet") and image
end

function Pandoc(doc)
  local blocks = pandoc.Blocks({})
  for _, block in ipairs(doc.blocks) do
    local image = sheet(block)
    if image then
      local heading = blocks:remove()
      blocks:insert(pandoc.RawBlock("typst", '#sheet("' .. image.src .. '")['))
      blocks:insert(heading)
      blocks:insert(pandoc.RawBlock("typst", "]"))
    else
      blocks:insert(block)
    end
  end
  doc.blocks = blocks
  return doc
end
