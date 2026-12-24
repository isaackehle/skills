#!/usr/bin/env python3
"""Pre-process markdown to generate a complete Typst formal letter.

Extracts front matter (sender, recipient, date, subject), generates the
letter-pro header with hardcoded values, and converts the body through
pandoc to proper Typst syntax.

Usage:
    formal-letter-preprocess.py <input.md> [output.typst] [--compact]

If output is not specified, prints to stdout.
"""

import sys
import re
import subprocess
import tempfile
import os


def extract_front_matter(text):
    """Extract YAML front matter and return (fm_dict, body)."""
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end == -1:
            end = text.find('\n...', 3)
        if end != -1:
            fm_text = text[4:end].strip()
            body = text[end+4:].strip()
            fm = {}
            for line in fm_text.split('\n'):
                line = line.strip()
                if ':' in line:
                    key, val = line.split(':', 1)
                    fm[key.strip()] = val.strip().strip('"').strip("'")
            return fm, body
    return {}, text


def generate_typst(fm, body, compact=False):
    """Generate Typst code with letter-pro header and pandoc-converted body."""
    sender = fm.get('sender', '')
    recipient = fm.get('recipient', '')
    date = fm.get('date', '')
    subject = fm.get('subject', '')
    case_number = fm.get('case_number', '')
    
    # Font and spacing settings based on mode
    if compact:
        text_size = '9.5pt'
        leading = '0.45em'
        spacing = '0.8em'
        h1_size = '12pt'
        h2_size = '10.5pt'
        h3_size = '10pt'
        margin_x = '0.7in'
        margin_top = '0.7in'
        margin_bottom = '0.7in'
    else:
        text_size = '10.5pt'
        leading = '0.62em'
        spacing = '1.05em'
        h1_size = '13pt'
        h2_size = '11.5pt'
        h3_size = '11pt'
        margin_x = '0.85in'
        margin_top = '0.95in'
        margin_bottom = '0.85in'
    
    # Generate the letter-pro header with hardcoded values
    header = f'''// md-to-pdf: formal letter template (pre-processed).
#import "@preview/letter-pro:3.0.0": letter-simple

// Override letter-pro's A4 default to US Letter
#set page(paper: "us-letter")

#let sender = "{sender}"
#let recipient = "{recipient}"
#let date = "{date}"
#let subject = "{subject}"
#let case_number = "{case_number}"

#show: letter-simple.with(
  sender: if sender != "" {{ (name: sender, address: none) }} else {{ none }},
  recipient: if recipient != "" {{ recipient }} else {{ none }},
  date: if date != "" {{ date }} else {{ none }},
  subject: if subject != "" {{ subject }} else {{ none }},
  reference-signs: (),
)

#set text(lang: "en", size: {text_size})
#set par(justify: false, leading: {leading}, spacing: {spacing})
#set page(paper: "us-letter", margin: (x: {margin_x}, top: {margin_top}, bottom: {margin_bottom}))

#show heading: set text(weight: "bold")
#show heading.where(level: 1): it => block(above: {"1.2em" if not compact else "0.8em"}, below: {"0.5em" if not compact else "0.3em"}, {{
  set text(size: {h1_size}); it
  v(-{ "0.2em" if not compact else "0.15em"}); line(length: 100%, stroke: 0.5pt + luma(205))
}})
#show heading.where(level: 2): set text(size: {h2_size})
#show heading.where(level: 2): set block(above: {"1em" if not compact else "0.6em"}, below: {"0.5em" if not compact else "0.3em"})
#show heading.where(level: 3): set text(size: {h3_size})

// Output case number if provided
#if case_number != "" {{
  block(
    fill: rgb("#f0f4f8"),
    inset: (x: 10pt, y: 8pt),
    stroke: 0.5pt + luma(215),
    radius: 3pt,
    text(weight: "bold", size: {h2_size}, "Bankruptcy Case No. {case_number}")
  )
  v(1em)
}}

#show link: underline.with(stroke: 0.4pt + luma(205), offset: {"2pt" if not compact else "1.5pt"})
#show raw: set text(font: ("JetBrains Mono", "DejaVu Sans Mono"), size: {"0.86em" if not compact else "0.82em"})
#show raw.where(block: false): box.with(fill: rgb("#f6f8fa"), inset: (x: {"3pt" if not compact else "2pt"}), outset: (y: {"3pt" if not compact else "2pt"}), radius: {"2pt" if not compact else "1pt"})
#show raw.where(block: true): it => block(width: 100%, breakable: true,
  fill: rgb("#f6f8fa"), stroke: 0.5pt + luma(222), radius: {"3pt" if not compact else "2pt"}, inset: (x: {"10pt" if not compact else "8pt"}, y: {"8pt" if not compact else "6pt"}), it)
#show quote.where(block: true): it => block(width: 100%, stroke: (left: {"2.5pt" if not compact else "2pt"} + luma(215)),
  inset: (left: {"11pt" if not compact else "9pt"}, y: {"3pt" if not compact else "2pt"}), text(fill: rgb("#57606a"), it.body))
#set list(indent: {"0.4em" if not compact else "0.3em"}, body-indent: {"0.5em" if not compact else "0.4em"})
#set enum(indent: {"0.4em" if not compact else "0.3em"}, body-indent: {"0.5em" if not compact else "0.4em"})

'''
    
    # Convert body through pandoc to get proper Typst syntax
    # Strip front matter from body if present
    clean_body = body
    if clean_body.startswith('---'):
        end = clean_body.find('\n---', 3)
        if end == -1:
            end = clean_body.find('\n...', 3)
        if end != -1:
            clean_body = clean_body[end+4:].strip()
    
    # Write body to temp file and run pandoc
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(clean_body)
        body_file = f.name
    
    try:
        # Run pandoc to convert markdown to Typst
        result = subprocess.run(
            ['pandoc', body_file, '--from=gfm+yaml_metadata_block', '--to=typst', '--standalone'],
            capture_output=True, text=True
        )
        
        if result.returncode != 0:
            print(f"Pandoc error: {result.stderr}", file=sys.stderr)
            # Fall back to raw body
            typst_body = clean_body
        else:
            # Extract just the body content (remove document/preamble if present)
            pandoc_output = result.stdout
            # Find the body section (after document settings)
            body_match = re.search(r'#set\s+document\([^)]*\)[\s\S]*?#set\s+text\([^)]*\)[\s\S]*?#set\s+par\([^)]*\)[\s\S]*?#set\s+page\([^)]*\)[\s\S]*?([\s\S]*)', pandoc_output)
            if body_match:
                typst_body = body_match.group(1).strip()
            else:
                typst_body = pandoc_output
    finally:
        os.unlink(body_file)
    
    # Escape '#' characters in body text (markdown headings → Typst literals)
    typst_body = typst_body.replace('# ', '\\# ')
    typst_body = typst_body.replace('## ', '\\#\\# ')
    
    return header + typst_body


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: formal-letter-preprocess.py <input.md> [output.typst] [--compact]", file=sys.stderr)
        sys.exit(1)
    
    # Parse arguments, skip --compact flag
    compact = '--compact' in sys.argv
    args = [a for a in sys.argv[1:] if a != '--compact']
    if len(args) < 2:
        print("Usage: formal-letter-preprocess.py <input.md> [output.typst] [--compact]", file=sys.stderr)
        sys.exit(1)
    
    input_file = args[0]
    output_file = args[1] if len(args) > 1 else None
    
    with open(input_file, 'r') as f:
        content = f.read()
    
    fm, body = extract_front_matter(content)
    typst_code = generate_typst(fm, body, compact=compact)
    
    if output_file:
        with open(output_file, 'w') as f:
            f.write(typst_code)
        print(f"Generated: {output_file}", file=sys.stderr)
    else:
        print(typst_code, end='')
