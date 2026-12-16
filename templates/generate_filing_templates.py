# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pymupdf>=1.24.3",
#     "python-docx>=1.1",
# ]
# ///
"""Generate District Consumer Commission forms or the historical Bengaluru guide."""
import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from _generator.locations import SCRIPTS, pdf_string, place_name, runs, script_of, shaped_line, tex_text
from _generator.output import check_destinations, publish


root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog="""Examples from templates/ (uv installs the script's Python dependencies):
  uv run generate_filing_templates.py --blank --output-dir ./bengaluru
  uv run generate_filing_templates.py --blank --district "New Delhi" --city "New Delhi" --state Delhi --output-dir ./delhi
  uv run generate_filing_templates.py --blank --format docx --output-dir ./word
  uv run generate_filing_templates.py --output-dir ./reference

Use the district designation of the competent Commission, not the full heading.
Each omitted location keeps its Bengaluru default. For a new jurisdiction set
district, city and state explicitly. Verification defaults to the signing city.
--format all includes a separate checklist; confirm local requirements with the registry.
Generation requires Linux, Python 3.10+, PyMuPDF, DejaVu Sans and Liberation Serif.
On Windows, run the generator under WSL.
Without uv: python -m pip install "pymupdf>=1.24.3" "python-docx>=1.1"
Only Word output requires python-docx. On Debian/Ubuntu install fonts with:
  sudo apt install fonts-dejavu-core fonts-dejavu-extra fonts-liberation fonts-noto-core
fonts-liberation2 is also supported. Noto Sans is needed for Indian scripts.
Supported scripts: Latin, """ + ", ".join(SCRIPTS.values()) + """.
Compile the .tex file with XeLaTeX; generation itself does not require XeLaTeX.""")
parser.add_argument("--blank", action="store_true",
                    help="build filing templates instead of the static Bengaluru guide")
parser.add_argument("--format", choices=("all","pdf","docx","latex"),
                    help="blank output format (default: all)")
parser.add_argument("--district", type=place_name, help="Commission district (default: Bengaluru Urban)")
parser.add_argument("--city", type=place_name, help="signing place (default: Bengaluru)")
parser.add_argument("--state", type=place_name, help="state/UT for metadata and checklist (default: Karnataka)")
parser.add_argument("--verification-place", type=place_name, help="page 7 verification place (default: signing city)")
parser.add_argument("--output-dir", type=Path, default=root, help="destination (default: script directory)")
parser.add_argument("--force", action="store_true", help="replace existing selected outputs, including manual edits")
args = parser.parse_args()
if not sys.platform.startswith("linux"):
    parser.error("generation requires Linux (use WSL on Windows)")
empty = args.blank
jurisdiction = (args.district, args.city, args.state)
if not empty and (any(jurisdiction) or args.verification_place or args.format):
    parser.error("location and format options require --blank; the guide preserves the original handout")
district = args.district or "Bengaluru Urban"
city = args.city or "Bengaluru"
state = args.state or "Karnataka"
verification = args.verification_place or city
title = f"Consumer complaint — {district}, {state} | Blank filing template"
output = args.output_dir.expanduser()
files = {"pdf": "blank-filing-fillable.pdf", "docx": "blank-filing-editable.docx",
         "latex": "blank-filing-template.tex", "checklist": "submission-checklist.md"}
if not empty:
    files = {"pdf": "filing-guide-reference.pdf"}
elif args.format and args.format != "all":
    files = {args.format: files[args.format]}
try:
    check_destinations(output, files.values(), args.force)
except OSError as exc:
    parser.error(str(exc))

try:
    import pymupdf as pdf
    if "docx" in files:
        from _generator.word import write_word
except ImportError as exc:
    parser.error(f"{exc}; run with uv or see --help for pip installation instructions")

word_pages = {}
widths = [721,738,736,708,735,778,761,737,727,693]
clean = pdf.open()
fonts = Path("/usr/share/fonts/truetype")
liberation = next((folder for folder in ("liberation", "liberation2")
                   if all((fonts / folder / f"LiberationSerif-{style}.ttf").is_file()
                          for style in ("Regular", "Bold"))), "liberation")
