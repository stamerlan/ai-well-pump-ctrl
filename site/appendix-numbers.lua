-- Номера в приложениях на сайте. Quarto считает приложения разделами 101, 102 и дальше,
-- здесь «102.3» становится «П2.3», а «102» в заголовке становится «Приложение 2.».
-- Работает после Quarto (at: post-render), когда номера уже расставлены.
local numbers = require("numbers")

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return nil end
  local first
  doc:walk({ Header = function(header)
    if header.level == 1 then first = first or tonumber(header.attributes["number"]) end
  end })
  if not first or not numbers.is_appendix(first) then return nil end

  local function convert(text)
    return (text:gsub("%f[%d]" .. first .. "%.(%d+)", function(n) return numbers.format(first, n) end))
  end
  return doc:walk({
    Str = function(el) return pandoc.Str(convert(el.text)) end,
    Header = function(header)
      local number = header.attributes["number"]
      if not number then return nil end
      header.attributes["number"] = header.level == 1 and numbers.title(first) or convert(number)
      return header:walk({ Str = function(el)
        if el.text == tostring(first) then return pandoc.Str(numbers.title(first)) end
      end })
    end,
  })
end
