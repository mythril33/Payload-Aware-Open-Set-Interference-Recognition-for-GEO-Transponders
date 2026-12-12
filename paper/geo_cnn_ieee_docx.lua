-- Word output in the IEEE two-column layout.  The title block stays in a
-- single column (closed by a continuous section break); everything else is
-- set inside the two columns.  Figures and captions get the styles of the
-- template that keep them together and set the caption size.
if not FORMAT:match("docx") then
  return {}
end

local PAGE = '<w:pgSz w:w="12240" w:h="15840" /><w:pgMar w:top="1080" w:right="900" w:bottom="1440" w:left="900" w:header="540" w:footer="720" w:gutter="0" />'

-- A tiny paragraph that ends the single-column title section.
local function title_section_end()
  return pandoc.RawBlock("openxml",
    '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact" /><w:rPr><w:sz w:val="2" /></w:rPr>'
    .. '<w:sectPr><w:type w:val="continuous" />' .. PAGE .. '<w:cols w:num="1" /></w:sectPr></w:pPr></w:p>')
end

local function styled(block, name)
  return pandoc.Div({ block }, pandoc.Attr("", {}, { ["custom-style"] = name }))
end

local function starts_with(para, word)
  local first = para.content[1]
  return first ~= nil and first.t == "Strong" and pandoc.utils.stringify(first):match("^" .. word .. " ") ~= nil
end

local function is_figure(block)
  return block.t == "Para" and #block.content == 1 and block.content[1].t == "Image"
end

-- Relative column widths for a table set inside a 3.5 in column (about 62
-- characters at 8 pt).  Every column first gets the width of its longest
-- unbreakable token, so that numbers are not broken; the remaining width is
-- shared in proportion to what each column still needs for its longest cell.
local CAPACITY = 62   -- characters across one text column
local PADDING = 1.5   -- cell margins, in characters

local function measure(cell)
  local text = pandoc.utils.stringify(cell.contents)
  local longest = 0
  for word in text:gmatch("[^%s%-]+") do  -- a cell may break at a space or a hyphen
    longest = math.max(longest, pandoc.text.len(word))
  end
  return longest, pandoc.text.len(text)
end

local function fit_columns(tbl)
  local n = #tbl.colspecs
  local minimum, full = {}, {}
  for i = 1, n do
    minimum[i], full[i] = 1, 1
  end
  local function scan(rows, header)
    for _, row in ipairs(rows) do
      for i, cell in ipairs(row.cells) do
        local token, whole = measure(cell)
        if header then
          whole = math.max(token, math.ceil(whole / 2))  -- a header may wrap at its spaces
        end
        minimum[i] = math.max(minimum[i], token)
        full[i] = math.max(full[i], whole)
      end
    end
  end
  scan(tbl.head.rows, true)
  for _, body in ipairs(tbl.bodies) do
    scan(body.body, false)
  end
  local needed, floor, wish = 0, 0, 0
  for i = 1, n do
    needed = needed + full[i] + PADDING
    floor = floor + minimum[i] + PADDING
    wish = wish + full[i] - minimum[i]
  end
  local widths = {}
  for i = 1, n do
    if needed <= CAPACITY then
      widths[i] = full[i] + PADDING
    elseif floor >= CAPACITY then
      widths[i] = minimum[i] + PADDING  -- every column wraps; keep its longest token legible
    else
      widths[i] = minimum[i] + PADDING + (CAPACITY - floor) * (full[i] - minimum[i]) / math.max(wish, 1)
    end
  end
  local total = 0
  for i = 1, n do
    total = total + widths[i]
  end
  for i, spec in ipairs(tbl.colspecs) do
    tbl.colspecs[i] = { spec[1], widths[i] / total }
  end
  return tbl
end

return {
  {
    Pandoc = function(doc)
      local out = { title_section_end() }
      for _, b in ipairs(doc.blocks) do
        if b.t == "Table" then
          table.insert(out, fit_columns(b))
        elseif is_figure(b) then
          table.insert(out, styled(b, "Captioned Figure"))
        elseif b.t == "Para" and starts_with(b, "Fig") then
          table.insert(out, styled(b, "Image Caption"))
        elseif b.t == "Para" and starts_with(b, "TABLE") then
          table.insert(out, styled(b, "Table Caption"))
        else
          table.insert(out, b)
        end
      end
      return pandoc.Pandoc(out, doc.meta)
    end,
  },
}
