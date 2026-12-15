"""Single source of page content. Writes
  theme/pacific-infinite/content/pages.json  (WordPress block markup, imported on theme activation)
  preview/                                   (static HTML copy for offline review)
Run: python build.py
"""
import html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "theme/pacific-infinite"
PREVIEW = ROOT / "preview"
NAME = "Pacific Infinite Technology"
TAGLINE = "Precision in Every Detail. Confidence in Every Connection."

esc = lambda s: html.escape(s, quote=False)

# ------------------------------------------------------------------ block helpers
def _j(d):
    return (" " + json.dumps(d, separators=(",", ":"))) if d else ""

def group(cls, *inner, tag="div", anchor=None):
    attrs = {}
    if tag != "div": attrs["tagName"] = tag
    attrs["className"] = cls
    attrs["layout"] = {"type": "default"}
    i = f' id="{anchor}"' if anchor else ""
    return f'<!-- wp:group{_j(attrs)} -->\n<{tag}{i} class="wp-block-group {cls}">' + "".join(inner) + f"</{tag}>\n<!-- /wp:group -->\n"

def h(level, text, cls=None):
    a = {}
    if level != 2: a["level"] = level
    if cls: a["className"] = cls
    c = "wp-block-heading" + (f" {cls}" if cls else "")
    return f'<!-- wp:heading{_j(a)} -->\n<h{level} class="{c}">{esc(text)}</h{level}>\n<!-- /wp:heading -->\n'

def p(text, cls=None, raw=False):
    a = {"className": cls} if cls else {}
    c = f' class="{cls}"' if cls else ""
    return f'<!-- wp:paragraph{_j(a)} -->\n<p{c}>{text if raw else esc(text)}</p>\n<!-- /wp:paragraph -->\n'

def ul(items, cls=None):
    a = {"className": cls} if cls else {}
    c = "wp-block-list" + (f" {cls}" if cls else "")
    li = "".join(f"<!-- wp:list-item -->\n<li>{esc(i)}</li>\n<!-- /wp:list-item -->\n" for i in items)
    return f'<!-- wp:list{_j(a)} -->\n<ul class="{c}">{li}</ul>\n<!-- /wp:list -->\n'

def img(file, alt, cls=None, caption=None, eager=False):
    a = {"sizeSlug": "full"}
    if cls: a["className"] = cls
    c = "wp-block-image size-full" + (f" {cls}" if cls else "")
    cap = f'<figcaption class="wp-element-caption">{esc(caption)}</figcaption>' if caption else ""
    return (f'<!-- wp:image{_j(a)} -->\n<figure class="{c}"><img src="{{{{THEME}}}}/assets/img/{file}" alt="{html.escape(alt)}"/>{cap}</figure>\n<!-- /wp:image -->\n')

def buttons(*btns, cls=None):
    a = {"className": cls} if cls else {}
    c = "wp-block-buttons" + (f" {cls}" if cls else "")
    out = ""
    for label, slug, style in btns:
        out += (f'<!-- wp:button {{"className":"{style}"}} -->\n<div class="wp-block-button {style}">'
                f'<a class="wp-block-button__link wp-element-button" href="{{{{URL:{slug}}}}}">{esc(label)}</a></div>\n<!-- /wp:button -->\n')
    return f'<!-- wp:buttons{_j(a)} -->\n<div class="{c}">{out}</div>\n<!-- /wp:buttons -->\n'

def short(code):
    return f"<!-- wp:shortcode -->\n[{code}]\n<!-- /wp:shortcode -->\n"

def link(label, slug):
    return f'<a href="{{{{URL:{slug}}}}}">{esc(label)}</a>'

# ------------------------------------------------------------------ section helpers
def section(mod, *inner, anchor=None):
    return group(f"pit-section {mod}".strip(), group("pit-wrap", *inner), tag="section", anchor=anchor)

def head(title, intro=None, eyebrow=None, center=True):
    parts = []
    if eyebrow: parts.append(p(eyebrow, "pit-eyebrow"))
    parts.append(h(2, title))
    if intro: parts.append(p(intro, "pit-intro"))
    return group("pit-head" + (" pit-center" if center else ""), *parts)

def hero(title, headline, photo, alt, intro=None):
    body = [short("pit_breadcrumbs"), h(1, title), p(headline, "pit-hero-sub")]
    if intro: body.append(p(intro, "pit-hero-text"))
    return group("pit-hero", img(photo, alt, "pit-hero-bg"), group("pit-wrap", *body), tag="section")

def split(text_blocks, media, mod="", reverse=False):
    return section(mod, group("pit-split" + (" pit-reverse" if reverse else ""), group("pit-col", *text_blocks), group("pit-col", media)))

def cards(cols, items, mod=""):
    return group(f"pit-grid pit-cols-{cols} {mod}".strip(), *items)

def feature(title, text):
    return group("pit-card pit-feature", h(3, title), p(text))

def photo_card(photo, alt, title, text, slug=None, label="Learn More", bullets=None, num=None):
    body = []
    if num: body.append(p(num, "pit-num"))
    body.append(h(3, title))
    body.append(p(text))
    if bullets: body.append(ul(bullets, "pit-ticks"))
    if slug: body.append(p(link(f"{label}: {title}" if label == "Learn More" else label, slug), "pit-more", raw=True))
    return group("pit-card pit-photo-card", img(photo, alt, "pit-card-img"), group("pit-card-body", *body))

def cta(title, text, label, slug="contact-us"):
    return group("pit-cta", img("photo-steel-erection-cranes.jpg", "Cranes placing structural steel on a high-rise frame", "pit-cta-bg"),
                 group("pit-wrap", h(2, title), p(text), buttons((label, slug, "is-primary"))), tag="section")

def steps(items, mod=""):
    return group(f"pit-steps {mod}".strip(), *[group("pit-step", p(f"{n:02d}", "pit-step-num"), h(3, t), p(d)) for n, (t, d) in enumerate(items, 1)])

