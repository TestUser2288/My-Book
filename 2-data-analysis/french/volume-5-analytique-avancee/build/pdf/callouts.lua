-- Filtre pandoc : transforme les « callouts » Markdown (blockquotes commençant par un emoji)
-- en boîtes tcolorbox colorées, et remplace les emojis absents des polices LaTeX.

local kinds = {
  ["💡"] = "intuition", ["📐"] = "rigueur", ["🛠"] = "application", ["⚠"] = "attention",
  ["🧪"] = "remarque", ["📒"] = "cahier", ["✅"] = "retenir", ["🧭"] = "repere", ["📦"] = "donnees",
}

-- Remplacement de caractères dans le texte courant (polices Pagella sans ces glyphes)
local subst = {
  ["⭐"] = "{\\symfont\\color{etoile}★}", ["➕"] = "{\\symfont ⊕}",
  ["✅"] = "{\\symfont\\color{vert}✓}", ["❌"] = "{\\symfont\\color{rouge}✗}",
  ["✔"] = "{\\symfont\\color{vert}✔}", ["✓"] = "{\\symfont\\color{vert}✓}",
  ["✗"] = "{\\symfont\\color{rouge}✗}", ["✘"] = "{\\symfont\\color{rouge}✘}",
  ["⟹"] = "{\\symfont ⟹}", ["►"] = "{\\symfont ►}", ["▼"] = "{\\symfont ▼}",
  ["↔"] = "{\\symfont ↔}", ["⚠"] = "{\\symfont ⚠}", ["∝"] = "{\\symfont ∝}",
  ["💡"] = "{\\symfont\\color{bleu}■}", ["📐"] = "{\\symfont\\color{violet}■}",
  ["🛠"] = "{\\symfont\\color{aqua}■}", ["🧪"] = "{\\symfont\\color{gray}■}",
  ["🧭"] = "{\\symfont\\color{gray}■}", ["📦"] = "{\\symfont\\color{gray}■}",
  ["📒"] = "{\\symfont\\color{etoile}■}", ["🏋"] = "", ["\u{FE0F}"] = "", ["₀"] = "\\textsubscript{0}", ["₁"] = "\\textsubscript{1}", ["₂"] = "\\textsubscript{2}", ["₃"] = "\\textsubscript{3}", ["₄"] = "\\textsubscript{4}", ["₅"] = "\\textsubscript{5}", ["₆"] = "\\textsubscript{6}", ["₇"] = "\\textsubscript{7}", ["₈"] = "\\textsubscript{8}", ["₉"] = "\\textsubscript{9}", ["⁰"] = "\\textsuperscript{0}", ["⁴"] = "\\textsuperscript{4}", ["⁵"] = "\\textsuperscript{5}", ["⁶"] = "\\textsuperscript{6}", ["⁷"] = "\\textsuperscript{7}", ["⁸"] = "\\textsuperscript{8}", ["⁹"] = "\\textsuperscript{9}", ["ʳ"] = "\\textsuperscript{r}", ["ʰ"] = "\\textsuperscript{h}", ["ᵢ"] = "\\textsubscript{i}", ["ₙ"] = "\\textsubscript{n}", ["ᵉ"] = "\\textsuperscript{e}", ["ᵀ"] = "\\textsuperscript{T}", ["⁻"] = "\\textsuperscript{−}",
}

local function fix_str(s)
  if s.text:find("[^%z\1-\127]") then
    local out = s.text
    local changed = false
    for k, v in pairs(subst) do
      if out:find(k, 1, true) then
        out = out:gsub(k:gsub("%p", "%%%0"), (v:gsub("%%", "%%%%")))
        changed = true
      end
    end
    if changed then return pandoc.RawInline("latex", out) end
  end
end


local function first_inline(block)
  if (block.t == "Para" or block.t == "Plain") and #block.content > 0 then
    return block.content[1]
  end
end

