-- Неразрывный пробел между числом и единицей, чтобы они не расходились по строкам.
local NBSP = "\u{a0}"
local UNITS = {}
for unit in ("мм мм² см м м² л мл А мА В кА ВА Вт кг ч л/ч м³/ч л/с Ом/км °C % BYN"):gmatch("%S+") do UNITS[unit] = true end

local function is_unit(text) return UNITS[(text:gsub("[%.,:;%)]+$", ""))] end

-- Диапазоны «10–15» и «м³/ч» не разрываются.
function Str(el)
  local text = el.text:gsub("(%d)–(%d)", "%1\u{2060}–\u{2060}%2"):gsub("³/ч", "³/\u{2060}ч")
  if text ~= el.text then return pandoc.Str(text) end
end

function Inlines(inlines)
  for i = 2, #inlines - 1 do
    local a, b, c = inlines[i - 1], inlines[i], inlines[i + 1]
    if b.t == "Space" and a.t == "Str" and c.t == "Str" then
      local number = a.text:match("%d$")
      if (number and is_unit(c.text)) or (number and c.text == "×") or (a.text == "×" and c.text:match("^%d")) or ((a.text == "ВА" or a.text:match("БВ$") or a.text:match("стр%.$")) and c.text:match("^%d")) then
        inlines[i] = pandoc.Str(NBSP)
      end
    end
  end
  return inlines
end
