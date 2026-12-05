+++
title = "Portfolio"
template = "index.html"
[extra]
name = "Lucas Rollin Ferreira"
tagline = "Desenvolvedor Full-Stack · Analista de Dados · Engenheiro Civil"
avatar = "/img/headshot.png"
location = "Florianópolis, Santa Catarina, Brasil"
graduation_title = "Bacharel em Engenharia Civil · UFSC"
graduation_year = "2024"
about_paragraphs = [ "Comecei como engenheiro civil, e essa base ainda guia a forma como construo software: entender o processo, identificar onde se perde tempo e automatizar. O objetivo é sempre entregar uma ferramenta usada no dia a dia, seja um algoritmo de cronograma para obras ou uma plataforma em produção em uma agência reguladora.", "Escolho a arquitetura de acordo com o problema: <span class=\"tech\">Django</span> e <span class=\"tech\">HTMX</span> para plataformas internas, um pipeline em <span class=\"tech\">Python</span> alimentando um site estático em <span class=\"tech\">Astro</span> quando não há necessidade de servidor, e um frontend em <span class=\"tech\">React</span> + <span class=\"tech\">TypeScript</span> sobre uma API desacoplada quando a interface é um produto por si só. Veja <a href=\"#projects\" class=\"link-custom\">os projetos abaixo</a>."]
[[extra.languages]]
name = "Inglês"
level = "C2"

[[extra.languages]]
name = "Português"
level = "Nativo"

[[extra.social]]
platform = "github"
url = "https://github.com/lucas-rollin"

[[extra.social]]
platform = "linkedin"
url = "https://www.linkedin.com/in/lucas-rollin-ferreira"

[[extra.social]]
platform = "email"
url = "mailto:lucasrollinferreira@gmail.com"

[[extra.experience]]
url = "https://www.aresc.sc.gov.br/"
date = "DEZ 2024 — PRESENTE"
title = "Engenheiro Civil · ARESC"
description = "Lidero o módulo de Ouvidoria de uma aplicação web modular para uma agência reguladora e automatizo rotinas de dados, reduzindo o tempo operacional em 40%. Também desenvolvo dashboards em Power BI."
tags = [ "Python", "Django", "HTMX", "Alpine.js", "Tailwind CSS", "Power BI", "Apps Script"]

[[extra.experience]]
url = "https://lucas-rollin.github.io/"
date = "NOV 2024 — FEV 2026"
title = "Desenvolvedor Full-Stack e Orçamentista | Freelance"
description = "Desenvolvi o Costplan, aplicação de orçamento para engenharia civil, e entreguei dashboards e automações para clientes de diversos segmentos."
tags = [ "Python", "Django", "HTMX", "Alpine.js", "SQL", "Power BI", "Orçamento"]

[[extra.experience]]
url = "https://www.scgas.com.br/"
date = "SET 2023 — JUL 2024"
title = "Estagiário de Planejamento e Inteligência de Mercado · SCGÁS"
description = "Criei dashboards em Power BI para a carteira de projetos de gás canalizado, mapeei processos em BPMN e usei QGIS para identificar clientes potenciais."
tags = [ "Power BI", "Excel Avançado", "QGIS", "BPMN"]

[[extra.experience]]
url = "https://www.dacampos.com.br/"
date = "ABR 2022 — JUL 2023"
title = "Estagiário de Planejamento e Engenharia Civil · D'Campos Construtora"
description = "Acompanhei prazo, qualidade e quantitativos de 4 obras verticais (~12.000 m²), com cronogramas no MS Project, controle no Sienge e fichas de verificação (FVS)."
tags = [ "MS Project", "Excel Avançado", "Sienge ERP", "AutoCAD", "Gestão da Qualidade"]

[[extra.education]]
institution = "Centro Universitário Internacional UNINTER"
url = "https://www.uninter.com/graduacao/a-distancia/tecnologia-em-analise-e-desenvolvimento-de-sistemas/"
degree = "Tecnologia em Análise e Desenvolvimento de Sistemas"
date = "2025 — 2028"
description = "Bolsa integral (100%) por desempenho no ENEM."
logo = "/img/education/uninter.png"

