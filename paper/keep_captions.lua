-- LaTeX only: reserve vertical space before a paragraph that starts with a bold
-- "Table N." caption, so the caption is not left alone at the foot of a page.
function Para(el)
  if FORMAT:match("latex") and el.content[1] and el.content[1].t == "Strong" then
    local label = pandoc.utils.stringify(el.content[1])
    if label:match("^Table ") then
      return { pandoc.RawBlock("latex", "\\needspace{9\\baselineskip}"), el }
    end
  end
end