QUALITY = [
    ("Project Review", "Review structural drawings, specifications, project requirements and client detailing standards."),
    ("3D Modeling", "Develop the structural steel model according to approved design information and agreed scope."),
    ("Internal Checking", "Review model information, member positions, connection details and drawing requirements."),
    ("Drawing Production", "Prepare fabrication shop drawings, erection drawings and associated documentation."),
    ("Final Review & Submission", "Check deliverables against applicable project requirements and submit them through the agreed process."),
]

SCOPE_NOTE = ("Scope note: our connection work is detailing and documentation based on approved engineering information. "
              "Structural engineering, connection design calculations, code certification and sealed engineering services are not part of this scope.")

# ------------------------------------------------------------------ services
SERVICES = [
 dict(slug="structural-steel-detailing", title="Structural Steel Detailing", photo="photo-commercial-steel-frame.jpg",
  alt="Multi-story commercial structural steel frame under construction",
  short="Shop, assembly and single-part drawings with material and bolt lists.",
  headline="Clear, organized detailing documentation for steel fabrication.",
  overview=["We prepare structural steel detailing documentation based on approved design information and project specifications.",
            "Drawings and lists are organized around how your shop fabricates and how your field crew erects, following the standards agreed for each project."],
  scope=["Structural steel shop drawings", "Assembly drawings", "Single-part drawings", "Material lists", "Bolt lists", "Drawing revisions"],
  caps=["Detailing to client drawing standards and templates", "US customary units, dimensions and drawing conventions", "AISC, AWS D1.1 and RCSC requirements applied when specified by the project", "Revision tracking across drawing sets", "Model-based drawing production"],
  deliverables=["Shop drawing sets", "Assembly and single-part drawings", "Material and bolt lists", "Revised drawings with revision notes"],
  bullets=["Shop drawings", "Assembly drawings", "Single-part drawings", "Material and bolt lists", "Drawing revisions"],
  software="Tekla Structures and SDS2 are used to build the model, produce drawings and generate material and bolt lists from it.",
  gallery=[("drawing-shop-sample.svg", "Illustrative beam shop drawing with dimensions and material list"), ("model-structural-frame.svg", "Illustrative 3D structural steel frame model")],
  related=["shop-erection-drawings", "3d-steel-modeling", "connection-detailing"],
  seo=("Structural Steel Detailing Services", "Structural steel shop, assembly and single-part drawings, material lists and bolt lists for US steel fabricators.")),
 dict(slug="3d-steel-modeling", title="3D Steel Modeling", photo="model-structural-frame.svg", alt="Illustrative 3D model of a structural steel frame",
  short="Structural framing, member, plate and connection component modeling.",
  headline="Detailed steel models that support fabrication and construction workflows.",
  overview=["We build 3D structural steel models from approved design information, covering framing, members, plates and connection components.",
            "The model is the basis for drawing production and coordination, so revisions are made in the model and carried through to the documents."],
  scope=["Structural framing", "Beam modeling", "Column modeling", "Plate modeling", "Steel member modeling", "Connection components", "Model revisions", "Model coordination"],
  caps=["Member-accurate framing models", "Model updates from revised design information", "Model sharing through IFC", "Use of client-specific templates where provided"],
  deliverables=["3D steel model in the agreed format", "IFC export", "Updated models after revisions", "Model views for review"],
  bullets=["Structural framing models", "Beam and column modeling", "Steel members and plates", "Model revisions", "Model coordination"],
  software="Models are built in Tekla Structures or SDS2, matched to the software environment your project requires.",
  gallery=[("model-steel-framing.svg", "Illustrative multi-level steel framing model"), ("model-platform.svg", "Illustrative steel platform model")],
  related=["structural-steel-detailing", "bim-coordination", "connection-detailing"],
  seo=("Tekla Steel Detailing Services | 3D Steel Modeling", "3D structural steel modeling in Tekla Structures and SDS2: framing, beams, columns, plates and model revisions.")),
 dict(slug="shop-erection-drawings", title="Shop & Erection Drawings", photo="photo-steel-erection-site.jpg",
  alt="Cranes erecting structural steel columns on a construction site",
  short="Fabrication drawings and erection plans, elevations and sections.",
  headline="Documentation for the fabrication shop and the field.",
  overview=["We prepare fabrication shop drawings and erection drawings that are clear to read and organized around the sequence of work.",
            "Erection plans, elevations and sections are coordinated with the piece marks on the shop drawings."],
  scope=["Fabrication shop drawings", "Erection plans", "Elevations", "Sections", "Assembly drawings", "Installation reference details"],
  caps=["Consistent piece marking between shop and field documents", "Drawing layouts to client standards", "Revision and reissue control", "US customary units where the project uses them"],
  deliverables=["Shop drawing package", "Erection plan and elevation set", "Sections and reference details", "Drawing register for the agreed submission"],
  bullets=["Fabrication shop drawings", "Erection plans", "Elevations and sections", "Assembly drawings", "Installation reference details"],
  software="Drawings are generated from the Tekla Structures or SDS2 model and then reviewed and arranged by a detailer.",
  gallery=[("drawing-erection-sample.svg", "Illustrative erection plan with gridlines and beam marks"), ("drawing-shop-sample.svg", "Illustrative beam shop drawing")],
  related=["structural-steel-detailing", "connection-detailing", "3d-steel-modeling"],
  seo=("Steel Shop and Erection Drawings", "Fabrication shop drawings and erection plans, elevations and sections for US steel fabricators and erectors.")),
 dict(slug="bim-coordination", title="BIM Coordination", photo="bim-clash-review.svg", alt="Illustrative clash review between a duct and a steel beam",
  short="IFC model exchange, model review and clash identification.",
  headline="Model-based coordination that brings potential conflicts into view.",
  overview=["We support coordination of the steel model with other disciplines through IFC exchange, model review and clash identification.",
            "Findings are communicated to your team so they can be resolved through the project's agreed coordination process."],
  scope=["IFC model exchanges", "Model reviews", "Clash identification", "Model coordination", "Multi-discipline communication", "Coordination support"],
  caps=["Import and export of IFC reference models", "Review of steel against other discipline models", "Recording of identified clashes", "Model updates after agreed resolutions"],
  deliverables=["Coordinated IFC model", "List or report of identified clashes", "Updated steel model", "Model views for coordination discussions"],
  bullets=["IFC model exchanges", "Model reviews", "Clash identification", "Multi-discipline coordination"],
  software="Tekla Structures and SDS2 models are exchanged with other disciplines using IFC.",
  gallery=[("bim-clash-review.svg", "Illustrative clash between a duct and a steel beam"), ("model-structural-frame.svg", "Illustrative steel frame model")],
  related=["3d-steel-modeling", "structural-steel-detailing", "shop-erection-drawings"],
  seo=("Structural Steel BIM Coordination", "Steel BIM coordination: IFC model exchange, model review, clash identification and multi-discipline support.")),
 dict(slug="connection-detailing", title="Connection Detailing", photo="drawing-connection-detail.svg", alt="Illustrative beam to column connection detail",
  short="Connection modeling and documentation from approved engineering information.",
  headline="Connection modeling and documentation from approved engineering information.",
  overview=["We model and document steel connections based on approved engineering information supplied for the project.",
            "Where information is missing or conflicts, we raise it with your team for direction from the responsible engineer."],
  scope=["Beam-to-column connection details", "Beam-to-beam connection details", "Base plates", "Connection plates", "Bolts", "Weld documentation", "Connection-related modeling"],
  caps=["Connection modeling in the steel model", "Plate, bolt and weld documentation", "Coordination of connection queries", "Updates when engineering information is revised"],
  deliverables=["Connection details on shop drawings", "Base plate and anchor bolt details", "Plate and bolt lists", "Weld and connection documentation"],
  bullets=["Beam-to-column connections", "Beam-to-beam connections", "Base plates", "Connection plates and bolts", "Weld and connection documentation"],
  software="Tekla Structures and SDS2 connection tools are used to model and document the approved connections.",
  gallery=[("drawing-connection-detail.svg", "Illustrative shear tab connection detail"), ("model-connection-design.svg", "Illustrative steel model showing connection points")],
  related=["structural-steel-detailing", "3d-steel-modeling", "shop-erection-drawings"],
  seo=("Steel Connection Detailing Services", "Steel connection modeling and documentation based on approved engineering information: plates, bolts, welds.")),
]
SVC = {s["slug"]: s for s in SERVICES}

