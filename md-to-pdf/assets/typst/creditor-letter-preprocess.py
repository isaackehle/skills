#!/usr/bin/env python3
"""Markdown letter -> Typst source, using a pluggable design.

  creditor-letter-preprocess.py in.md out.typ [--design NAME]

Designs live in assets/typst/letters/<name>.py and expose render(fields, parts, to_typst).
Default design: front-matter `design:`, else --design, else "letterloom".
  plain       self-contained, no packages (body printed as written)
  letterloom  Typst Universe @preview/letterloom (vendored under assets/typst/packages)
Add a design: vendor a package with scripts/typst-packages.py, then add letters/<name>.py.

Front matter: sender, sender_address, sender_phone, sender_email, recipient (\\n lines),
date, delivery, subject, reference, case_number, design.
"""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGNS = HERE / "letters"
CLOSINGS = r"(Respectfully submitted|Respectfully|Sincerely( yours)?|Regards|Best regards|Kind regards|Thank you)"


def front_matter(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    block, body = text[4:end], text[end + 4 :].lstrip("\n")
    try:
        import yaml

        fm = yaml.safe_load(block) or {}
    except Exception:
        fm = {}
        for line in block.split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip().strip('"').strip("'").replace("\\n", "\n")
    return {k: ("" if v is None else str(v)) for k, v in fm.items()}, body


def split_body(body):
    """Return full body (minus leading H1) plus salutation/main/closing/signer parts."""
    body = re.sub(r"^\s*#\s+.+\n", "", body, count=1)
    full = body
    sal = ""
    m = re.match(r"\s*(Dear [^\n]+[,:])\s*\n", body)
    if m:
        sal, body = m.group(1), body[m.end() :]
    closing = signer = ""
    signers = []
    lines = body.rstrip().split("\n")
    for i in range(len(lines) - 1, -1, -1):
        if re.fullmatch(CLOSINGS + r",?\s*", lines[i].strip()):
            closing = lines[i].strip()
            if not closing.endswith(","):
                closing += ","
            tail = [x.strip() for x in lines[i + 1 :] if x.strip() and not re.fullmatch(r"_+", x.strip())]
            signer = tail[0].strip("*") if tail else ""
            signers = [x.strip("*") for x in tail]
            body = "\n".join(lines[:i])
            break
    return {"full": full, "salutation": sal, "main": body, "closing": closing, "signer": signer, "signers": signers}


def to_typst(md):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(md)
        tmp = f.name
    try:
        r = subprocess.run(
            ["pandoc", tmp, "--from=gfm+hard_line_breaks", "--to=typst"],
            capture_output=True, text=True, check=True,
        )
    finally:
        os.unlink(tmp)
    return r.stdout


def load_design(name):
    path = DESIGNS / f"{name}.py"
    if not path.is_file():
        avail = ", ".join(sorted(p.stem for p in DESIGNS.glob("*.py")))
        sys.exit(f"unknown design '{name}' (available: {avail})")
    spec = importlib.util.spec_from_file_location(f"design_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FONTS = HERE.parent / "fonts"
PKGS = HERE / "packages"


def page_count(typ_path):
    """Pages in the compiled letter, via the design's <md2pdf-pages> metadata (None if unknown)."""
    try:
        import typst

        out = typst.query(str(typ_path), "<md2pdf-pages>", field="value", one=True, root="/",
                          font_paths=[str(FONTS)], package_cache_path=str(PKGS))
    except ImportError:
        r = subprocess.run(["typst", "query", "--root", "/", "--font-path", str(FONTS),
                            "--package-cache-path", str(PKGS), "--field", "value", "--one",
                            str(typ_path), "<md2pdf-pages>"], capture_output=True, text=True)
        if r.returncode:
            return None
        out = r.stdout
    except Exception:
        return None
    try:
        return int(str(out).strip())
    except ValueError:
        return None


def signature_images(fm, src, names):
    """Map signer name -> absolute PNG path. Sources, first match wins:
    front matter `signature_images: {Name: path}` (relative to the letter), then
    $MD2PDF_SIGNATURE_DIR/<name-slug>.png (e.g. jane-doe.png). `sign: false` turns it off."""
    if str(fm.get("sign", "")).lower() in ("false", "no", "off"):
        return {}
    out, base = {}, Path(src).resolve().parent
    given = fm.get("signature_images") or {}
    sig_dir = os.environ.get("MD2PDF_SIGNATURE_DIR", "")
    for n in names:
        cand = []
        if n in given:
            cand.append((base / str(given[n])).expanduser())
        if sig_dir:
            cand.append(Path(sig_dir).expanduser() / (re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-") + ".png"))
        hit = next((c.resolve() for c in cand if c.is_file()), None)
        if hit:
            out[n] = str(hit)
    return out


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    design = next((a.split("=", 1)[1] for a in argv if a.startswith("--design=")), "")
    font = next((a.split("=", 1)[1] for a in argv if a.startswith("--font=")), "")
    no_fit = "--no-fit" in argv
    src, out = args[0], args[1]
    fm, body = front_matter(Path(src).read_text(encoding="utf-8"))
    if font:  # CLI wins over front matter
        fm["font"] = font
    name = fm.get("design") or design or "letterloom"
    mod = load_design(name)
    parts = split_body(body)
    names = parts.get("signers") or [parts.get("signer") or fm.get("sender", "")]
    fm["_signature_images"] = signature_images(fm, src, names)
    levels = 1 if no_fit or str(fm.get("fit", "")).lower() in ("false", "no", "off") else getattr(mod, "FIT_LEVELS", 1)
    typ = mod.render(fm, parts, to_typst)
    Path(out).write_text(typ, encoding="utf-8")
    base = page_count(out) if levels > 1 else None
    if not base or base < 2:
        return
    # Tighten only when it saves a page (e.g. the signature spilling onto page 2).
    for lvl in range(1, levels):
        cand = mod.render({**fm, "_fit": lvl}, parts, to_typst)
        Path(out).write_text(cand, encoding="utf-8")
        n = page_count(out)
        if n and n < base:
            print(f"fit: level {lvl} saves a page ({base} -> {n})", file=sys.stderr)
            return
    Path(out).write_text(typ, encoding="utf-8")  # nothing helped; keep normal spacing


if __name__ == "__main__":
    main(sys.argv[1:])
