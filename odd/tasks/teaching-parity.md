# Rust teaching parity
Objective: adapt the published Rust course to the Docker course's educational structure.
Branch: feat/teaching-parity; delivery: reviewable feature-branch commits, no PR requested; checks: Python unittest, rustc, Quarto, browser and public Pages.

## Specs
S1. User: "analiza el curso de docker, esas caracteristcas necesitamos"; reference: "https://github.com/statick88/course_docker"; approval: "procede". Implement the accepted proposal recorded in L2: units, independent laboratories, deliverables, rubrics, identity and offline exports. Keep existing working course behavior.
S2. User: "lenguaje español de ecuador". Educational content, learner instructions and repository documentation use Ecuadorian Spanish without voseo.
S3. User: "quarto"; confirmation: "si". Keep Quarto as the source system, preserve the existing lesson URL, practice anchor, three solutions and example results 4500, 4000 and 3500. Preserve book navigation, search, responsive layout and both Cosmo/Solar themes.
S4. User: "La misma licencia del curso de Docker". Use the educational/personal-use license from the reference license.qmd, retaining author Diego Saavedra and its redistribution/commercial-use restrictions, not a Creative Commons substitute.
S5. User: "sube los cambios al repositorio y genera el deploy a github pages"; later: "corrige". Publish verified sources and generated outputs to statick88/curso-rust, Pages main:/docs, and verify the deployed commit and public site.

## Tasks
T1 | S1-S3 | delegated, measured context backstop; two disjoint curriculum units | in_progress | commits: pending | reorganize Fundamentals with an independent lab; add the next bounded topics (types and functions) with independent labs, explicit deliverables, 20-point rubrics, worked solutions and executable examples.
T2 | S1-S4 | inline integration after bounded preparation | pending | commit: pending | improve orientation/author presentation, add original course icon/favicon and license page, integrate actual units/labs in book navigation without placeholder chapters.
T3 | S1-S3 | inline parent-only build/tool preparation | pending | commit: pending | configure, generate and validate HTML/PDF/EPUB; document reproducible local build and retain theme/search/navigation behavior.
T4 | S1-S5 | independent verifier for risk item 5 plus parent functional checks | pending | evidence: pending | run source, Rust and generated-output checks; inspect browser navigation/themes/search/lab keyboard interactions and exports; assess native review eligibility per work-unit candidate.
T5 | S5 | inline parent-only delivery | pending | commit: pending | push verified work, complete Pages build, compare deployed artifacts, and verify the public course and download links.

## Log
L1. Original request: "analiza el curso de docker, esas caracteristcas necesitamos". Reference supplied: "https://github.com/statick88/course_docker". Implementation approval: "procede".
L2. Accepted preceding proposal: "Reorganizar la primera clase como una unidad."; "Añadir un laboratorio independiente sobre el caso de la tienda."; "Definir sus entregables y rúbrica."; "Completar después las siguientes unidades."; "Añadir identidad visual y exportaciones." The proposed learning sequence was "Objetivo → conceptos → ejemplo guiado → práctica independiente → entregables → rúbrica → solución explicada → cierre."
L3. Prior user constraints: "lenguaje español de ecuador"; "quarto"; "si"; "ejemplo de archivo de configuracion y tema https://github.com/statick88/Course_of_python/blob/main/_quarto.yml".
L4. License decision: "La misma licencia del curso de Docker". Reference https://github.com/statick88/course_docker/blob/main/license.qmd permits personal/educational use and adapting examples for learning, but restricts redistribution, sale, commercial use and sharing beyond home/classroom without author permission.
L5. Baseline f5b0129162656158283f5515268457ee4fcb7be2 is publicly deployed and Git was clean. Local Quarto 1.11.9 is available under ignored .tools; Rust/cargo are present, but no TeX/Typst executable is on PATH. Existing source checks 3 and generated-link check 1 previously passed. No auto-grading, learner accounts, submission backend, progress tracking, or advanced Rust modules are in this adaptation.
L6. Scope assumption: the next bounded units are types and functions, the next topics already proposed in the course, not an invented complete advanced curriculum. Labs use fixed valid inputs and teach only covered concepts. Rubrics assess evidence manually, not by pretending the website grades submissions.
L7. Forecast: approximately 900-1200 authored added/deleted lines across educational content, integration and tests; generated/vendor files excluded. Use coherent feature-branch commits around 400 authored lines; generated output belongs with its rendering/integration commit. Standing session delivery permission allows direct delivery choices; no PR will be opened. Risk item 5 applies to build/export/publication. Local source-only checks do not establish successful render or deployment.
