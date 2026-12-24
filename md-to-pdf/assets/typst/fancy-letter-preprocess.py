#!/usr/bin/env python3
"""Pre-process markdown to generate a complete Typst fancy letter.

Extracts front matter (sender, recipient, date, subject, accent), generates
the fancy header with colored band, and converts the body through pandoc.

Usage:
    fancy-letter-preprocess.py <input.md> [output.typst]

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


def generate_typst(fm, body):
    """Generate Typst code with fancy header and pandoc-converted body."""
    sender = fm.get('sender', '')
    recipient = fm.get('recipient', '')
    date = fm.get('date', '')
    subject = fm.get('subject', '')
    accent = fm.get('accent', '#1f4e79')
    
    # Clean up sender/recipient (replace \\n with actual line breaks)
    sender = sender.replace('\\n', '\n')
    recipient = recipient.replace('\\n', '\n')
    
    header = f'''// md-to-pdf: fancy letter template (pre-processed).
// Features: colored header band, sender/recipient/date/subject, accent colors.

#set page(margin: (top: 1.7cm, bottom: 1.5cm, left: 1.2cm, right: 1.2cm))
#set text(font: ("Libertinus Serif", "PT Serif", "Times New Roman"), size: 11pt)
#set par(justify: true, first-line-indent: 0pt, spacing: 0.05em, leading: 1.15em)

// ---------- header band (top of page) ----------
#block(
  width: 100%,
  height: 1.2cm,
  fill: rgb("{accent}"),
)[
  #v(0.2cm)
  #h(0.4cm)
  #text(
    font: ("Inter", "Helvetica Neue", "Arial"),
    size: 14pt,
    weight: "semibold",
    fill: white,
  )[
  {sender}
  ]
  #h(1fr)
  #text(
    font: ("Inter", "Helvetica Neue", "Arial"),
    size: 10pt,
    fill: white.lighten(20%),
  )[
  {date}
  ]
]
#v(0.3cm)

// Sender block (left)
#block(width: 55%)[
  #text(
    font: ("Inter", "Helvetica Neue", "Arial"),
    size: 10pt,
    fill: luma(30%),
    weight: "medium",
  )[
  {sender}
  ]
]
#h(0.8cm)

// Recipient block (right)
#block(width: 45%)[
  #text(
    font: ("Inter", "Helvetica Neue", "Arial"),
    size: 10pt,
    fill: luma(30%),
  )[
  {recipient}
  ]
]
#h(1fr)

// Date
#v(0.4cm)
#text(
  font: ("Inter", "Helvetica Neue", "Arial"),
  size: 10pt,
  fill: luma(40%),
)[
  {date}
]

// Subject line (accent colored)
#v(0.4cm)
#block(
  width: 100%,
  fill: rgb("{accent}").lighten(94%),
  stroke: (left: 3pt + rgb("{accent}")),
  inset: (x: 0.3cm, y: 0.2cm),
  radius: 2pt,
)[
  #text(font: ("Inter", "Helvetica Neue", "Arial"), size: 11pt, weight: "semibold", fill: rgb("{accent}"))[
  {subject}
  ]
]

'''
    
    # Convert body through pandoc to get proper Typst syntax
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
    
    return header + typst_body


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: fancy-letter-preprocess.py <input.md> [output.typst]", file=sys.stderr)
        sys.exit(1)
    
    args = sys.argv[1:]
    if len(args) < 2:
        print("Usage: fancy-letter-preprocess.py <input.md> [output.typst]", file=sys.stderr)
        sys.exit(1)
    
    input_file = args[0]
    output_file = args[1] if len(args) > 1 else None
    
    with open(input_file, 'r') as f:
        content = f.read()
    
    fm, body = extract_front_matter(content)
    typst_code = generate_typst(fm, body)
    
    if output_file:
        with open(output_file, 'w') as f:
            f.write(typst_code)
        print(f"Generated: {output_file}", file=sys.stderr)
    else:
        print(typst_code, end='')