def service_cards():
    return cards(3, [photo_card(s["photo"], s["alt"], s["title"], s["short"], s["slug"], bullets=s["bullets"], num=f"{i:02d}")
                     for i, s in enumerate(SERVICES, 1)])

def service_page(s):
    lists = lambda title, items: group("pit-card pit-pad", h(3, title), ul(items, "pit-ticks"))
    return "".join([
        hero(s["title"], s["headline"], "photo-high-rise-steel-frame.jpg", "Structural steel high-rise frame against the sky"),
        split([p("Service overview", "pit-eyebrow"), h(2, "What this service covers")] + [p(x) for x in s["overview"]]
              + [buttons(("Request a Quote", "contact-us", "is-primary"))], img(s["photo"], s["alt"], "pit-media")),
        section("pit-grey", head("Scope and Capabilities"), cards(3, [lists("Scope of services", s["scope"]), lists("Technical capabilities", s["caps"]), lists("Deliverables", s["deliverables"])])),
        section("", head("Visual Examples", "These graphics illustrate the type of information involved. They are not from company projects."),
                cards(2, [img(f, alt, "pit-figure", "Illustrative: " + alt.replace("Illustrative ", "")) for f, alt in s["gallery"]])),
        section("pit-navy", head("Software Workflow", s["software"]),
                steps([("Inputs", "Approved drawings, specifications and client standards."), ("Model", "Build or update the steel model."),
                       ("Check", "Review model and documents internally."), ("Deliver", "Submit in the agreed format.")], "pit-steps-4"),
                buttons(("Explore Our Technology", "technology", "is-outline"), cls="pit-center")),
        section("pit-grey", head("Related Services"), cards(3, [photo_card(r["photo"], r["alt"], r["title"], r["short"], r["slug"]) for r in (SVC[x] for x in s["related"])])),
        section("pit-tight", p(SCOPE_NOTE, "pit-note")) if s["slug"] == "connection-detailing" else "",
        cta("Need support with " + s["title"] + "?", "Send us your project scope and we will discuss how we can support it.", "Request a Quote"),
    ])

# ------------------------------------------------------------------ industries
INDUSTRIES = [
 ("photo-industrial-steel-frame.jpg", "Industrial structural steel frame under construction", "Industrial Buildings",
  "Framing for industrial facilities and the supporting steel around them.", ["Main framing models", "Shop and erection drawings", "Platforms and access steel"]),
 ("photo-commercial-steel-frame.jpg", "Commercial building structural steel frame", "Commercial Buildings",
  "Multi-story and low-rise commercial steel frames.", ["Beam and column detailing", "Connection documentation", "Multi-discipline coordination"]),
 ("photo-manufacturing-hall.jpg", "Interior of a manufacturing hall with overhead steelwork", "Manufacturing Facilities",
  "Production buildings and the steelwork that serves equipment and process areas.", ["Building frame detailing", "Equipment support steel", "Clash identification"]),
 ("photo-warehouse-frame-aerial.jpg", "Aerial view of a large warehouse steel frame", "Warehouses & Distribution Centers",
  "Large-footprint frames with repeated bays.", ["Repetitive framing and piece marking", "Erection plans", "Material and bolt lists"]),
 ("photo-platform-equipment-structure.jpg", "Steel platforms and equipment support structure with stairs", "Platforms & Structures",
  "Platforms, stairs and equipment support structures.", ["Platform and stair modeling", "Single-part and assembly drawings", "Base plate details"]),
]

