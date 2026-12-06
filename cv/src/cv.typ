// --- CLI / Tinymist Inputs ---
#let lang = sys.inputs.at("lang", default: "en") // "en" | "pt-BR"
#let track = sys.inputs.at("track", default: "general") // "none" | profile stem in /cv/data/profiles/
#let strict = sys.inputs.at("strict", default: "false") == "true"

// --- Data & Profile Loading ---
#let data = yaml("/data/career.yaml")
#let profile = if track != "none" {
  yaml("/cv/data/profiles/" + track + ".yaml")
} else {
  (:)
}

// --- Static UI Labels ---
#let ui = (
  en: (
    summary: "Professional Summary",
    experience: "Experience",
    projects: "Projects",
    education: "Education",
    skills: "Technical Skills",
  ),
  pt-BR: (
    summary: "Resumo Profissional",
    experience: "Experiência",
    projects: "Projetos",
    education: "Formação Acadêmica",
    skills: "Competências Técnicas",
  ),
).at(lang)

// --- Helpers ---
// Resolves either a plain scalar or a { en, pt-BR } dictionary
#let t(val) = {
  if type(val) == dictionary {
    val.at(lang)
  } else {
    val
  }
}

// Finds an entry by ID and fails loudly on broken profile references
#let find-by-id(entries, id, kind) = {
  let found = entries.find(item => item.id == id)
  assert(
    found != none,
    message: "Profile references unknown " + kind + " id: '" + id + "'",
  )
  found
}

// Checks tag inclusion/exclusion rules from the active profile
#let matches-tags(tags) = {
  let inc = profile.at("include_tags", default: ())
  let exc = profile.at("exclude_tags", default: ())
  let has-excluded = exc.any(tag => tag in tags)
  let has-included = if inc.len() == 0 {
    true
  } else {
    inc.any(tag => tag in tags)
  }
  has-included and not has-excluded
}

// Orders items by an optional ID list in profile.order.<section>; unlisted items keep original order
#let order-entries(entries, order-ids) = {
  if order-ids.len() == 0 {
    entries
  } else {
    let prioritized = ()
    for id in order-ids {
      for item in entries {
        if item.id == id {
          prioritized.push(item)
        }
      }
    }
    let remaining = entries.filter(item => item.id not in order-ids)
    prioritized + remaining
  }
}

// Resolves a section's items from either explicit `select` or legacy `order` + tag filters
#let select-section(entries, section-name, kind, legacy-order: (), max-items: none) = {
  let cfg = profile.at(section-name, default: none)
  if cfg != none and "select" in cfg {
    cfg.select.map(spec => {
      if type(spec) == str {
        (item: find-by-id(entries, spec, kind), overrides: (:))
      } else {
        (item: find-by-id(entries, spec.id, kind), overrides: spec)
      }
    })
  } else {
    let excluded = if cfg != none { cfg.at("exclude", default: ()) } else { () }
    let order-ids = if cfg != none and "order" in cfg { cfg.order } else { legacy-order }
    let filtered = order-entries(entries, order-ids).filter(
      item => item.id not in excluded and matches-tags(item.at("tags", default: ())),
    )
    let sliced = if max-items != none and filtered.len() > max-items {
      filtered.slice(0, max-items)
    } else {
      filtered
    }
    sliced.map(item => (item: item, overrides: (:)))
  }
}

// --- Page & Typography Setup ---
#set page(
  paper: profile.at("paper", default: "a4"),
  margin: (x: 1.35cm, y: 1.25cm),
)
#set text(
  font: "Liberation Sans",
  size: 10.75pt,
  fill: rgb("#1e293b"),
  lang: if lang == "pt-BR" { "pt" } else { "en" },
)
#set par(justify: false, leading: 0.62em, spacing: 0.95em)
#set list(spacing: 0.68em, indent: 0.35em, body-indent: 0.45em)
#show link: set text(fill: rgb("#0f4c81"))

#let section-header(title) = block(
  above: 15pt,
  below: 8pt,
  sticky: true,
)[
  #text(weight: "bold", size: 11pt, tracking: 0.4pt, upper(title))
  #v(-4pt)
  #line(length: 100%, stroke: 0.6pt + rgb("#94a3b8"))
]

// --- 1. Header ---
#text(size: 16pt, weight: "bold")[#data.basics.name] \
#{
  let contact-parts = (
    t(data.basics.location),
    link(data.basics.whatsapp)[#data.basics.phone (WhatsApp)],
    link("mailto:" + data.basics.email)[#data.basics.email],
  )
  contact-parts.join(" | ")
} \
#data.basics.links.map(l => link(l.url)[#t(l.label)]).join(" • ")
#v(0pt)

// --- 2. Professional Summary ---
#section-header(ui.summary)
#{
  let prof-summary = profile.at("summary", default: none)
  if prof-summary != none {
    assert(
      lang in prof-summary,
      message: "Profile summary is missing language '" + lang + "'",
    )
    prof-summary.at(lang)
  } else {
    t(data.summary.default)
  }
}