faces = {
    "Bold": "dejavu/DejaVuSans-Bold.ttf",
    "Normal": "dejavu/DejaVuSans.ttf",
    "Italic": "dejavu/DejaVuSans-BoldOblique.ttf",
    "Serif": f"{liberation}/LiberationSerif-Regular.ttf",
    "Strong": f"{liberation}/LiberationSerif-Bold.ttf",
}
for file in faces.values():
    if not (fonts / file).is_file():
        parser.error(f"missing {fonts / file}; install DejaVu Sans and Liberation Serif")
face = {k: pdf.Font(fontfile=str(fonts / v)) for k, v in faces.items()}
scripts = sorted({script_of(c) for c in district + city + verification if script_of(c)})
archive = pdf.Archive(str(fonts)) if scripts else None
for script in scripts:
    path = fonts / "noto" / f"NotoSans{script}-Bold.ttf"
    if not path.is_file():
        parser.error(f"missing {path}; install fonts-noto-core")
    face[script] = pdf.Font(fontfile=str(path))
for name in (district, city, verification):
    if any(not face[script_of(c) or "Bold"].has_glyph(ord(c), fallback=False)
           for c in name + name.upper()):
        parser.error(f"missing font glyph in {name!r}")
tex = [r"""% Compile from this directory: xelatex -jobname=filing blank-filing-template.tex
% Requires DejaVu Sans and Liberation Serif. All positions are in PDF points.
% Type into the last {} of each \entry. Use \\ for line breaks.
% The layout is fixed: check long entries against the next section.
\documentclass[a4paper]{article}
\usepackage{fontspec,graphicx,eso-pic}
\newfontfamily\Bold{DejaVu Sans Bold}
\newfontfamily\Normal{DejaVu Sans}
\newfontfamily\Italic{DejaVu Sans Bold Oblique}
\newfontfamily\Serif{Liberation Serif}
\newfontfamily\Strong{Liberation Serif Bold}
\pagestyle{empty}
\newcommand{\sheet}[1]{\AddToShipoutPictureBG*{\AtPageUpperLeft{%
  \setlength{\unitlength}{1bp}%
  \put(559,-34){\makebox[0pt][r]{\Bold\fontsize{13.64bp}{16bp}\selectfont\thepage}}%
  #1}}\null\clearpage}
\newcommand{\fixed}[6]{\put(#1,-#2){\resizebox{#3bp}{!}{%
  #5\fontsize{#4bp}{12bp}\selectfont #6}}}
\newcommand{\entry}[4]{\put(#1,-#2){\parbox[t]{#3bp}{%
  \Normal\fontsize{9bp}{11bp}\selectfont\raggedright #4}}}
\newcommand{\stroke}[4]{\put(#1,-#2){\rule{#3bp}{#4bp}}}
"""]
# xdvipdfmx accepts a UTF-16BE PDF string, including punctuation and Indic names.
for script in scripts:
    tex.append(rf"\newfontfamily\Place{script}[Script={script}]{{Noto Sans {script} Bold}}")
if scripts:
    tex.append(r"\XeTeXgenerateactualtext=1")
tex.extend([r"\begin{document}", rf"\special{{pdf:docinfo << /Title {pdf_string(title)} >>}}"])


def start(n):
    # Layout coordinates are measured on the 2222-pixel-high reference images.
    global p, sx, sy, page
    page = n
    word_pages[n] = {}
    if n>1:
        tex.append("}")
    tex.append(f"\n% Page {n}\n\\sheet{{")
    p = clean.new_page(width=595.276, height=841.89)
    sx, sy = p.rect.width / (widths[n-1] * 2.222), p.rect.height / 2222
    for name, file in faces.items():
        p.insert_font(fontname=name, fontfile=str(fonts / file))
    number = str(n)
    left = 559 - face["Bold"].text_length(number, fontsize=13.64)
    p.insert_text((left,34),number,fontname="Bold",fontsize=13.64)


def rule(x, y, end, bottom=None, weight=1.9):
    w = weight*sy
    b = (bottom if bottom is not None else y)*sy
    tex.append(rf"\stroke{{{x*sx-w/2:.2f}}}{{{b+w/2:.2f}}}{{{(end-x)*sx+w:.2f}}}{{{b-y*sy+w:.2f}}}")
    p.draw_line((x*sx,y*sy),(end*sx,(bottom if bottom is not None else y)*sy),
                width=weight*sy)