def industry_cards(detail=False):
    return cards(5 if not detail else 3, [photo_card(f, alt, t, d, bullets=b if detail else None) for f, alt, t, d, b in INDUSTRIES], "" if detail else "pit-compact")

def tech_panels():
    def panel(name, file, alt, items):
        return group("pit-card pit-photo-card", img(file, alt, "pit-card-img", "Illustrative graphic, not a software screenshot"),
                     group("pit-card-body", h(3, name), p("Used for:"), ul(items, "pit-ticks")))
    return cards(2, [
        panel("Tekla Structures", "model-structural-frame.svg", "Illustrative 3D steel model",
              ["Structural steel modeling", "Steel detailing", "Drawing production", "Model-based coordination"]),
        panel("SDS2", "model-connection-design.svg", "Illustrative steel model with connection points",
              ["Steel detailing workflows", "Connection-related detailing", "Fabrication documentation"])])

# ------------------------------------------------------------------ pages
PAGES = []
def page(slug, title, menu, content, seo_title, desc, keyword=""):
    PAGES.append(dict(slug=slug, title=title, menu=menu, content=content, seo_title=seo_title, desc=desc, keyword=keyword))

# HOME
home = "".join([
    group("pit-home-hero",
        img("photo-industrial-steel-frame.jpg", "Large industrial structural steel building frame under a blue sky", "pit-hero-bg"),
        group("pit-wrap",
            p("Structural Steel Detailing & BIM Services", "pit-eyebrow"),
            h(1, "Precision in Every Detail. Confidence in Every Connection."),
            p(f"{NAME} provides professional structural steel detailing, 3D modeling, shop drawings, erection drawings, and BIM coordination services to steel fabricators and construction professionals across the United States.", "pit-lead"),
            buttons(("Request a Quote", "contact-us", "is-primary"), ("Explore Our Services", "services", "is-outline"))), tag="section"),
    group("pit-strip", group("pit-wrap", *[p(link(t, s), raw=True) for t, s in [("Structural Steel Detailing", "structural-steel-detailing"), ("3D Steel Modeling", "3d-steel-modeling"), ("Shop & Erection Drawings", "shop-erection-drawings"), ("BIM Coordination", "bim-coordination")]])),
    split([p("Who we are", "pit-eyebrow"), h(2, "Engineering Precision. Delivering Confidence."),
           p(f"At {NAME}, we understand that accurate detailing is fundamental to successful steel fabrication and construction."),
           p("We work with steel fabricators and industry professionals to provide dependable detailing support through technical expertise, advanced software solutions, and quality-focused project workflows."),
           p("Our focus is simple: precision, quality, coordination, and reliable delivery."),
           buttons(("Learn More About Us", "about-us", "is-dark"))],
          img("model-steel-framing.svg", "Illustrative 3D structural steel framing model", "pit-media")),
    section("pit-grey", head("Our Structural Steel Detailing Services", "Comprehensive detailing and BIM support designed around the practical requirements of steel fabrication and construction.", "What we do"), service_cards()),
    section("", head("A Detailing Partner Focused on Your Project Requirements", eyebrow="Why choose us"), cards(3, [
        feature("Quality-Focused Workflows", "Defined review and checking stages before deliverables are issued."),
        feature("Technical Attention to Detail", "Care with member positions, dimensions, marks and connection information."),
        feature("Dependable Project Coordination", "Work planned against the schedule agreed for your project."),
        feature("Advanced Detailing Software", "Tekla Structures and SDS2 workflows matched to project needs."),
        feature("Clear Communication", "Questions and missing information are raised early and tracked."),
        feature("Long-Term Client Partnerships", "We aim to work as an extension of your detailing team.")])),
    section("pit-navy", head("Powered by Advanced Detailing Technology", eyebrow="Technology"), tech_panels(), buttons(("Explore Our Technology", "technology", "is-primary"), cls="pit-center")),
    section("pit-grey", head("Industries We Support"), industry_cards(), buttons(("View All Industries", "industries", "is-dark"), cls="pit-center")),
    section("", head("A Structured Approach to Quality"), steps(QUALITY), buttons(("See Our Quality Process", "quality-assurance", "is-dark"), cls="pit-center")),
    section("pit-grey", head("Our Work. Our Technical Capabilities.", eyebrow="Portfolio"), short('pit_projects limit="3"')),
    cta("Have a Steel Detailing Project in Mind?", f"Let's discuss your project requirements and explore how {NAME} can support your detailing and BIM needs.", "Discuss Your Project"),
])
page("home", "Home", "Home", home, f"Structural Steel Detailing Services USA | {NAME}",
     "U.S.-focused structural steel detailing, 3D modeling, shop and erection drawings and BIM coordination for American steel fabricators.", "Structural Steel Detailing Services USA")

