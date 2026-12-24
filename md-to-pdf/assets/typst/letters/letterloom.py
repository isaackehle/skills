"""Design "letterloom": Typst Universe package @preview/letterloom:3.0.2 (vendored).

Formal English business letter: sender block, date, recipient, subject, salutation,
body, closing and signature are laid out by the package. The markdown's own
"Dear ...," line and closing/signature lines are lifted out of the body and passed
as fields, so they are not printed twice.
"""
import json
import os

PACKAGE = "@preview/letterloom:3.0.2"


def s(v):
    return json.dumps(v.replace("`", ""), ensure_ascii=False)


def lines(v):  # typst content block with line breaks
    parts = [p for p in v.split("\n") if p.strip()]
    return "[" + " \\ ".join("#" + s(p) for p in parts) + "]"


# Fit levels: 0 = normal; higher = tighter, used only to avoid a near-empty last page.
FIT = [
    {"size": "11pt", "leading": "0.8em", "spacing": "1.1em", "margins": "auto", "table": "10pt", "head": "2.0em"},
    {"size": "10.5pt", "leading": "0.7em", "spacing": "0.9em",
     "margins": "(x: 1in, top: 0.8in, bottom: 0.8in)", "table": "9.5pt", "head": "1.7em"},
    {"size": "10pt", "leading": "0.65em", "spacing": "0.8em",
     "margins": "(x: 0.9in, top: 0.7in, bottom: 0.7in)", "table": "9pt", "head": "1.45em"},
]


# Font presets (front matter `font:` or --font). Sizes scale from the fit level's base.
FONTS = {
    "classic": {"family": "Libertinus Serif", "scale": 1.0},   # package default (serif)
    "inter":   {"family": "Inter", "scale": 0.91},             # modern, neutral
    "plex":    {"family": "IBM Plex Sans", "scale": 0.93},     # modern, slightly technical
    "source":  {"family": "Source Sans 3", "scale": 0.98},     # modern, open and compact
    "public":  {"family": "Public Sans", "scale": 0.93},       # modern, plain, government-document feel
    "atkinson": {"family": "Atkinson Hyperlegible", "scale": 0.93},  # modern, built for legibility
    "geist":   {"family": "Geist", "scale": 0.92},             # modern, crisp geometric
    "sourceserif": {"family": "Source Serif 4", "scale": 0.96},  # official, professional serif (Adobe)
    # Georgia is Microsoft-licensed and cannot be bundled. macOS ships it, so it is used when
    # present; elsewhere Gelasio (bundled, OFL, designed metric-compatible with Georgia) stands in.
    "georgia": {"family": ("Georgia", "Gelasio"), "scale": 0.95},
}
DEFAULT_FONT = "classic"


def _pt(v, k):
    return f"{round(float(v.rstrip('pt')) * k, 2)}pt"


def render(f, parts, to_typst):
    fit = FIT[min(int(f.get("_fit", 0) or 0), len(FIT) - 1)]
    name = str(f.get("font") or DEFAULT_FONT).lower()
    if name not in FONTS:
        raise SystemExit(f"unknown font '{name}' (available: {', '.join(FONTS)})")
    font = FONTS[name]
    fam_v = font["family"]
    fam = s(fam_v) if isinstance(fam_v, str) else "(" + ", ".join(s(x) for x in fam_v) + ",)"
    fit = {**fit, "size": _pt(fit["size"], font["scale"]), "table": _pt(fit["table"], font["scale"])}
    recip = [p for p in f.get("recipient", "").split("\n") if p.strip()]
    to_name, to_addr = (recip[0], "\n".join(recip[1:])) if recip else ("", "")
    if f.get("delivery"):
        to_name_t = f'[#text(size: 9pt, weight: "bold", tracking: 0.04em)[#upper({s(f["delivery"])})] \\ #{s(to_name)}]'
    else:
        to_name_t = s(to_name)
    contact = "\n".join(x for x in (f.get("sender_phone", ""), f.get("sender_email", "")) if x)
    from_addr = "\n".join(x for x in (f.get("sender_address", ""), contact) if x)
    subj = f.get("subject", f.get("title", ""))
    extra = [x for x in (f.get("reference", ""),
                         f"Bankruptcy Case No. {f['case_number']}" if f.get("case_number") else "") if x]
    subject_t = f"[#text(weight: \"bold\")[Re: #{s(subj)}]" + "".join(f" \\ #{s(x)}" for x in extra) + "]"
    names = parts.get("signers") or [parts["signer"] or f.get("sender", "")]
    sig_block = signature_block(f, names, parts["closing"] or "Sincerely,")
    return f"""// md-to-pdf letter, design: letterloom (generated)
#import "{PACKAGE}": *
#show: letterloom.with(
  from-name: {s(f.get("sender", ""))},
  from-address: {lines(from_addr)},
  to-name: {to_name_t},
  to-address: {lines(to_addr)},
  date: {s(f.get("date", ""))},
  salutation: {s(parts["salutation"] or "To whom it may concern:")},
  subject: {subject_t},
  closing: none,
  signatures: none,
  required-fields: ("from-name", "from-address", "to-name", "to-address", "date", "salutation", "subject"),
  paper-size: "us-letter",
  number-pages: true,
  main-font: {fam},
  main-font-size: {fit["size"]},
  footer-font: {fam},
  footnote-font: {fam},
  par-leading: {fit["leading"]},
  par-spacing: {fit["spacing"]},
  margins: {fit["margins"]},
  link-color: black,
)
#let horizontalrule = line(length: 100%, stroke: 0.5pt + luma(190))
#set table(stroke: 0.5pt + luma(190), inset: (x: 6pt, y: 4pt), fill: (x, y) => if y == 0 {{ luma(238) }})
#show table: set text(size: {fit["table"]})
#show table.cell: set align(left)
#show figure: set block(breakable: true)
#show heading: set text(size: {_pt(fit["size"], 1.08)}, weight: "bold", tracking: 0.01em)
#show heading: set block(above: {fit["head"]}, below: 0.5em, inset: (bottom: 0.35em), sticky: true)
#context [#metadata(counter(page).final().first()) <md2pdf-pages>]

{to_typst(parts["main"])}

{sig_block}
"""