// --- 3. Experience ---
#section-header(ui.experience)
#{
  let order-cfg = profile.at("order", default: (:))
  let exp-order = order-cfg.at("experience", default: ())
  let global-max-bullets = profile.at("max_bullets_per_role", default: none)
  let selected-exp = select-section(
    data.experience,
    "experience",
    "experience",
    legacy-order: exp-order,
  )

  for entry in selected-exp {
    let job = entry.item
    let ov = entry.overrides
    let role-label = ov.at("role", default: job.role)
    let role-max = ov.at("max_bullets", default: global-max-bullets)

    let shown-bullets = if "bullets" in ov {
      ov.bullets.map(bid => find-by-id(job.highlights, bid, "bullet in " + job.id))
    } else {
      let exc-bullets = ov.at("exclude_bullets", default: ())
      let valid-bullets = job.highlights.filter(
        b => b.id not in exc-bullets and matches-tags(b.tags),
      )
      if role-max != none and valid-bullets.len() > role-max {
        valid-bullets.slice(0, role-max)
      } else {
        valid-bullets
      }
    }

    if shown-bullets.len() > 0 {
      block(above: 0pt, below: 12pt, breakable: false)[
        #block(above: 0pt, below: 6pt)[
          *#t(role-label)* | #t(job.company) #h(1fr) #text(fill: rgb("#475569"))[_#t(job.period)_]
        ]
        #for bullet in shown-bullets [
          - #t(bullet.text)
        ]
      ]
    }
  }
}

// --- 4. Projects ---
#section-header(ui.projects)
#{
  let order-cfg = profile.at("order", default: (:))
  let proj-order = order-cfg.at("projects", default: ())
  let max-projects = profile.at(
    "max_projects",
    default: if track == "none" { none } else { 2 },
  )
  let selected-proj = select-section(
    data.projects,
    "projects",
    "project",
    legacy-order: proj-order,
    max-items: max-projects,
  )

  for entry in selected-proj {
    let proj = entry.item
    let ov = entry.overrides
    let name = ov.at("name", default: proj.name)
    let stack = ov.at("stack", default: proj.at("stack", default: ""))
    let desc = ov.at("description", default: proj.description)
    let raw-links = proj.at("links", default: ())
    let links = if raw-links.len() > 0 {
      raw-links.map(l => link(l.url)[#t(l.label)]).join(" · ")
    } else {
      none
    }
    let header-parts = ([*#t(name)*],)
    if links != none {
      header-parts.push(links)
    }
    if stack != "" {
      header-parts.push(text(fill: rgb("#475569"))[#t(stack)])
    }
    block(above: 0pt, below: 12pt, breakable: false)[
      #block(above: 0pt, below: 6pt)[#header-parts.join(" | ")]
      #t(desc)
    ]
  }
}

// --- 5. Education ---
#section-header(ui.education)
#{
  let selected-edu = select-section(data.education, "education", "education")
  for entry in selected-edu {
    let edu = entry.item
    let ov = entry.overrides
    let note = ov.at("note", default: edu.at("note", default: none))
    if "certs" in edu [
      - *#t(edu.degree)* – #edu.certs.map(c => link(c.url)[#t(c.label)]).join(", ") | _#t(edu.period)_
    ] else if note != none [
      - *#t(edu.degree)* – #t(edu.institution) | _#t(edu.period)_ | #t(note)
    ] else [
      - *#t(edu.degree)* – #t(edu.institution) | _#t(edu.period)_
    ]
  }
}

// --- 6. Technical Skills ---
#section-header(ui.skills)
#{
  let selected-skills = select-section(data.skills, "skills", "skill")
  for entry in selected-skills {
    let skill = entry.item
    let ov = entry.overrides
    let items = ov.at("items", default: skill.items)
    let raw-links = skill.at("links", default: ())
    let links = if raw-links.len() > 0 {
      raw-links.map(l => link(l.url)[#t(l.label)]).join(" · ")
    } else {
      none
    }
    if links != none [
      - *#t(skill.category):* #t(items) | #links
    ] else [
      - *#t(skill.category):* #t(items)
    ]
  }
}

// --- 7. One-Page Assertion (Strict in CLI/CI, Visual Banner in Live Preview) ---
#context {
  let pages = counter(page).final().first()
  if pages != 1 and track != "none" {
    if strict {
      assert(
        false,
        message: "CV overflow: rendered " + str(pages) + " pages (expected exactly 1).",
      )
    } else {
      place(
        top + center,
        dy: -0.9cm,
        block(
          fill: rgb("#fee2e2"),
          stroke: 1pt + rgb("#dc2626"),
          inset: (x: 8pt, y: 3pt),
          radius: 3pt,
          text(fill: rgb("#991b1b"), weight: "bold", size: 8.5pt)[
            OVERFLOW: rendered #pages pages (expected 1) — trim before building
          ],
        ),
      )
    }
  }
}