def text(x, y, s, width, size=29, underline=False, font="Bold", *, key=None):
    if key:
        word_pages[page].setdefault(key, []).append(s)
    escaped = tex_text(s)
    tex.append(rf"\fixed{{{x*sx:.2f}}}{{{y*sy:.2f}}}{{{width*sx:.2f}}}{{{size*sy:.2f}}}{{\{font}}}{{{escaped}}}")
    pt = pdf.Point(x*sx,y*sy)
    if any(map(script_of, s)):
        rect = pdf.Rect(pt.x-1, pt.y-size*sy, pt.x+width*sx+1, pt.y+size*sy*.4)
        shaped_line(p, rect, s, size*sy, font, faces, face, archive)
    else:
        stretch = width*sx / face[font].text_length(s, fontsize=size*sy)
        p.insert_text(pt,s,fontname=font,fontsize=size*sy,morph=(pt,pdf.Matrix(stretch,1)))
    if underline:
        rule(x,y+6,x+width,weight=2.6)


def lines(x,y,step,rows,size=29,*,key=None):
    if empty and page in (6,7) and rows[0][0].startswith("(In this"):
        label, bottom = {1243:("Introduction",1370),1464:("Transaction and facts",1810),
                         1902:("Jurisdiction",2100),285:("Relief claimed",655),
                         751:("Prayer",810)}[y]
        field(label,x,y-33,x+rows[0][1],bottom,True)
        if y==751:
            lines(x,839,44,rows[2:4],size,key="prayer_text")
        return
    for i,(s,w) in enumerate(rows):
        text(x,y+i*step,s,w,size,key=key)


def field(label,x,y,right,bottom,multi=False):
    if not empty:
        return
    tex.append(rf"\entry{{{x*sx:.2f}}}{{{y*sy+8:.2f}}}{{{(right-x)*sx:.2f}}}{{}} % {label}")
    w = pdf.Widget()
    w.field_name = f"P{page} {label}"
    w.field_label = label
    w.field_type = pdf.PDF_WIDGET_TYPE_TEXT
    w.rect = pdf.Rect(x*sx,y*sy,right*sx,bottom*sy)
    w.text_fontsize = 24*sy if multi else 0
    w.field_flags = (4096 if multi else 0) | (1 << 23)
    w.border_width = 0
    p.add_widget(w)


def blank(label,x,y,end,count,sz=30,*,key=None):
    text(x,y,"."*count,end-x,sz,key=key or label)
    field(label,x,y-(34 if label=="Age" else 41),end,y-7)


def grid(xs,ys,merged=False):
    for y in ys:
        rule(xs[0],y,xs[-1])
    for x in xs:
        rule(x,ys[int(merged and x==xs[1])],x,ys[-1])


def complaint(x,y,stop,end):
    text(x,y,"Consumer Complaint No:",stop-x-15,35,key="Complaint number")
    blank("Complaint number",stop,y,end,30,35)


def measured_width(s, size, font="Bold"):
    return sum(face[script or font].text_length(part, fontsize=size*sy)
               for script, part in runs(s)) / sx


def location_width(s, size, maximum, font="Bold"):
    natural = measured_width(s, size, font)
    if natural > maximum * 1.55:
        parser.error(f"{s!r} is too wide for page {page}; use a shorter official designation")
    return min(natural, maximum)


def heading(x,y,width,cx,second,number,parties=None):
    text(x,y,"BEFORE THE DISTRICT CONSUMER DISPUTES REDRESSAL",width,35,key="court")
    if parties:
        location = f"COMMISSION, {district.upper()}." if empty else "COMMISSIONBENGALURU URBAN."
        if empty:
            second = location_width(location,35,width)
        text(cx-second/2,y+54,location,second,35,key="court")
    else:
        text(cx-145,y+50,"COMMISSION",290,33,key="court")
        location = f"AT {district.upper()}."
        span = location_width(location,33,width) if empty else 540
        text(cx-span/2,y+100,location,span,33,key="court")
    complaint(*number)
    if parties:
        left,cy,vy,oy,w = parties
        text(left,cy,"COMPLAINANT:",w,36,key="complainant")
        text(cx-35,vy,"V/S",70,36,key="versus")
        text(left,oy,"OPPOSITE PARTY:",w+60,36,key="opponent")
        end = 1040 if page==8 else x+width-20
        field("Complainant",left+w+15,cy-40,end,cy+5)
        field("Opposite party",left+w+75,oy-40,930 if page==8 else end,oy+5)