[[extra.education]]
institution = "Harvard University"
url = "https://cs50.harvard.edu/x/"
degree = "CS50 — Cursos em Ciência de Computação"
date = "JUL 2024 — DEZ 2024"
description = "5 certificações concluídas: CS50x, CS50 Python, CS50 SQL, CS50 Web e CS50 AI."
logo = "/img/education/harvard.png"

[[extra.education]]
institution = "Universidade Federal de Santa Catarina (UFSC)"
url = "https://ufsc.br/"
degree = "Bacharelado em Engenharia Civil"
date = "2017 — 2024"
description = "IAP: 8,8/10,0."
logo = "/img/education/ufsc.png"

[[extra.projects]]
title = "Rota Energética"
description = "Simulador interativo de transição energética para frotas pesadas no Brasil, comparando Custo Total de Propriedade (TCO) e emissões entre diesel, GNV, biometano e elétrico, com pipeline de dados em Python/Polars e visualizações em React e ECharts."
url = "https://lucas-rollin.github.io/rota-energetica/"
tags = [ "React", "TypeScript", "Astro", "Python", "Polars", "ECharts"]
[[extra.projects.media]]
type = "image"
src = "/img/projects/rota-energetica.png"
alt = "Interface do simulador de TCO do Rota Energética exibindo cartões de KPIs, controles deslizantes de parâmetros da frota e gráfico de composição do TCO em 5 anos."
caption = "Simulador de TCO em 5 anos com controles interativos e cartões de KPIs"


[[extra.projects]]
title = "django-htmx-nav"
description = "Uma biblioteca de navegação para Django + HTMX que permite atualizações parciais declarativas e orientadas pelo servidor, com um benchmark interativo comparando 8 abordagens arquiteturais e um guia completo sobre padrões de navegação com HTMX."
url = "https://lucas-rollin.github.io/django-htmx-nav/"
tags = [ "Python", "Django", "HTMX", "Alpine.js", "CI/CD"]
[[extra.projects.media]]
type = "image"
src = "/img/projects/django-htmx-nav.png"
alt = "Prévia social do django-htmx-nav, destacando uma biblioteca Python para navegação orientada ao servidor com HTMX em Django, acompanhada de trecho de código e comando de instalação."
caption = "Biblioteca Python para navegação fluida orientada ao servidor com Django e HTMX"


[[extra.projects]]
title = "Dashboard da Conta Gráfica do Gás"
description = "Painel público em Power BI para a ARESC acompanhar o Índice de Reajuste do Preço do Gás e do Transporte (IRPGT) e o saldo da conta gráfica, conforme a Resolução nº 73/2016."
url = "https://aresc.sc.gov.br/conta-grafica-power-bi/"
tags = [ "Power BI", "DAX", "Power Query", "Setor Público"]
[[extra.projects.media]]
type = "image"
src = "/img/projects/conta-grafica.png"
alt = "Painel Power BI com a evolução do IRPGT, o saldo da conta gráfica e indicadores relacionados."
caption = "Painel público de acompanhamento do IRPGT e do saldo da conta gráfica"


[[extra.projects]]
title = "Costplan"
description = "Plataforma de estimativa de custos freelance para redes de distribuição de gás, desenvolvida a partir do meu projeto final do CS50W. O link direciona para a base em código aberto. Reconstruída com HTMX e Alpine.js após entender os limites de uma SPA em JavaScript puro no projeto final."
url = "https://github.com/lucas-rollin/costplan-core"
tags = [ "Python", "Django", "HTMX", "Alpine.js", "SQL", "SCSS", "Orçamento"]
[[extra.projects.media]]
type = "image"
src = "/img/projects/costplan-dashboard.png"
alt = "Interface do painel do Costplan exibindo curva ABC e gráficos de agregação."
caption = "Painel do aplicativo Costplan em produção"

[[extra.projects.media]]
type = "image"
src = "/img/projects/costplan-core.png"
alt = "Interface da aplicação Costplan Core exibindo planilhas de preços unitários e tabelas de custos de construção."
caption = "Costplan Core, o projeto final em código aberto do CS50W"
+++
