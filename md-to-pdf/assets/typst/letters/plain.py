"""Design "plain": self-contained Typst, no packages. Body is used as written."""
import json


def s(v):
    return json.dumps(v.replace("`", ""), ensure_ascii=False)


TEMPLATE = r'''// md-to-pdf creditor letter (generated)
#set page(paper: "us-letter", margin: (x: 1in, top: 0.9in, bottom: 0.95in),
  footer: context {{
    set text(8pt, fill: luma(120))
    let n = counter(page).final().first()
    if n > 1 [ #{subject} #h(1fr) Page #counter(page).display() of #n ]
  }})
#set text(font: ("Inter", "DejaVu Sans"), size: 10.5pt, lang: "en")
#set par(leading: 0.62em, spacing: 0.95em, justify: false)
#show heading: set text(weight: "semibold")
#show heading.where(level: 1): set text(size: 12pt)
#show heading.where(level: 2): set text(size: 11pt)
#show heading: set block(above: 1.3em, below: 0.6em, sticky: true)
#set list(indent: 0.4em, body-indent: 0.6em)
#set enum(indent: 0.4em, body-indent: 0.6em)
#set table(stroke: 0.5pt + luma(190), inset: (x: 7pt, y: 5pt), fill: (x, y) => if y == 0 {{ luma(238) }})
#show table: set text(size: 10pt)
#show figure: set block(breakable: true)
#show link: underline
#show raw: set text(font: ("JetBrains Mono", "DejaVu Sans Mono"), size: 0.9em)

// markdown "____" signature line
#let horizontalrule = block(above: 2.4em, below: 0.3em, line(length: 6.5cm, stroke: 0.6pt))
#show table.cell: set align(left)
#let lines(txt) = txt.split("\n").join(linebreak())
#let sender = {sender}
#let sender_address = {sender_address}
#let sender_contact = {sender_contact}
#let recipient = {recipient}
#let date = {date}
#let delivery = {delivery}
#let subject = {subject}
#let reference = {reference}
#let case_number = {case_number}

#block(breakable: false)[
  #text(weight: "bold", size: 12pt)[#sender]
  #if sender_address != "" [ \ #lines(sender_address) ]
  #if sender_contact != "" [ \ #lines(sender_contact) ]
]
#v(1.1em)
#date
#if delivery != "" [
  #v(0.8em)
  #text(weight: "bold", size: 9.5pt, tracking: 0.04em)[#upper(delivery)]
]
#v(0.8em)
#lines(recipient)
#v(1.1em)
#block(breakable: false, width: 100%, inset: (left: 9pt, y: 3pt), stroke: (left: 2pt + luma(150)))[
  #text(weight: "bold")[Re: #subject]
  #if reference != "" [ \ #reference ]
  #if case_number != "" [ \ Bankruptcy Case No. #case_number ]
]
#v(0.6em)

{body}
'''


def render(f, parts, to_typst):
    contact = "\n".join(x for x in (f.get("sender_phone", ""), f.get("sender_email", "")) if x)
    return TEMPLATE.format(
        sender=s(f.get("sender", "")), sender_address=s(f.get("sender_address", "")),
        sender_contact=s(contact), recipient=s(f.get("recipient", "")),
        date=s(f.get("date", "")), delivery=s(f.get("delivery", "")),
        subject=s(f.get("subject", f.get("title", ""))), reference=s(f.get("reference", "")),
        case_number=s(f.get("case_number", "")), body=to_typst(parts["full"]))