def signature(right,y,width):
    for i,(s,f) in enumerate([("(Signature)",.415),("Complainant /Counsel /",.86),
                              ("Authorised Representative",1)]):
        text(right-width*f,y+i*41,s,width*f,28,key="signature")


def date(x,y,width):
    f = "Italic" if page==4 else "Bold"
    place = f"Place: {city.upper()}"
    text(x,y,place,location_width(place,29,780,f) if empty else width,29,font=f,key="place")
    text(x,y+42,"Date:",width*.27,29,font=f,key="Date")
    blank("Date",x+width*.30,y+42,x+width*1.07,25)


start(1)
heading(222,338,1282,858,755,(386,498,932,1330),(200,703,801,860,332))
text(759,975,"INDEX",176,47,True,key="title")
text(198,1153,"Sl.Nos.",148,36,key="columns")
text(735,1153,"Particulars",233,36,key="columns")
text(1206,1153,"Page No.",197,36,key="columns")
ys = [1208,1322,1388,1434,1492,1565,1648,1730]
grid([183,355,1197,1378],ys)
for i,(s,width) in enumerate([
    ("PROFORMA FOR FILING CONSUMER",604),("SYNOPSIS WITH DATES & EVENTS",580),
    ("MEMO OF THE PARTIES",397),("COMPLAINT WITH VERIFYING AFFIDAVIT" if empty else "COMPLIANT WITH VERIFYING AFFIDAVIT",688),
    ("LIST OF DOCUMENTS",360),("VAKALATNAMA, IF ANY",405) if empty else ("VAKALATH IF ANY",311),("IA IF ANY",160)]):
    text(198,ys[i]+29,f"{i+1}.",26,29,font="Normal")
    text(370,ys[i]+(42 if not i else 32),s,width,key=f"entry_{i}")
    field(f"Index page range {i+1}",1206,ys[i]+4,1364,min(ys[i]+46,ys[i+1]-4))
text(370,1299,"COMPLAINT",205,key="entry_0")
signature(1480,1857,447)
date(196,2010,325)

start(2)
text(454,225,"PROFORMA FOR FILING CONSUMER COMPLAINT",818,29,True,key="title")
ys = [245,352,752,1100,1326,1486,1618,1880,2098]
grid([226,1004,1520],ys,True)
complaint(399,325,945,1328)
lines(241,385,42,[("Name and address of the Complainant with",723),
                  ("telephone number(s) and e-mail:",540)],key="contact_heading")
for label,x,y,width,end in [("Name:",240,470,105,510),("Address:",240,520,144,608),
                            ("Tel:  Mobile No.    :",240,622,313,658),
                            ("Landline No. :",317,670,236,706),("E-mail :-",317,718,140,750)]:
    text(x,y,label,width,key="contacts")
    field(label,1025,y-34,1480,min(end-10,y+53 if label=="Address:" else y+12),True)
text(240,787,"Total Consideration paid",430,key="consideration")
if not empty:
    text(240,877,"“the value of the goods or services paid as",730,29,True)
    text(240,921,"consideration, exceeds 50,0000 rupees,”",700,29,True)
text(1020,813,"Total Consideration paid  :",441,key="amount_heading")
text(1020,906,"₹",20,key="amount_fields")
for label,x,y,end in [("Amount",1042,911,1320),("Page No.",1166,1010,1285),("Para No.",1160,1061,1265)]:
    if label!="Amount":
        text(1020,y-6,label,x-1024,key="amount_fields")
    rule(x,y,end)
    field(label,x,y-44,end,y-6)
if empty:
    lines(242,1134,44,[("Nature of the consumer dispute",550),("Case Category",252)],key="category")
    text(242,1362,"Project Name (housing)",414,key="project")
    text(242,1450,"Page No.",154,key="project")
    field("Project name",1035,1333,1500,1403,True)
    field("Project page number",1035,1412,1500,1458)
