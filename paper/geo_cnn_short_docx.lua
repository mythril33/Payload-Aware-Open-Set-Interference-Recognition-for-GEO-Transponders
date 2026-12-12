-- Word output of the condensed manuscript: captions get paragraph styles that
-- keep them on the page of their table or figure, and a 6 pt gap follows each table.
if not FORMAT:match("docx") then
  return {}
end

local function styled(block, name)
  return pandoc.Div({ block }, pandoc.Attr("", {}, { ["custom-style"] = name }))
end

local function starts_with(para, word)
  local first = para.content[1]
  return first ~= nil and first.t == "Strong" and pandoc.utils.stringify(first):match("^" .. word .. " ") ~= nil
end

local gap = pandoc.RawBlock("openxml",
  '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact" /></w:pPr></w:p>')

return {
  {
    Para = function(para)
      if starts_with(para, "Table") then
        return styled(para, "Table Caption")
      elseif starts_with(para, "Figure") then
        return styled(para, "Image Caption")
      elseif #para.content == 1 and para.content[1].t == "Image" then
        return styled(para, "Captioned Figure")
      end
    end,
    Table = function(tbl)
      return { tbl, gap }
    end,
  },
}