# ABOUT
about = "".join([
    hero(f"About {NAME}", "Engineering Precision. Delivering Confidence.", "photo-high-rise-steel-frame.jpg", "Structural steel high-rise frame against the sky"),
    split([p("Company introduction", "pit-eyebrow"), h(2, "US-focused detailing support for the American steel industry"),
           p(f"{NAME} is a structural steel detailing and BIM services company focused on supporting steel fabricators, contractors, and engineering professionals across the United States."),
           p("We specialize in structural steel detailing, 3D modeling, shop drawings, erection drawings, connection detailing, and BIM coordination."),
           p("Our approach combines technical knowledge, industry-focused workflows, and advanced detailing software to support the practical requirements of steel fabrication and construction projects.")],
          img("model-structural-frame.svg", "Illustrative 3D structural steel model", "pit-media")),
    section("pit-grey", cards(2, [
        group("pit-card pit-pad pit-accent", h(2, "Our Mission"), p("To provide accurate, dependable, and quality-focused steel detailing solutions while building lasting relationships with our clients.")),
        group("pit-card pit-pad pit-accent", h(2, "Our Vision"), p("To become a trusted structural steel detailing and BIM services partner for the US steel fabrication industry."))])),
    section("", head("Our Core Values"), cards(3, [feature(a, b) for a, b in [
        ("Precision and Attention to Detail", "Dimensions, marks and materials matter in every drawing."),
        ("Commitment to Quality", "Checking is part of the workflow, not an afterthought."),
        ("Reliable Project Delivery", "We plan work around agreed schedules."),
        ("Transparent Communication", "Status, queries and changes are shared openly."),
        ("Continuous Technical Improvement", "We keep refining our methods and software skills."),
        ("Long-Term Client Partnerships", "We value working relationships that last beyond one project.")]])),
    section("pit-navy", head("Our Approach", "Successful detailing requires clear communication, coordination, attention to detail, and an understanding of fabrication and erection requirements."),
            steps([("Understand", "Learn your standards, software environment and schedule."), ("Coordinate", "Agree scope, inputs and communication channels."),
                   ("Detail", "Model and draw to the agreed requirements."), ("Support", "Respond to review comments and revisions.")], "pit-steps-4")),
    section("", head("Our Commitment", "We aim to work as an extension of our clients' operations, understanding their project requirements, fabrication standards, schedules, and documentation procedures, and treating project information with care.")),
    cta("Let's Discuss Your Project", "Tell us about your detailing requirements.", "Discuss a Project"),
])
page("about-us", "About Us", "About Us", about, f"Structural Steel Detailing Company Serving the US | {NAME}",
     f"{NAME} is a structural steel detailing and BIM services company supporting US fabricators, contractors and engineers.", "Steel Detailing Company")

# SERVICES
rows = []
for i, s in enumerate(SERVICES):
    text = [p(f"{i+1:02d}", "pit-num"), h(2, s["title"]), p(s["overview"][0]),
            group("pit-two", group("pit-col", h(3, "Scope"), ul(s["scope"], "pit-ticks")), group("pit-col", h(3, "Capabilities and deliverables"), ul(s["caps"][:2] + s["deliverables"][:3], "pit-ticks"))),
            p("<strong>Software:</strong> " + esc(s["software"]), raw=True),
            p("<strong>Related:</strong> " + " · ".join(link(SVC[r]["title"], r) for r in s["related"]), raw=True),
            buttons((f"View {s['title']}", s["slug"], "is-dark"), ("Request a Quote", "contact-us", "is-primary"))]
    rows.append(split(text, img(s["photo"], s["alt"], "pit-media"), "pit-grey" if i % 2 else "", reverse=bool(i % 2)))
services = "".join([
    hero("Structural Steel Detailing & BIM Services", "Comprehensive Detailing Support for Steel Fabrication.", "photo-industrial-steel-frame.jpg", "Industrial structural steel frame under construction"),
    *rows, cta("Not Sure Which Service You Need?", "Describe your project and we will help define the scope.", "Request a Quote")])
page("services", "Our Services", "Services", services, f"Structural Steel Detailing Services | {NAME}",
     "Structural steel detailing, 3D modeling, shop and erection drawings, BIM coordination and connection detailing for US projects.", "Structural Steel Detailing Services")

for s in SERVICES:
    page(s["slug"], s["title"], s["title"], service_page(s), f"{s['seo'][0]} | {NAME}", s["seo"][1], s["seo"][0].split(" | ")[0])

# TECHNOLOGY
technology = "".join([
    hero("Technology & Engineering", "Advanced Technology. Smarter Detailing Workflows.", "photo-high-rise-steel-frame.jpg", "Structural steel high-rise frame"),
    section("", head("Tekla Structures and SDS2", "We use two established steel detailing platforms and match the workflow to your project."), tech_panels()),
    section("pit-grey", head("Software Capabilities"), cards(3, [
        feature("Modeling", "Framing, members, plates and connection components in a single model."),
        feature("Drawing Output", "Shop, assembly, single-part and erection drawings generated from the model."),
        feature("Lists and Exchange", "Material and bolt lists, and IFC exchange for coordination.")])),
    section("", head("Model Views", "Illustrative graphics only. Genuine screenshots will be added here as they are approved for publication."), cards(3, [
        img("model-steel-framing.svg", "Illustrative framing model", "pit-figure", "Illustrative: framing model"),
        img("model-platform.svg", "Illustrative platform model", "pit-figure", "Illustrative: platform model"),
        img("bim-clash-review.svg", "Illustrative clash review", "pit-figure", "Illustrative: clash review")])),
    section("pit-grey", head("Drawing Samples", "Simplified illustrations, not construction documents or company project drawings."), cards(3, [
        img("drawing-shop-sample.svg", "Illustrative shop drawing", "pit-figure", "Illustrative: shop drawing"),
        img("drawing-erection-sample.svg", "Illustrative erection plan", "pit-figure", "Illustrative: erection plan"),
        img("drawing-connection-detail.svg", "Illustrative connection detail", "pit-figure", "Illustrative: connection detail")])),
    section("pit-navy", head("Detailing Workflow"), steps([("Model", "Build the steel model from approved information."), ("Detail", "Add connection information and produce drawings."),
                                                        ("Check", "Review the model and documents."), ("Deliver", "Issue in the agreed format.")], "pit-steps-4")),
    section("", head("Project-Specific Standards and Deliverable Formats", "We adapt to client-specific software environments, drawing standards, templates, project specifications, and delivery requirements. Tell us your preferred formats when you enquire.")),
    cta("Working in Tekla Structures or SDS2?", "Tell us about your software environment and standards.", "Request a Quote"),
])
page("technology", "Technology", "Technology", technology, f"SDS2 and Tekla Detailing | {NAME}",
     "Steel detailing with Tekla Structures and SDS2: modeling, drawing production, connection-related detailing and fabrication documentation.", "SDS2 and Tekla Detailing")