else:
    lines(242,1134,44,[("Nature of the consumer dispute",550),
        ("involved   (To indicate the Category)",627),("Case Category (Whether Housing,",581),
        ("Insurance, Medical, etc.)",434)])
    lines(242,1362,44,[("Project Name  (relates to a housing",615),
        ("category) (Indicate page no. where",609),("mentioned)",198)])
lines(242,1517,43,[("For Refund/Possession/return of principal",713),
    ("amount/ interest. (relates to a housing",668),("category)",172)],key="housing_relief")
subsection = "1" if empty else "I"
lines(242,1656,53,[("Please Specify Section",405)]+[(f"Section 35({subsection})({c})",275) for c in "abc"],key="sections")
lines(242,1912,43,[("If the consumer dispute relates to a",634),
    ("housing or land development project,",654),("details of the pending Consumer",575),
    ("Complaint(s), if any, in respect of the same",750),("project.",140)],key="pending")
for i,label in enumerate(["Category","Project and page","Housing relief","Section","Pending complaints"],3):
    if empty and i==4:
        continue
    field(label,1035,ys[i]+32,1500,ys[i+1]-10,True)

start(3)
ys = [204,260,445,548,725,946,1074,1200,1370,1499]
grid([191,949,1476],ys)
rows = [
    ("Similar complaints",[("Details of any pending/disposed of",580),("Consumer Complaint, if",396),
                           ("any,  involving identical question of law.",677)]),
    ("Cause of action date",[("Date of Cause of action",396)]),
    ("Delay",[("Delay, if any, computing the period of",626),
              ("limitation, from the date of the cause of",665),("action:",116)]),
    ("Condonation application",[("In case of any delay, whether any",561),
        ("application for condonation of delay in",643),("filing the Consumer Complaint is filed, is",676),
        ("attached, with Notarised affidavit",564)]),
    ("Attested copies",[("Whether the documents filed are attested",696),("true copies?",211)]),
    ("Translations",[("Whether English translations of all the",641),("documents in vernacular, are filed?",593)]),
    ("Opposite party contacts",[("Telephone Number(s) (Landline as well as",700),
        ("Mobile) and e-mail address(es) of the",620),("Opposite Party(ies):",334)]),
    ("Advocate details",[("Name, address, telephone Nos. (Landline",686),
        ("as well as Mobile) and e-mail address of",672),("the Advocate for the Complainant:",575)])]
for i,(label,content) in enumerate(rows,1):
    lines(207,ys[i]+32,42,content,key=label)
    field(label,970,ys[i]+12,1450,ys[i+1]-10,True)
text(720,1590,"VERIFICATION",247,29,True,key="title")
role = "Representative" if empty else "Representiave"
text(320,1690,f"I,   the   Complainant   /   Counsel   /   Authorised {role},   above",1172,key="verification")
lines(198,1740,49,[("mentioned, do hereby verify that the information provided herein above is",1294),
    ("true    and    complete    in    all    respects and nothing material    has    been",1294),
    ("concealed therefrom.",363)],key="verification")
signature(1492,1936,441)


def list_rows(x,y,step,left,split,right,labels):
    for i in range(5):
        base=y+i*step
        text(x,base,f"{i+1}.",26,29,font="Normal")
        text(left,base,"."*100,right-left,26,font="Normal")
        for label,a,b in zip(labels,[left,split],[split,right]):
            field(f"{label} {i+1}",a,base-49,b-5,base-10)


start(4)
heading(230,275,1224,853,724,(406,444,933,1303),(229,644,703,751,330))
text(405,868,"SYNOPSIS WITH DATES & EVENTS",878,45,True,key="title")
text(244,1035,"Sl. Nos.",157,35,key="columns")
text(501,1035,"Date",92,35,key="columns")
text(907,1035,"Events",128,35,key="columns")
list_rows(298,1103,62,429,667,1307,["Event date","Event"])
signature(1425,1522,410)
date(251,1710,294)


