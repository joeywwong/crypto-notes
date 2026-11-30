function Pandoc(doc)
  local labels = doc.meta["academic-labels"]
  local used = {}
  for key, value in pairs(labels) do
    local label = pandoc.utils.stringify(value)
    if not label:match("^[%a][%w+%-]*$") then
      error("Invalid citation label for " .. key .. ": " .. label)
    end
    if used[label] then
      error("Duplicate citation label " .. label .. " for " .. used[label] .. " and " .. key)
    end
    used[label] = key
  end

  -- Pandoc's default citation-label algorithm differs from biblatex's alphabetic style.
  local references = pandoc.utils.references(doc)
  for _, reference in ipairs(references) do
    local key = pandoc.utils.stringify(reference.id)
    reference["citation-label"] = assert(labels[key], "Missing citation label for " .. key)
  end
  doc.meta.references = references
  doc.meta.bibliography = nil
  doc.meta["academic-labels"] = nil
  return doc
end