# INDUSTRIES
industries = "".join([
    hero("Industries We Support", "Structural Steel Detailing for Diverse Project Requirements.", "photo-industrial-steel-frame.jpg", "Industrial structural steel frame"),
    section("", head("Where Our Detailing Applies", "We tailor our detailing approach to each project's design information, fabrication requirements, coordination needs, and delivery schedule."), industry_cards(True),
            p("Photographs show example structure types. They are not company projects.", "pit-note")),
    cta("Partner With Us for Your Next Project", "Tell us about the structure you are detailing.", "Request a Quote"),
])
page("industries", "Industries", "Industries", industries, f"Industrial and Commercial Steel Detailing | {NAME}",
     "Steel detailing and BIM support for industrial, commercial, manufacturing, warehouse and platform structures in the United States.", "Industrial Steel Detailing")

# PROJECTS
projects = "".join([
    hero("Our Projects", "Our Work. Our Technical Capabilities.", "photo-commercial-steel-frame.jpg", "Commercial structural steel frame"),
    section("", head("Project Portfolio", "Case studies are published only with client approval."), short('pit_projects filters="1"')),
    cta("Let's Build Together", "Discuss the scope of your next project with us.", "Discuss Your Project"),
])
page("projects", "Our Projects", "Projects", projects, f"Steel Detailing Project Portfolio | {NAME}",
     f"Approved structural steel detailing case studies from {NAME}.", "Steel Detailing Projects")

# QUALITY
quality = "".join([
    hero("Quality Assurance", "Quality Is Built Into Every Detail.", "photo-industrial-steel-frame.jpg", "Industrial structural steel frame under construction"),
    section("", head("Our Quality Workflow", f"At {NAME}, quality is an integral part of our detailing workflow. We follow a structured project review and checking process to support accurate, consistent, and coordinated detailing deliverables."), steps(QUALITY)),
    section("", head("US Project Standards", "We work from the contract documents and client standards for each project. When specified, our modeling and documentation can account for applicable American standards and conventions, including AISC 360, AWS D1.1, RCSC specifications and IBC provisions."),
            p("Standards are applied as project requirements, not as engineering certification. Sealed design, connection calculations and code interpretation remain the responsibility of the licensed engineer of record.", "pit-note")),
    section("pit-grey", head("Quality Principles"), cards(3, [
        feature("Work From Approved Information", "Inputs and revisions are confirmed before they are detailed."),
        feature("Check Before Issue", "Deliverables are reviewed before they leave us."),
        feature("Record Changes", "Revisions are identified so your team can follow them.")])),
    split([h(2, "Drawing Review Approach"), ul(["Dimensions and member positions against the model and design drawings", "Piece marks and material information",
           "Bolt, plate and weld information against approved details", "Client drawing standards and title blocks"], "pit-ticks")],
          img("drawing-shop-sample.svg", "Illustrative shop drawing under review", "pit-media")),
    section("pit-grey", cards(2, [
        group("pit-card pit-pad", h(2, "Coordination Approach"), p("We agree communication channels at the start, raise queries with the information needed to answer them, and track open items until they are resolved.")),
        group("pit-card pit-pad", h(2, "Documentation Process"), p("Deliverables are organized by submission, with revision identification, in the formats and naming convention agreed for the project."))])),
    cta("Put Our Process to Work", "Share your standards and quality requirements with us.", "Request a Quote"),
])
page("quality-assurance", "Quality Assurance", "Quality", quality, f"Steel Detailing Quality Assurance Process | {NAME}",
     "Our five-stage detailing workflow: project review, 3D modeling, internal checking, drawing production and final review.", "Steel Detailing Quality Assurance")

# CAREERS
careers = "".join([
    hero("Careers", f"Build Your Future With {NAME}.", "photo-steel-erection-site.jpg", "Structural steel erection site"),
    split([h(2, "Engineering and detailing opportunities"), p("We are interested in hearing from people who care about accurate steel detailing and clear communication with clients."),
           h(3, "Role categories"), ul(["Tekla Detailer", "SDS2 Detailer", "Structural Steel Modeler", "BIM Coordinator"], "pit-ticks"),
           h(3, "Relevant technical skills"), ul(["Tekla Structures or SDS2", "Reading structural and architectural drawings", "Shop and erection drawing preparation", "IFC and model coordination", "Clear written English"], "pit-ticks")],
          img("model-steel-framing.svg", "Illustrative structural steel model", "pit-media")),
    section("pit-grey", head("Current Vacancies", "We are not currently listing open positions. You may submit your profile for consideration when relevant opportunities become available.")),
    section("", head("Submit Your Profile"), group("pit-narrow", short("pit_career_form")), anchor="apply"),
])
page("careers", "Careers", "Careers", careers, f"Steel Detailing Careers | {NAME}",
     "Submit your profile for Tekla, SDS2, steel modeling and BIM coordination roles.", "Steel Detailing Careers")

# CONTACT
contact = "".join([
    hero("Contact Us", "Let's Discuss Your Next Steel Detailing Project.", "photo-warehouse-frame-aerial.jpg", "Aerial view of a warehouse steel frame"),
    section("", group("pit-contact",
        group("pit-col", h(2, "Looking for reliable structural steel detailing support?"),
              p(f"Whether you need assistance with a new project, additional detailing capacity, or ongoing fabrication documentation, {NAME} is ready to discuss your requirements."),
              short("pit_contact_details"),
              p("Please do not email confidential drawings unprotected. Use the secure attachment field, or include a protected file-sharing link in your project description.", "pit-note")),
        group("pit-col pit-card pit-pad", h(2, "Project Enquiry Form"), short("pit_contact_form"))), anchor="enquiry"),
])
page("contact-us", "Contact Us", "Contact", contact, f"Outsourced Steel Detailing Services | {NAME}",
     f"Contact {NAME} about outsourced structural steel detailing, shop drawings and BIM coordination for US projects.", "Outsourced Steel Detailing Services")

# LEGAL
def legal(title, sections):
    body = [p("Draft for review. Confirm that this text matches your actual business practices, and have it reviewed for the applicable jurisdiction, before publishing.", "pit-note")]
    for t, paras in sections:
        body.append(h(2, t))
        body += [p(x) for x in paras]
    return group("pit-hero pit-hero-plain", group("pit-wrap", short("pit_breadcrumbs"), h(1, title)), tag="section") + section("", group("pit-prose", *body))