def memo(x,y,step,versus,op):
    if empty:
        text(x,y,"COMPLAINANT/S :",312,30,key="complainant")
        field("Complainant details",x,y+14,x+1270,versus-45,True)
        text(x,versus,"Versus",120,30,key="versus")
        text(x,versus+44,"OPPOSITE PARTY/S:",355,30,True,key="opponent")
        field("Opposite party details",x,versus+60,x+1270,1430 if page==5 else 1002,True)
        return
    lines(x,y,step,[("COMPLAINANT/S :" if page==5 else "COMPLAINANT/S:",312 if page==5 else 290),
        ("{Full name",181),("Aged about",198),("S/o or w/o...............",326),
        ("Complete address of",360),("the Complainant",287),("Mobile Number of Complainant}",551)],30)
    blank("Age",x+208,y+2*step,x+259,5)
    text(x+271,y+2*step,"Years",101,30)
    right = x+1270
    field("Full name",x+210,y+step-32,right,y+step+4)
    field("Parent or spouse",x+344,y+3*step-34,right,y+3*step+4)
    field("Address",x+390,y+4*step-32,right,y+5*step+4,True)
    field("Mobile",x+572,y+6*step-33,right,y+6*step+5)
    text(x,versus,"Versus",120,30)
    text(x,versus+44,"OPPOSITE PARTY/S:",355,30,True)
    lines(x,op,44,[("{Full name/designation/firm",476),("Complete address of",366),
        ("the opposite party/s}",367),("Represented by: authorized signatory/designation/person name."
        if page==5 else "Represented by : authorized signatory/designation/person name",1106)],30)
    field("Opposite party name",x+495,op-33,right,op+5)
    field("Opposite party address",x+390,op+12,right,op+92,True)
    field("Representative",x,op+166,right,op+192 if page==6 else op+206)


start(5)
heading(176,210,1270,814,None,(338,410,894,1293))
text(594,567,"Memo of the Parties",444,36,key="title")
memo(147,703,43,1047,1181)
signature(1511,1530,466)
date(175,1778,343)

start(6)
heading(325,125,1214,934,None,(468,325,1014,1402))
memo(275,410,40,736,825)
text(298,1060,"COMPLAINT UNDER SECTION 35 OF THE CONSUMER PROTECTION",1272,34,True,key="title")
text(859,1113,"ACT, 2019",190,34,True,key="title")
text(261,1147,"RESPECTFULLY SHOWETH:" if empty else "RESPECTFULLYSHOWETH:",493,31,key="salutation")
text(283,1191,"(1) INTRODUCTION:",362,31,key="introduction")
lines(263,1243,65,[("(In this opening paragraph the complainant should give his introduction as",1296),
    ("well as that of the opposite party/parties).",746)],31)
text(298,1416,"(2) TRANSACTION AND FACTS OF THE CASE:",789,31,key="facts")
lines(290,1464,66,[
    ("(In this paragraph complainant should describe the transaction complained",1326),
    ("of i.e. particulars and details of goods/services availed; items of goods/kind",1326),
    ("and nature of service, date of purchase of goods/availing of service; amount",1326),
    ("paid  as  price/consideration,  full  or  in  part  towards  the  goods/services;",1326),
    ("photocopies of the bill/cash memo/voucher or receipt should be attached and",1326),
    ("properly marked as Annexure-A,B, C and so forth or 1, 2, 3 and so forth).",1226)],30)
text(330,1853,"(3) CAUSE OF ACTION & JURISDICTION:",684,31,key="jurisdiction")
lines(302,1902,66,[("(In this paragraph complaint be highlighted about the cause of action arose",1314),
    ("to the complaint, territorial jurisdiction, i.e., within the local limits of District",1314),
    ("Commission, and pecuniary jurisdiction i.e., upto 50, 0000(lakhs).",1121)],30)

start(7)
text(238,228,"(4) RELIEF CLAIMED:",353,key="relief")
lines(214,285,64,[("(In this paragraph complainant should describe the nature of the relief he",1315),
    ("wants to claim i.e. for removal of defects in goods or deficiency in service;",1315),
    ("replacement with new goods; return of the price or charge etc., paid and /or",1315),
    ("compensation  on  account  of  financial  loss  or  injury  or  detriment  to  his",1315),
    ("interest occasioned by negligence of the opposite party and elucidate how",1315),
    ("you have calculated the amount of compensation claimed)",995)],30)
text(235,705,"(5) PRAYER CLAUSE:",364,30,key="prayer")
lines(215,751,44,[("(In this paragraph complainant should pray for the reliefs which complainant",1314),
    ("wants the court to grant)",433),
    ("It is, therefore, most respectfully prayed that this Hon’ble Commission may",1314),
    ("kindly    be    pleased    to",425),("reliefs)",124)],30)
