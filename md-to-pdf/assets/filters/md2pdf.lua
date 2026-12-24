--[[
md2pdf.lua — shared pandoc filter for the Typst and Eisvogel (LaTeX) engines.

  1. Promotes a lone leading "# Heading" to the document title when no
     `title` is set in front matter, and shifts remaining headings up a level.
  2. Converts GitHub alerts (> [!NOTE], [!TIP], [!IMPORTANT], [!WARNING],
     [!CAUTION]) and fenced divs (::: warning) into styled callout boxes.
  3. Turns `<!-- pagebreak -->` into a real page break, and makes relative
     image paths absolute so either engine can find them.
  4. Maps the engine-neutral front-matter keys (see references/front-matter.md)
     onto engine-specific template variables.
]]

local KINDS = { note = true, tip = true, important = true, warning = true, caution = true }
local LABELS = { note = "Note", tip = "Tip", important = "Important", warning = "Warning", caution = "Caution" }
-- Shared palette (GitHub alert colors) used by both engines.
local COLORS = { note = "0969DA", tip = "1A7F37", important = "8250DF", warning = "9A6700", caution = "CF222E" }

local is_typst = FORMAT:match("typst") ~= nil
local is_latex = FORMAT:match("latex") ~= nil or FORMAT:match("beamer") ~= nil

local function str(v)
  if v == nil then return nil end
  if type(v) == "string" then return v end
  if type(v) == "boolean" then return tostring(v) end
  return pandoc.utils.stringify(v)
end

local function truthy(v)
  if v == nil then return false end
  if type(v) == "boolean" then return v end
  local s = str(v):lower()
  return s == "true" or s == "yes" or s == "1"
end

local function latex_escape(s)
  return (s:gsub("([\\{}%%#&_%$%^~])", "\\%1"))
end

---------------------------------------------------------------- callouts
local function callout_kind(div)
  for _, c in ipairs(div.classes) do
    local k = c:lower()
    if KINDS[k] then return k end
  end
  return nil
end

local function make_callout(div)
  local kind = callout_kind(div)
  if not kind then return nil end
  local title = div.attributes["title"]
  local content = pandoc.List()
  for _, b in ipairs(div.content) do
    -- pandoc's alerts extension inserts a Div.title holding the label; drop it.
    if not (b.t == "Div" and b.classes:includes("title")) then content:insert(b) end
  end

  if is_typst then
    local open = '#callout("' .. kind .. '"'
    if title then open = open .. ', title: [' .. title:gsub("[%[%]]", "") .. ']' end
    open = open .. ")["
    local out = pandoc.List({ pandoc.RawBlock("typst", open) })
    out:extend(content)
    out:insert(pandoc.RawBlock("typst", "]"))
    return out
  elseif is_latex then
    local label = latex_escape(title or LABELS[kind])
    local out = pandoc.List({ pandoc.RawBlock("latex",
      "\\begin{mdpcallout}{mdp" .. kind .. "}{" .. label .. "}") })
    out:extend(content)
    out:insert(pandoc.RawBlock("latex", "\\end{mdpcallout}"))
    return out
  end
  return nil
end