page("privacy-policy", "Privacy Policy", "Privacy Policy", legal("Privacy Policy", [
    ("Who we are", [f"This website is operated by {NAME}, serving clients throughout the United States. [Add registered business details, operating address and a privacy contact.]"]),
    ("Information we collect", ["When you submit an enquiry or job application we collect the details you enter, such as name, company, email, phone number, location, project description and any files you attach.",
                               "The website's server and security tools may record technical information such as IP address, browser type and pages visited."]),
    ("How we use it", ["We use this information to respond to your enquiry or application, to prepare quotations, to protect the website from spam and abuse, and to meet legal obligations. We do not sell personal information."]),
    ("Project files", ["Files you upload are stored in a restricted folder and are available only to authorized administrators. We use them to assess and carry out your request."]),
    ("Cookies, analytics and fonts", ["WordPress uses essential cookies for logged-in users. If analytics is enabled, Google Analytics sets cookies to measure traffic. Fonts are loaded from Google Fonts, which receives your IP address when pages load."]),
    ("Retention and your choices", ["[State how long enquiries, applications and files are kept.] You may ask us to access, correct or delete your information by contacting us."]),
    ("Changes", ["We may update this policy. [Add effective date.]"])]), f"Privacy Policy | {NAME}", f"How {NAME} handles enquiry, application and website data.")

credits = json.loads((THEME / "assets/img/credits.json").read_text(encoding="utf-8"))
terms = legal("Terms & Conditions", [
    ("Use of this website", [f"The content on this website is general information about the services of {NAME}. It is not an offer or a contract."]),
    ("Services and quotations", ["Services are provided only under a written agreement that defines scope, deliverables, schedule, fees and responsibilities."]),
    ("Engineering scope", ["Detailing and documentation are based on approved information supplied for each project. Nothing on this website offers sealed engineering, connection design calculations or code certification."]),
    ("Intellectual property", ["Website text and graphics belong to us or their respective owners. Tekla Structures and SDS2 are trademarks of their owners; mentioning them does not imply endorsement."]),
    ("Files you submit", ["Send only files you are authorized to share."]),
    ("Liability and governing law", ["[To be completed with legal advice, including the governing jurisdiction.]"])])
cl = "".join(f'<!-- wp:list-item -->\n<li><a href="{html.escape(c["source"])}">{esc(c["title"])}</a> by {esc(c["artist"])}, {esc(c["licence"])} (resized and cropped)</li>\n<!-- /wp:list-item -->\n' for c in credits)
terms += section("pit-grey", group("pit-prose", h(2, "Image Credits"), p("Photographs are illustrative and do not show company projects. Source: Wikimedia Commons."),
                 f'<!-- wp:list -->\n<ul class="wp-block-list">{cl}</ul>\n<!-- /wp:list -->\n'), anchor="image-credits")
page("terms-and-conditions", "Terms & Conditions", "Terms & Conditions", terms, f"Terms & Conditions | {NAME}", f"Terms for using the {NAME} website.")

(THEME / "content").mkdir(exist_ok=True)
(THEME / "content/pages.json").write_text(json.dumps(PAGES, indent=1), encoding="utf-8")

# ------------------------------------------------------------------ static preview
FIELD = lambda label, req=False, kind="text", opts=(): (
    f'<p class="pit-field{" pit-full" if kind in ("textarea", "checks", "file") else ""}"><label>{label}{" *" if req else ""}</label>' + (
        "<textarea rows='5'></textarea>" if kind == "textarea" else
        "<select><option>Select</option>" + "".join(f"<option>{o}</option>" for o in opts) + "</select>" if kind == "select" else
        "<span class='pit-checks'>" + "".join(f"<label><input type='checkbox'> {o}</label>" for o in opts) + "</span>" if kind == "checks" else
        f"<input type='{kind}'>") + "</p>")
def form(fields, button):
    return ('<form class="pit-form" onsubmit="this.querySelector(\'.pit-msg\').hidden=false;return false">' + "".join(fields)
            + f'<p class="pit-full"><button class="pit-btn" type="submit">{button}</button></p>'
            + '<p class="pit-msg pit-full" role="status" hidden>Preview only: forms send after the theme is installed in WordPress.</p></form>')
ENQUIRY = form([FIELD("Full name", 1), FIELD("Company name", 1), FIELD("Business email", 1, "email"), FIELD("Phone number", 0, "tel"), FIELD("Project state", 1),
    FIELD("ZIP code", 0),
    FIELD("Project type", 1, "select", ["Industrial", "Commercial", "Manufacturing", "Warehouse", "Platform / Structure", "Other"]),
    FIELD("Required services", 1, "checks", [s["title"] for s in SERVICES]), FIELD("Software preference", 0, "select", ["Tekla Structures", "SDS2", "Other / To Be Discussed"]),
    FIELD("Expected project start date", 0, "date"), FIELD("Project description", 1, "textarea"), FIELD("Project file (secure)", 0, "file")], "Submit Enquiry")
CAREER = form([FIELD("Full name", 1), FIELD("Email", 1, "email"), FIELD("Phone", 0, "tel"),
    FIELD("Position of interest", 1, "select", ["Tekla Detailer", "SDS2 Detailer", "Structural Steel Modeler", "BIM Coordinator", "Other"]),
    FIELD("Experience summary", 1, "textarea"), FIELD("Resume", 1, "file"), FIELD("Message", 0, "textarea")], "Submit Profile")
DETAILS = ('<ul class="pit-details"><li><strong>Company</strong>' + NAME + '</li><li><strong>Business email</strong><em>[To be added]</em></li><li><strong>US business phone</strong><em>+1 (___) ___-____</em></li>'
           '<li><strong>Service area</strong>United States</li><li><strong>Business hours</strong>Monday-Friday, 8:00 AM-5:00 PM CT</li><li><strong>LinkedIn</strong><em>[To be added]</em></li></ul>')