blank("Reliefs requested",646,883,1287,64,key="prayer_text")
if empty:
    field("Reliefs continued",215,893,1529,965,True)
    field("Complainant name",1133,1058,1528,1099)
    text(1158,1049,"(Sign of Complainant)",370,key="complainant_signature")
else:
    text(1325,883,"(Details   of",205,30)
    lines(1133,1049,42,[("  (Sign of Complainant)",395),("(Name of Complainant)",395)])
text(217,1127,"Advocate for Complainant",445,key="advocate")
date(218,1254,338)
text(746,1424,"VERIFICATION",248,29,True,key="title")
text(217,1507,"I",12,key="verification")
blank("Verifying complainant",233,1507,628,39,key="verification")
text(632,1507,"the complainant above named, do hereby solemnly",894,key="verification")
lines(217,1570,63,[("verify that the contents of my above complaint are true and correct to my",1310),
    ("knowledge, no part of it is false and nothing material has been concealed",1305),("therein.",138)],key="verification")
text(247,1759,"Verified this",213,key="verified_on")
blank("Day",471,1759,568,10,key="verified_on")
text(571,1759,"day of",102,key="verified_on")
blank("Month",682,1759,808,13,key="verified_on")
text(811,1759,"20",40,key="verified_on")
blank("Year suffix",854,1759,911,6,key="verified_on")
verified_at = f"at {verification}."
if empty and measured_width(verified_at,29) > 605:
    text(247,1810,verified_at,location_width(verified_at,29,1260),key="verified_on")
else:
    text(921,1759,verified_at,location_width(verified_at,29,605) if empty else 225,key="verified_on")
if empty:
    text(1020,1886,"(Sign of Complainant)",360,key="verification_signature")
    field("Verification name",1020,1895,1450,1936)
else:
    lines(1020,1886,41,[("(Sign of Complainant)",360),("(Name of Complainant",370)])

start(8)
heading(193,242,1304,837,774,(353,395,915,1328),(166,558,606,663,338))
if not empty:
    pt=pdf.Point(332*sx,1333*sy)
    mark="TO BE NOTARISED"
    size=178*sy
    scale=1255*sx/face["Bold"].text_length(mark,fontsize=size)
    p.insert_text(pt,mark,fontname="Bold",fontsize=size,render_mode=1,border_width=.016,
                  morph=(pt,pdf.Matrix(scale,1)*pdf.Matrix(39)))
text(582,824,"VERIFYING AFFIDAVIT",524,40,True,key="title")
if empty:
    text(202,980,"I/We,",90,30,key="deponent_intro")
else:
    text(202,980,"We Mr. / Mrs.",218,30)
blank("Deponent",302 if empty else 423,980,1525,101)
blank("Deponent continued",203,1025,683,44,key="oath")
text(687,1025,"do hereby solemnly affirm  and state on oath as",867,30,key="oath")
text(202,1066,"follows:",140,30,key="oath")
for n,y in enumerate([1170,1360,1502],1):
    text(204,y,f"{n}.",42,41)
if empty:
    lines(255,1170,46,[("As the complainant(s) in this case, I/we know the facts and",1160),
        ("circumstances of the case and have the necessary knowledge",1200),
        ("and competence to swear to this affidavit.",811)],31,key="competence")
    text(260,1360,"I/We state that the contents of paragraphs",740,31,key="paragraphs")
else:
    lines(255,1170,46,[("I am the complainant in the present case; I am conversant with the",1298),
        ("facts and circumstances of the case. Hence I am competent to swear",1298),
        ("to this affidavit.",292)],31)
    text(260,1360,"I State that the contents in paragraph No",743,31)
blank("First paragraph",1005,1360,1122,11,key="paragraphs")
text(1134,1360,"to" if empty else "To",46,31,key="paragraphs")
blank("Last paragraph",1182,1360,1277,9,key="paragraphs")
text(1289,1360,"are true to the",257,31,key="paragraphs")
if empty:
    text(260,1406,"best of my/our knowledge, information and belief.",924,31,key="paragraphs")
    text(266,1502,"I/We state that Annexures",525,31,key="annexures")