local LATEX_CALLOUT_PREAMBLE = [[
\usepackage[most]{tcolorbox}
]] .. (function()
  local t = {}
  for k, hex in pairs(COLORS) do t[#t + 1] = "\\definecolor{mdp" .. k .. "}{HTML}{" .. hex .. "}" end
  return table.concat(t, "\n")
end)() .. [[

\newenvironment{mdpcallout}[2]{%
  \begin{tcolorbox}[enhanced, breakable, frame hidden, boxrule=0pt, sharp corners,
    borderline west={3pt}{0pt}{#1}, colback=#1!6!white,
    left=9pt, right=8pt, top=6pt, bottom=6pt, before skip=10pt, after skip=10pt]
  {\sffamily\bfseries\small\color{#1}#2}\par\smallskip
}{\end{tcolorbox}}
]]

---------------------------------------------------------------- page breaks
local function pagebreak_block(raw)
  if raw.format ~= "html" or not raw.text:match("^%s*<!%-%-%s*pagebreak%s*%-%->%s*$") then return nil end
  if is_typst then return pandoc.RawBlock("typst", "#pagebreak()") end
  if is_latex then return pandoc.RawBlock("latex", "\\newpage") end
  return nil
end

---------------------------------------------------------------- title promotion
local function promote_title(doc)
  if doc.meta.title ~= nil then return end
  local first = doc.blocks[1]
  if not (first and first.t == "Header" and first.level == 1) then return end
  local h1s = 0
  for _, b in ipairs(doc.blocks) do
    if b.t == "Header" and b.level == 1 then h1s = h1s + 1 end
  end
  if h1s ~= 1 then return end
  doc.meta.title = pandoc.MetaInlines(first.content)
  doc.blocks:remove(1)
  doc.blocks = doc.blocks:walk({
    Header = function(h) h.level = math.max(1, h.level - 1); return h end,
  })
end

---------------------------------------------------------------- metadata mapping
local function as_list(v)
  if v == nil then return pandoc.List({}) end
  if pandoc.utils.type(v) == "List" then return v end
  return pandoc.List({ v })
end

local function add_header_include(meta, raw)
  local list = as_list(meta["header-includes"])
  list:insert(pandoc.MetaBlocks({ raw }))
  meta["header-includes"] = list
end

local function map_meta(meta)
  local accent = str(meta.accent) or "#1f4e79"
  if not accent:match("^#") then accent = "#" .. accent end
  meta.accent = accent
  local hex = accent:gsub("^#", ""):upper()

  local paper = (str(meta.papersize) or "letter"):lower()

  if is_typst then
    if paper == "letter" or paper == "us-letter" then paper = "us-letter" end
    meta.papersize = paper
    meta.accent = hex
    -- Template code (not prose) values must reach Typst verbatim; pandoc would
    -- otherwise escape characters such as "#" or a leading "1.".
    for _, k in ipairs({ "accent", "papersize", "section-numbering", "mainfont",
                         "monofont", "fontsize", "lang", "logo", "toc-depth" }) do
      local v = meta[k]
      if v ~= nil and type(v) ~= "boolean" then
        meta[k] = pandoc.MetaInlines({ pandoc.RawInline("typst", str(v)) })
      end
    end
    return meta
  end

  if not is_latex then return meta end

  -- ---- Eisvogel ----
  if paper == "us-letter" then paper = "letter" end
  meta.papersize = paper
  if truthy(meta.landscape) then
    -- Eisvogel's default geometry plus landscape (a KOMA classoption alone breaks the layout).
    local g = as_list(meta.geometry)
    if #g == 0 then
      for _, o in ipairs({ "margin=2.5cm", "includehead=true", "includefoot=true", "centering" }) do
        g:insert(pandoc.MetaString(o))
      end
    end
    g:insert(pandoc.MetaString("landscape"))
    meta.geometry = g
  end

  meta["titlepage-color"] = meta["titlepage-color"] or pandoc.MetaString(hex)
  meta["titlepage-text-color"] = meta["titlepage-text-color"] or pandoc.MetaString("FFFFFF")
  meta["titlepage-rule-color"] = meta["titlepage-rule-color"] or pandoc.MetaString("FFFFFF")
  meta["titlepage-rule-height"] = meta["titlepage-rule-height"] or pandoc.MetaString("2")
  if meta["table-use-row-colors"] == nil then meta["table-use-row-colors"] = true end
  if meta["toc-own-page"] == nil and truthy(meta.titlepage) and truthy(meta.toc) then
    meta["toc-own-page"] = true
  end
  meta["code-block-font-size"] = meta["code-block-font-size"]
    or pandoc.MetaInlines({ pandoc.RawInline("latex", "\\small") })
  if meta.colorlinks == nil then meta.colorlinks = true end
  for _, k in ipairs({ "urlcolor", "linkcolor", "toccolor" }) do
    if meta[k] == nil then meta[k] = pandoc.MetaString(k == "toccolor" and "black" or "mdpaccent") end
  end

  local version, date = str(meta.version), str(meta.date)
  if meta["header-right"] == nil then
    local parts = {}
    if version then parts[#parts + 1] = "v" .. version end
    if date then parts[#parts + 1] = date end
    if #parts > 0 then meta["header-right"] = pandoc.MetaString(table.concat(parts, " · ")) end
  end
  if meta["footer-left"] == nil then
    local fl = meta["footer-text"] or meta.organization
    if fl ~= nil then meta["footer-left"] = fl end
  end
  if meta["footer-center"] == nil and meta.status ~= nil then
    meta["footer-center"] = pandoc.MetaString(str(meta.status):upper())
  end

  -- Use the bundled fonts so both engines look alike (unless overridden).
  local fontdir = str(meta["md2pdf-fontdir"])
  if fontdir and meta.mainfont == nil then
    if not fontdir:match("/$") then fontdir = fontdir .. "/" end
    meta.mainfont = pandoc.MetaString("Inter-Regular.otf")
    meta.mainfontoptions = pandoc.MetaList({
      pandoc.MetaString("Path=" .. fontdir),
      pandoc.MetaString("BoldFont=Inter-Bold.otf"),
      pandoc.MetaString("ItalicFont=Inter-Italic.otf"),
      pandoc.MetaString("BoldItalicFont=Inter-BoldItalic.otf"),
    })
    meta.sansfont = meta.mainfont
    meta.sansfontoptions = meta.mainfontoptions
    if meta.monofont == nil then
      meta.monofont = pandoc.MetaString("JetBrainsMono-Regular.ttf")
      meta.monofontoptions = pandoc.MetaList({
        pandoc.MetaString("Path=" .. fontdir),
        pandoc.MetaString("BoldFont=JetBrainsMono-Bold.ttf"),
        pandoc.MetaString("ItalicFont=JetBrainsMono-Italic.ttf"),
        pandoc.MetaString("Scale=0.88"),
      })
    end
  end

  add_header_include(meta, pandoc.RawBlock("latex",
    "\\definecolor{mdpaccent}{HTML}{" .. hex .. "}\n" ..
    -- Eisvogel defines heading-color after header-includes; override at \begin{document}.
    "\\AtBeginDocument{\\definecolor{heading-color}{HTML}{" .. hex .. "}}\n" ..
    LATEX_CALLOUT_PREAMBLE))

  -- Eisvogel prints no title unless titlepage: true. Add a compact title block
  -- (same content as the Typst header) via include-before so it precedes the TOC.
  if not truthy(meta.titlepage) and meta.title ~= nil then
    local function tex(v)
      if v == nil then return nil end
      local inl = pandoc.utils.type(v) == "Inlines" and v or pandoc.Inlines(str(v))
      return pandoc.write(pandoc.Pandoc({ pandoc.Plain(inl) }), "latex"):gsub("%s+$", "")
    end
    local rows = {}
    local authors = {}
    for _, a in ipairs(as_list(meta.author)) do authors[#authors + 1] = tex(a) end
    local function row(label, v) if v and v ~= "" then rows[#rows + 1] = "{\\color{gray}" .. label .. "} & " .. v end end
    row("Author", #authors > 0 and table.concat(authors, ", ") or nil)
    row("Organization", tex(meta.organization)); row("Version", tex(meta.version))
    row("Status", tex(meta.status)); row("Date", tex(meta.date))
    local b = { "\\begingroup\\sffamily\\noindent",
      "{\\fontsize{22}{26}\\selectfont\\bfseries\\color{mdpaccent}" .. tex(meta.title) .. "\\par}" }
    if meta.subtitle then b[#b + 1] = "\\vspace{2pt}{\\large\\color{gray}" .. tex(meta.subtitle) .. "\\par}" end
    if #rows > 0 then
      b[#b + 1] = "\\vspace{8pt}{\\footnotesize\\noindent\\begin{tabular}{@{}l@{\\hspace{10pt}}l@{}}"
        .. table.concat(rows, "\\\\\n") .. "\\end{tabular}\\par}"
    end
    b[#b + 1] = "\\vspace{6pt}{\\color{mdpaccent}\\rule{\\linewidth}{1.2pt}}\\par"
    if meta.abstract then
      b[#b + 1] = "\\vspace{4pt}{\\color{darkgray}" .. pandoc.write(pandoc.Pandoc(
        pandoc.utils.type(meta.abstract) == "Blocks" and meta.abstract or { pandoc.Plain(meta.abstract) }), "latex") .. "}\\par"
      meta.abstract = nil
    end
    b[#b + 1] = "\\endgroup\\vspace{14pt}"
    local ib = as_list(meta["include-before"])
    ib:insert(1, pandoc.MetaBlocks({ pandoc.RawBlock("latex", table.concat(b, "\n")) }))
    meta["include-before"] = ib
  end
  return meta
end

---------------------------------------------------------------- entry point
local function absolutize(srcdir)
  return function(img)
    local src = img.src
    if srcdir == nil or src:match("^%a[%w+.-]*:") or src:match("^/") then return nil end
    img.src = srcdir .. "/" .. src
    return img
  end
end

function Pandoc(doc)
  promote_title(doc)
  doc.blocks = doc.blocks:walk({
    Div = make_callout,
    RawBlock = pagebreak_block,
    Image = absolutize(str(doc.meta["md2pdf-srcdir"])),
  })
  doc.meta = map_meta(doc.meta)
  return doc
end