FIT_LEVELS = len(FIT)


# Signature layouts (front matter `signature_layout`): single (one signer), joint (two holders),
# poa (the principal / account holder first, then the agent acting under her power of attorney). Default: single for one
# signer, joint for more. Each signer gets: role label (multi-signer layouts), signature image or
# a blank signing space, printed name, a rule, then email and phone (`signature_phone: false` hides the phone).
# Contact details come from front matter `signer_contacts: {Name: {email, phone}}`, else from the
# JSON file in $MD2PDF_CONTACTS ({"people": {key: {name, email, phone}}}).
LAYOUTS = {
    "single": {"title": "", "roles": [""]},
    "joint": {"title": "Joint Account Holders", "roles": ["Primary", "Co-holder"]},
    # poa: list the principal (account holder, the only grantor) first, then the agent.
    "poa": {"title": "Power of Attorney", "roles": ["Account Holder (Principal)", "Attorney-in-Fact (Agent)"]},
}


def _contacts(f):
    out = {}
    path = os.environ.get("MD2PDF_CONTACTS", "")
    if path and os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                for p in (json.load(fh).get("people") or {}).values():
                    if isinstance(p, dict) and p.get("name"):
                        out[p["name"]] = p
        except (OSError, ValueError):
            pass
    for k, v in (f.get("signer_contacts") or {}).items():
        out[k] = {**out.get(k, {}), **(v or {})}
    return out


def signature_block(f, names, closing):
    imgs = f.get("_signature_images") or {}
    layout = str(f.get("signature_layout") or ("joint" if len(names) > 1 else "single")).lower()
    if layout not in LAYOUTS:
        raise SystemExit(f"unknown signature_layout '{layout}' (available: {', '.join(LAYOUTS)})")
    spec = LAYOUTS[layout]
    title = f.get("signature_title", spec["title"])
    roles = list(f.get("signer_roles") or spec["roles"])
    show_phone = bool(f.get("signature_phone", True))
    contacts = _contacts(f)
    multi = len(names) > 1
    cells = []
    for i, n in enumerate(names):
        role = roles[i] if i < len(roles) else ""
        c = contacts.get(n, {})
        info = [x for x in (c.get("email", ""), c.get("phone", "") if show_phone else "") if x]
        sig = (f"image({s(imgs[n])}, height: 40pt)" if n in imgs else "[]")
        parts = []
        if multi and role:
            parts.append(f'text(size: 0.78em, weight: "bold", tracking: 0.08em, fill: luma(90))[#upper({s(role)})]')
            parts.append("v(4pt)")
        parts.append(f"box(height: 44pt, width: 100%, align(bottom + left, {sig}))")
        parts.append("v(2pt)")
        parts.append(f"text({s(n)})")
        parts.append("v(6pt)")
        parts.append("line(length: 100%, stroke: 0.6pt + black)")
        if info:
            parts.append("v(2pt)")
            parts.append(f"text(size: 0.85em, fill: luma(60))[{' #h(0.6em) #sym.bar.v #h(0.6em) '.join('#' + s(x) for x in info)}]")
        cells.append("stack(dir: ttb, spacing: 0pt, " + ", ".join(parts) + ")")
    cols = "(1fr, 1fr)" if multi else "(3.1in,)"
    head = ""
    if multi and title:
        head = (f'#align(center)[#text(size: 0.85em, weight: "bold", tracking: 0.1em)[#upper({s(title)})]]\n'
                "  #v(0.5em)\n")
    return f"""#block(breakable: false, above: 1.2em)[
  #{s(closing)}
  #v(0.9em)
  {head}#grid(columns: {cols}, column-gutter: 32pt, {", ".join(cells)})
]"""