else:
    text(260,1406,"best of our knowledge, information and belief.",828,31)
    text(266,1502,"I   state   that   the   Annexure",532,31)
blank("First annexure",800,1502,915,11,key="annexures")
text(917,1502,"to" if empty else "To",44,31,key="annexures")
blank("Last annexure",964,1502,1058,9,key="annexures")
text(1060,1502,"are   true   copies   of   their",480,31,key="annexures")
text(267,1548,"respective originals.",370,31,key="annexures")
text(206,1697,"IDENTIFIED BY ME",338,30,key="identified")
text(239,1825,"ADVOCATE",199,30,key="advocate")
date(197,1950,340)
if empty:
    text(1022,1966,"(Sign of Complainant)",361,key="signature")
    field("Deponent name",1022,1975,1450,2016)
else:
    lines(1022,1966,41,[("(Sign of Complainant)",361),("(Name of Complainant)",381)])

start(9)
heading(202,184,1239,829,725,(370,342,905,1279),(181,529,592,641,340))
text(605,806,"LIST OF DOCUMENTS",452,37,True,key="title")
text(179,905,"Sl.Nos",144,37,key="columns")
text(585,905,"Particulars",228,37,key="columns")
text(1130,905,"Page No.",187,37,key="columns")
list_rows(231,980,68,375,1110,1305,["Document","Page range"])
signature(1490,1461,457)
date(182,1699,337)

if not empty:
    start(10)
    text(207,383,"Online Filing Website:-",741,56)
    url="https://e-jagriti.gov.in"
    text(433,474,url,836,66)
    p.insert_link({"kind":pdf.LINK_URI,"from":pdf.Rect(430*sx,416*sy,1272*sx,493*sy),"uri":url})
    text(204,678,"BRING ALONG WITH YOUR FILE:",814,48,True,"Strong")
    for i,(s,width) in enumerate([
        ("1. for office 3 sets + opposite party’s (along with original)",1168),
        ("2. Postal Ack card for opposite party’s",767),
        ("3. Postal stamps of for opposite party’s",778),
        ("(Wight and distance of opposite party’s)",800),
        ("4. A4 size Envelop covers for opposite party’s",923)]):
        text(200,787+i*56,s,width,49,font="Serif")

def checklist():
    local_note = ""
    if (district.casefold(), state.casefold()) == ("bengaluru urban", "karnataka"):
        local_note = """
For Bengaluru Urban, confirm whether the original counts toward the three office
sets before printing. Plan one additional set per opposite party. Check the
registry's current instructions for notarisation, envelopes and acknowledgement
cards, and confirm postage by weight and destination.
"""
    return f"""# {district}, {state} consumer complaint — submission checklist

Keep this checklist separate from the complaint.

- [ ] Confirm the correct District Commission and its current filing requirements.
- [ ] Complete the form. Choose singular or plural affidavit wording for the deponent(s).
- [ ] Confirm notarisation requirements with the registry and have the affidavit notarised if required.
- [ ] Check signatures, dates, annexure references and page ranges against the assembled bundle.

**Online filing:** [e-Jagriti](https://e-jagriti.gov.in).

**Physical filing:** Confirm these items with the local registry before printing or buying postage:

- [ ] Original, number of office sets and copies for each opposite party.
- [ ] Postal acknowledgement cards, postage by weight and destination, and A4 envelopes.
{local_note}"""


# Finish every requested conversion before replacing any user-visible file.
output.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=output) as tmp:
    staged = Path(tmp)
    if "docx" in files:
        write_word(staged / files["docx"], title, word_pages, [label for label, _ in rows])
    if "latex" in files:
        source = f"% {title}\n" + "\n".join(tex) + "\n}\n\\end{document}\n"
        (staged / files["latex"]).write_text(source, encoding="utf-8")
    if "checklist" in files:
        (staged / files["checklist"]).write_text(checklist(), encoding="utf-8")
    if "pdf" in files:
        if empty:
            clean.set_metadata({"title": title})
        clean.subset_fonts()
        clean.save(staged / files["pdf"], garbage=4, deflate=True)
    try:
        publish(staged, output, files.values(), args.force)
    except OSError as exc:
        parser.error(f"cannot publish templates: {exc}")
    for name in files.values():
        print(output / name)