local function BlockQuote(bq)
  local first = bq.content[1]
  if not first then return nil end
  local fi = first_inline(first)
  if not fi or fi.t ~= "Str" then return nil end
  local kind
  for emo, name in pairs(kinds) do
    if fi.text:find(emo, 1, true) == 1 then kind = name; break end
  end
  if not kind then return nil end
  -- retirer l'emoji (et l'espace qui suit) du premier paragraphe
  local content = first.content
  table.remove(content, 1)
  if content[1] and (content[1].t == "Space" or content[1].t == "SoftBreak") then table.remove(content, 1) end
  local blocks = { pandoc.RawBlock("latex", "\\begin{callout}{" .. kind .. "}") }
  for _, b in ipairs(bq.content) do blocks[#blocks + 1] = b end
  blocks[#blocks + 1] = pandoc.RawBlock("latex", "\\end{callout}")
  return blocks
end

-- Pas de filet horizontal juste avant un chapitre (séparateur de l'assemblage)
-- titre suivi de près par un tableau : garder de la place pour les deux (sinon LaTeX imprime l'en-tête du tableau au-dessus du titre)
local function table_soon(blocks, i)
  if blocks[i + 1] and blocks[i + 1].t == "Header" then i = i + 1 end   -- deux titres de suite : les garder ensemble
  for k = i + 1, math.min(i + 3, #blocks) do
    if blocks[k].t == "Table" then return true end
    if k == i + 1 and (blocks[k].t == "BlockQuote" or (blocks[k].t == "RawBlock" and blocks[k].text:find("begin{callout}", 1, true))) then return true end
    if blocks[k].t ~= "Para" and blocks[k].t ~= "RawBlock" then return false end
  end
  return false
end
local function Blocks(blocks)
  local out = {}
  for i, b in ipairs(blocks) do
    local nxt = blocks[i + 1]
    if b.t == "HorizontalRule" and (not nxt or (nxt.t == "Header" and nxt.level == 1)) then
      -- supprimé
    else
      if b.t == "Header" and b.level > 1 and not (i > 1 and blocks[i - 1].t == "Header" and blocks[i - 1].level > 1) and table_soon(blocks, i) then
        out[#out + 1] = pandoc.RawBlock("latex", "\\Needspace{20\\baselineskip}")
      end
      out[#out + 1] = b
    end
  end
  return out
end


-- Dans le code (police mono) : les symboles absents de DejaVu Sans Mono deviennent du texte
local code_subst = { ["✓"] = "[OK]", ["✗"] = "[X]", ["✔"] = "[OK]", ["✘"] = "[X]", ["✅"] = "[OK]", ["❌"] = "[X]",
  ["📒"] = "(cahier)", ["💡"] = "(i)", ["📐"] = "(rigueur)", ["🛠"] = "(appli)", ["🧪"] = "(remarque)", ["🧭"] = "(repère)",
  ["⚠"] = "(!)", ["➕"] = "(+)", ["₀"] = "_0", ["₁"] = "_1", ["₂"] = "_2", ["⁴"] = "^4", ["\u{FE0F}"] = "" }
local function fix_code(text)
  local out, changed = text, false
  for k, v in pairs(code_subst) do
    if out:find(k, 1, true) then out = out:gsub(k:gsub("%p", "%%%0"), (v:gsub("%%", "%%%%"))); changed = true end
  end
  return out, changed
end
-- chaque mot arabe est composé seul de droite à gauche, et les mots se suivent de gauche à droite : on inverse l'ordre des mots voisins
local AR = "[\216-\219][\128-\191\216-\219]*"
local function reverse_arabic(s)
  local out, i = {}, 1
  while true do
    local a, b = s:find(AR, i)
    if not a then out[#out + 1] = s:sub(i); break end
    out[#out + 1] = s:sub(i, a - 1)
    local words = { s:sub(a, b) }
    while true do
      local c, d = s:find("^ " .. AR, b + 1)
      if not c then break end
      table.insert(words, 1, s:sub(c + 1, d)); b = d
    end
    out[#out + 1] = table.concat(words, " "); i = b + 1
  end
  return table.concat(out)
end
-- les mots d'une expression arabe dans le texte courant
local function Inlines(l)
  for i = 1, #l - 2 do
    local a, s, b = l[i], l[i + 1], l[i + 2]
    if a.t == "Str" and s.t == "Space" and b.t == "Str" then
      local pre, x = a.text:match("^(.-)(" .. AR .. ")$"); local y, post = b.text:match("^(" .. AR .. ")(.*)$")
      if x and y then a.text = pre .. y; b.text = x .. post end
    end
  end
  return l
end
local function CodeBlock(cb)
  local raw = reverse_arabic(cb.text)
  local t, ch = fix_code(raw)
  if ch or raw ~= cb.text then cb.text = t; return cb end
end
local function Code(c)
  -- dans un tableau, `a \|\| b` est l'écriture Markdown de a || b
  local raw = reverse_arabic((c.text:gsub("\\|", "|")))
  local t, ch = fix_code(raw)
  if ch or raw ~= c.text then c.text = t; return c end
end

-- Écriture arabe (volume IV, section 2.4.4) : [texte]{.arabe} -> police DejaVu Sans, droite à gauche
local function Span(sp)
  if sp.classes:includes("arabe") then
    local inner = pandoc.write(pandoc.Pandoc({ pandoc.Plain(sp.content) }), "plain"):gsub("%s+$", "")
    return pandoc.RawInline("latex", "\\ar{" .. inner .. "}")
  end
end

-- ordre : d'abord les callouts (avant que les emojis ne soient remplacés), puis les caractères
return { { Inlines = Inlines, Span = Span, BlockQuote = BlockQuote, Blocks = Blocks, CodeBlock = CodeBlock, Code = Code }, { Str = fix_str } }