EMPTY = ('<div class="pit-empty"><h3>Approved case studies will appear here</h3><p>We publish project work only with client permission. '
         'Contact us to discuss capabilities relevant to your project.</p></div>')

def url(slug, depth):
    up = "../" * depth
    return up + "index.html" if slug == "home" else f"{up}{slug}/index.html"

MENU = ["home", "about-us", "services", "technology", "industries", "projects", "quality-assurance", "careers", "contact-us"]

def chrome(current, depth):
    by = {x["slug"]: x for x in PAGES}
    items = ""
    for slug in MENU:
        cur = ' aria-current="page"' if slug == current or (slug == "services" and current in SVC) else ""
        cls = "menu-item" + (" current-menu-item" if cur else "")
        sub = ""
        if slug == "services":
            cls += " menu-item-has-children"
            sub = '<ul class="sub-menu">' + "".join(f'<li class="menu-item"><a href="{url(s["slug"], depth)}">{esc(s["title"])}</a></li>' for s in SERVICES) + "</ul>"
        items += f'<li class="{cls}"><a href="{url(slug, depth)}"{cur}>{by[slug]["menu"]}</a>{sub}</li>'
    asset = "../" * depth + "assets"
    brand = lambda f: (f'<a class="pit-brand" href="{url("home", depth)}"><img src="{asset}/img/{f}" alt="" width="52" height="46">'
                       f'<span><b>PACIFIC INFINITE</b><small>TECHNOLOGY</small></span></a>')
    header = (f'<a class="pit-skip" href="#main">Skip to content</a><header class="pit-header"><div class="pit-wrap">{brand("logo-mark.png")}'
              f'<button class="pit-burger" aria-expanded="false" aria-controls="pit-nav" aria-label="Menu"><span></span><span></span><span></span></button>'
              f'<nav id="pit-nav" class="pit-nav" aria-label="Main"><ul>{items}</ul><a class="pit-btn" href="{url("contact-us", depth)}">Request a Quote</a></nav></div></header>')
    li = lambda pairs: "".join(f'<li><a href="{url(s, depth)}">{esc(t)}</a></li>' for t, s in pairs)
    footer = (f'<footer class="pit-footer"><div class="pit-wrap pit-footer-grid"><div>{brand("logo-mark-light.png")}<p>Structural steel detailing and BIM services for steel fabricators, contractors and engineering professionals across the United States.</p></div>'
              f'<div><h2>Quick Links</h2><ul>{li([("About Us","about-us"),("Technology","technology"),("Industries","industries"),("Projects","projects"),("Quality","quality-assurance"),("Careers","careers")])}</ul></div>'
              f'<div><h2>Our Services</h2><ul>{li([(s["title"], s["slug"]) for s in SERVICES])}</ul></div>'
              f'<div><h2>Contact</h2><ul><li>Email: [To be added]</li><li>US Phone: +1 (___) ___-____</li><li>Serving the United States</li><li>LinkedIn: [To be added]</li></ul></div></div>'
              f'<div class="pit-wrap pit-legal"><span>© 2026 {NAME}. All rights reserved.</span><span><a href="{url("privacy-policy", depth)}">Privacy Policy</a> <a href="{url("terms-and-conditions", depth)}">Terms &amp; Conditions</a> <a href="{url("terms-and-conditions", depth)}#image-credits">Image Credits</a></span></div></footer>'
              '<button class="pit-top" aria-label="Back to top" hidden>↑</button>')
    return header, footer

def render(pg):
    depth = 0 if pg["slug"] == "home" else 1
    body = re.sub(r"<!-- /?wp:.*?-->\n?", "", pg["content"])
    crumbs = f'<nav class="pit-crumbs" aria-label="Breadcrumb"><a href="{url("home", depth)}">Home</a> <span>›</span> '
    if pg["slug"] in SVC: crumbs += f'<a href="{url("services", depth)}">Services</a> <span>›</span> '
    crumbs += f'<span aria-current="page">{esc(pg["title"])}</span></nav>'
    filters = ('<div class="pit-filters">' + "".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>'
               for i, t in enumerate(["All", "Industrial", "Commercial", "Manufacturing", "Warehouses", "Platforms &amp; Structures"])) + "</div>")
    for code, out in [("[pit_breadcrumbs]", crumbs), ('[pit_projects limit="3"]', EMPTY), ('[pit_projects filters="1"]', filters + EMPTY),
                      ("[pit_contact_form]", ENQUIRY), ("[pit_career_form]", CAREER), ("[pit_contact_details]", DETAILS)]:
        body = body.replace(code, out)
    body = body.replace("{{THEME}}/assets", "../" * depth + "assets")
    body = re.sub(r"\{\{URL:([a-z0-9-]+)\}\}", lambda m: url(m[1], depth), body)
    body = body.replace("<img ", '<img loading="lazy" ')
    body = re.sub(r'(class="wp-block-image[^"]*pit-hero-bg"><img )loading="lazy" ', r"\1", body)
    header, footer = chrome(pg["slug"], depth)
    up = "../" * depth
    return ('<!doctype html><html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(pg["seo_title"])}</title><meta name="description" content="{html.escape(pg["desc"])}">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Montserrat:wght@600;700;800&display=swap" rel="stylesheet">'
            f'<link rel="stylesheet" href="{up}assets/css/site.css"></head><body>{header}<main id="main" class="pit-page">{body}</main>{footer}<script src="{up}assets/js/site.js"></script></body></html>')

shutil.rmtree(PREVIEW, ignore_errors=True)
shutil.copytree(THEME / "assets", PREVIEW / "assets")
for pg in PAGES:
    d = PREVIEW if pg["slug"] == "home" else PREVIEW / pg["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(render(pg), encoding="utf-8")
shutil.make_archive(str(ROOT / "pacific-infinite-theme"), "zip", THEME.parent, THEME.name)
print(len(PAGES), "pages built")
