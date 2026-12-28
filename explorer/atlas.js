"use strict";

const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const esc = value => String(value ?? "").replace(/[&<>"']/g, x => (
  {"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"}[x]
));
const icon = name => `<svg class="icon" aria-hidden="true"><use href="#i-${name}"/></svg>`;

// Les marque-pages restent dans ce navigateur, même pour les fiches ouvertes directement.
const storageKey = "atlas-histamine:favoris";
let saved = new Set();
function readSaved() {
  try {
    saved = new Set(JSON.parse(localStorage.getItem(storageKey) || "[]"));
  } catch { /* En navigation privée, la sélection peut rester en mémoire. */ }
}
function refreshSaved() {
  $("#amount").hidden = !saved.size;
  $("#amount").textContent = saved.size;
  $$("[data-save]").forEach(button => {
    const active = saved.has(button.dataset.save);
    button.setAttribute("aria-pressed", active);
    const label = active ? "Retirer des favoris" : "Ajouter aux favoris";
    button.title = label;
    button.setAttribute("aria-label", label);
    if (button.querySelector("span")) button.querySelector("span").textContent = label;
  });
}
function menu(open) {
  $(".menu").setAttribute("aria-expanded", open);
  $("#nav").classList.toggle("open", open);
  $(".menu").innerHTML = icon(open ? "close" : "menu");
}
document.addEventListener("click", event => {
  const button = event.target.closest("[data-save]");
  if (button) {
    const id = button.dataset.save;
    if (saved.has(id)) saved.delete(id);
    else saved.add(id);
    try { localStorage.setItem(storageKey, JSON.stringify([...saved])); } catch {}
    refreshSaved();
    document.dispatchEvent(new Event("selection"));
  }
  if (event.target.closest(".menu")) menu(!$("#nav").classList.contains("open"));
  else if ($("#nav").classList.contains("open")) menu(false);
});
addEventListener("storage", () => {
  readSaved();
  refreshSaved();
  document.dispatchEvent(new Event("selection"));
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && $("#nav").classList.contains("open")) {
    menu(false);
    $(".menu").focus();
  }
});
readSaved();
refreshSaved();

if ($("#data")) explore(JSON.parse($("#data").textContent));
else {
  for (const table of $$(".prose table")) {
    const box = document.createElement("div");
    box.className = "table";
    box.tabIndex = 0;
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Tableau à défilement horizontal");
    table.before(box);
    box.append(table);
  }
  if (matchMedia("(max-width: 860px)").matches) $("aside details")?.removeAttribute("open");
}

function explore(data) {
  const topics = [
    ["diagnostic", "Diagnostic", ["s01","s02","s03","revue/fiabilite-dao.md","revue/allergie-attentes.md","d04","d17","d14","d11"]],
    ["alimentation", "Alimentation", ["s05","revue/regime-sighi.md","revue/referentiels-internationaux.md","revue/recherche-referentiels.md","revue/alimentation-v2.md","revue/veille-alimentation.md","revue/allergie-attentes.md","s04","d06","d07","d12","d16"]],
    ["traitements", "Traitements", ["s04","revue/dao-orale.md","d20","s07","d18"]],
    ["mecanismes", "Mécanismes", ["d02","revue/migraine-hormones.md","d03","d07","d08","d09","d10","d12","d13","d15"]],
    ["genetique", "Génétique", ["d05","d11","d06","d04"]],
    ["recherche", "Recherche", ["d01","revue/referentiels-internationaux.md","revue/recherche-referentiels.md","revue/veille-alimentation.md","revue/fiabilite-dao.md","revue/migraine-hormones.md","revue/alimentation-v2.md","revue/allergie-attentes.md","s06","s07","d18","d19","d21","d22","d23","d24","revue/README.md","methode-de-recherche.md"]]
  ];
  const types = {
    fiches: ["Fiches", "Toutes les fiches", "Retrouvez la synthèse clinique, le dossier de recherche et les documents de méthode.", data.articles],
    etudes: ["Études", "Études clés", "Consultez les résultats et les limites de chaque publication. Les modèles animaux et les observations en laboratoire sont identifiés séparément.", data.studies, "data/etudes.csv"],
    essais: ["Essais", "Essais cliniques", "Les statuts et effectifs correspondent à la dernière vérification de chaque registre. Un essai terminé peut être sans résultats publiés.", data.trials, "data/essais-cliniques.csv"],
    conclusions: ["Conclusions", "Conclusions", "La certitude est une appréciation provisoire des données disponibles. Ouvrez une conclusion pour en consulter les limites et les sources.", data.findings, "revue/conclusions.tsv"],
    aliments: ["Aliments", "Aliments", "", data.aliments.map(food => ({
      id: "aliment-" + food.id, title: food.aliment, group: food.categorie, url: "#aliments/" + food.id,
      excerpt: food.n + " échantillons · " + food.provenance, text: food.preparation + " " + food.conservation
    })).concat(data.regimes.map(diet => ({
      id: "regime-" + diet.id, title: diet.nom, group: diet.nature, url: "#regimes/" + diet.id,
      excerpt: diet.principe, text: diet.repere + " " + diet.limite
    })))],
    referentiels: ["Référentiels", "Référentiels internationaux", "", data.referentiels.map(doc => ({
      id: "ref-" + doc.id, title: doc.nom, group: doc.pays.join(" · ") + " · " + doc.annee,
      url: "#referentiels/" + doc.id, excerpt: doc.apport,
      text: [doc.type,doc.sujet,doc.sighi === "Non citée" ? "" : "SIGHI",doc.limite].join(" ")
    }))],
    recherche: ["Recherche", "Recherche", "Recherchez dans les fiches, les études, les essais, les conclusions, les aliments, les régimes et les référentiels."],
    favoris: ["Favoris", "Mes favoris", "Votre sélection est enregistrée uniquement dans ce navigateur."]
  };
  const status = {
    ENROLLING_BY_INVITATION:"Recrutement sur invitation",
    RECRUITING:"Recrutement en cours", NOT_YET_RECRUITING:"Recrutement à venir",
    COMPLETED:"Terminé", UNKNOWN:"Statut inconnu", ACTIVE_NOT_RECRUITING:"En cours, recrutement clos",
    TERMINATED:"Interrompu", WITHDRAWN:"Retiré", SUSPENDED:"Suspendu"
  };
  data.studies.sort((a,b) => b.annee - a.annee);
  const articleMap = new Map(data.articles.map(a => [a.id, a]));
  const indexed = Object.entries(types).filter(([,v]) => v[3]);
  const all = indexed.flatMap(([kind, info]) => info[3].map(row => {
    const item = {...row, kind};
    if (kind === "etudes") {
      item.title = row.voie_etudiee + " · " + row.premier_auteur + " (" + row.annee + ")";
      item.group = row.type_etude + " · " + row.pays;
      item.excerpt = row.resultat_cle;
    } else if (kind === "essais") {
      item.title = row.titre_court;
      item.status = status[row.statut] || row.statut.replaceAll("_"," ");
      item.group = item.status + " · " + row.pays;
      item.excerpt = row.id + " · " + row.promoteur;
    } else if (kind === "conclusions") {
      item.title = row.conclusion;
      item.group = row.certitude ? "Certitude " + row.certitude : "Document de référence";
      item.excerpt = row.baisses;
    }
    item.short = normalize([item.title, item.group, item.identifiant, item.excerpt].join(" "));
    item.search = normalize([item.short, row.text, row.population, row.limites_majeures,
      row.comparateur, row.intervention, row.biomarqueur_principal, row.portee].join(" "));
    return item;
  }));

  function normalize(value) {
    return value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")
      .replace(/œ/g,"oe").replace(/[^a-z0-9]+/g," ").trim();
  }
  const byId = new Map(all.map(item => [item.id, item]));
  const articleIds = new Map(data.articles.map(a => [a.id.replace(/^(synthese-clinique|dossier-de-recherche)\/(\d\d)-.*/, (_, dir, n) => dir[0] + n), a.id]));
  const topicMap = new Map();
  $("#topics").innerHTML = topics.map(([id, title, codes], i) => {
    const articles = codes.map(code => byId.get(articleIds.get(code))).filter(Boolean);
    topicMap.set(id, {title, articles});
    return `<a href="#theme/${id}" class="theme">
      <span class="art a${i}" aria-hidden="true"></span>
      <span><strong>${title}</strong><small>${articles.length} fiches</small></span>${icon("arrow")}</a>`;
  }).join("");

  function bookmark(id, full = false) {
    return `<button class="save" data-save="${esc(id)}">${icon("bookmark")}${full ? "<span></span>" : ""}</button>`;
  }
  function snippet(item, words) {
    if (!item.text || !words.length || words.every(w => item.short.includes(w))) return item.excerpt;
    // Un résultat trouvé dans le corps d’une fiche montre le passage concerné.
    const word = words.find(w => !item.short.includes(w));
    const pos = item.text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().indexOf(word);
    if (pos < 0) return item.excerpt;
    const start = pos < 71 ? 0 : item.text.lastIndexOf(" ", pos - 65) + 1;
    const end = item.text.indexOf(" ", pos + 105);
    return (start ? "…" : "") + (end < 0 ? item.text.slice(start) : item.text.slice(start, end) + "…");
  }
  const hasDialog = kind => ["etudes","essais","conclusions"].includes(kind);
  function result(item, mixed = false, words = []) {
    const excerpt = snippet(item, words);
    const title = esc(item.title);
    const href = hasDialog(item.kind) ? "#" + item.kind + "/" + item.id : item.url;
    const label = mixed ? types[item.kind][0] + " · " + item.group : item.group;
    return `<div class="result">
      <a href="${esc(href)}"><span class="tag">${esc(label)}</span><strong>${title}</strong>
      ${excerpt && excerpt !== item.title ? `<span class="excerpt">${esc(excerpt)}</span>` : ""}</a>
      ${bookmark(item.id)}</div>`;
  }
  $("#highlights").innerHTML = ["C-1","C-4","C-17"].map(id => byId.get(id)).filter(Boolean).map(item =>
    result({...item, excerpt:""})).join("");

  const form = $("#search"), query = $("#query"), dialog = $("dialog");
  let view, topic, selectedType, list, returnTo;
  const facets = {
    fiches: [["group","Toutes les rubriques"]],
    etudes: [["voie_etudiee","Tous les sujets"],["annee","Toutes les années"]],
    essais: [["status","Tous les statuts"],["pays","Tous les pays"]],
    conclusions: [["group","Tous les niveaux"]]
  };
  function renderList() {
    const words = normalize(query.value).split(" ").filter(Boolean);
    form.querySelector("kbd").hidden = !!query.value;
    $("#clear").hidden = !query.value;
    const pool = view === "favoris" ? list.filter(i => saved.has(i.id)) : list;
    const filters = $$("#filters select").filter(s => s.value);
    const matches = pool.filter(i => words.every(w => i.search.includes(w))
      && filters.every(s => i[s.name] === s.value));
    if (words.length) {
      const score = i => words.reduce((n,w) => n + (normalize(i.title).includes(w) ? 3 : i.short.includes(w) ? 1 : 0), 0);
      matches.sort((a,b) => score(b) - score(a));
    }
    const mixed = view === "recherche" || view === "favoris";
    const items = matches.filter(i => !selectedType || i.kind === selectedType);
    if (mixed) {
      $("#types").innerHTML = [["",["Tout"]], ...indexed].map(([key,[label]]) => {
        const count = matches.filter(i => !key || i.kind === key).length;
        return `<button data-type="${key}" aria-pressed="${selectedType === key}">${label} <small>${count}</small></button>`;
      }).join("");
    }
    $("#count").textContent = items.length + (items.length > 1 ? " résultats" : " résultat");
    const noFavorites = view === "favoris" && !pool.length;
    $("#results").innerHTML = items.length ? items.map(i => result(i, mixed, words)).join("") :
      `<div class="empty">${noFavorites ?
        `${icon("bookmark")}<h2>Aucun favori pour le moment</h2><p>Utilisez le marque-page d’une fiche ou d’une étude pour la retrouver ici.</p><a href="#fiches">Parcourir les fiches</a>` :
        `<h2>Aucun résultat</h2><p>Essayez un autre mot ou élargissez la sélection.</p><button id="reset">Réinitialiser la recherche</button>`}</div>`;
    refreshSaved();
  }
  function browse(name, theme, keep = false) {
    const isHome = !Object.hasOwn(types, name);
    const focused = document.activeElement === query;
    if (!keep) query.value = "";
    view = name;
    topic = theme;
    selectedType = "";
    $$(".bar [data-nav]").forEach(a => {
      if (a.dataset.nav === (["etudes","essais","conclusions","favoris","outils"].includes(name) ? name : "explorer"))
        a.setAttribute("aria-current","page");
      else a.removeAttribute("aria-current");
    });
    $("#home").hidden = !isHome;
    $("#browse").hidden = isHome;
    const container = isHome ? $("#search-slot") : $("#search-area");
    if (form.parentElement !== container) container.append(form);
    if (isHome) {
      query.placeholder = matchMedia("(max-width: 1040px)").matches ?
        "Rechercher dans la base…" : "Rechercher un aliment, une étude, un symptôme…";
      form.querySelector("kbd").hidden = false;
      $("#clear").hidden = true;
      document.title = "Intolérance à l’histamine · Atlas Histamine";
      refreshSaved();
      return;
    }
    const [, title, description, , file] = types[name];
    const current = topicMap.get(theme);
    $("#heading").textContent = current?.title || title;
    document.title = $("#heading").textContent + " · Atlas Histamine";
    $("#description").textContent = current ? "Fiches sélectionnées sur ce thème." : description;
    $("#download").hidden = !file;
    if (file) {
      $("#download").href = file;
      $("#download").download = "";
      $("#download").textContent = "Télécharger le " + file.split(".").pop().toUpperCase() + " ↓";
    }
    list = current?.articles || (types[name][3] ? all.filter(i => i.kind === name) : all);
    $("#types").innerHTML = "";
    $("#filters").innerHTML = (facets[name] || []).map(([field, label]) => {
      let values = [...new Set(list.map(i => i[field]))].sort((a,b) => a.localeCompare(b,"fr"));
      if (field === "annee") values.reverse();
      if (values.length < 2) return "";
      return `<select aria-label="${label}" name="${field}"><option value="">${label}</option>` +
        values.map(v => `<option>${esc(v)}</option>`).join("") + "</select>";
    }).join("");
    query.placeholder = name === "recherche" ? "Rechercher dans toute la base…" : "Filtrer les résultats…";
    renderList();
    if (focused || name === "recherche") query.focus({preventScroll:true});
  }

  const link = (url, label) => /^https:\/\//.test(url) ?
    `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)} ${icon("link")}</a>` : "";
  const fields = pairs => `<dl>${pairs.filter(([,v]) => v).map(([k,v]) =>
    `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>`;
  function content(i) {
    if (i.kind === "etudes") return `
      <h3>Résultat</h3><p>${esc(i.resultat_cle)}</p>
      <h3>Limites</h3><p>${esc(i.limites_majeures)}</p>
      ${fields([["Population",i.population],["Effectif",i.taille_cohorte],["Mesure",i.biomarqueur_principal]])}
      ${link(i.url, "Publication · " + i.identifiant)}`;
    if (i.kind === "essais") {
      const n = i.effectif ? i.effectif + (i.type_effectif === "ESTIMATED" ? " prévus" : " inclus") : "Non indiqué";
      return fields([["Registre",i.id],["Intervention",i.intervention],["Comparateur",i.comparateur],
        ["Effectif",n],["Promoteur",i.promoteur],[i.type_fin === "ESTIMATED" ? "Fin prévue" : "Fin",i.date_fin],
        ["Résultats au registre",i.resultats_registre],["Vérifié le",i.derniere_verification]]) +
        `<div class="links">${link(i.url,"Voir le registre")}${link(i.publication,"Article")}${link(i.prepublication,"Prépublication")}</div>`;
    }
    return `<h3>Éléments d’appréciation</h3><p>${esc(i.baisses)} ${esc(i.hausses)}</p>
      <p class="muted">Appréciation provisoire, sans validation médicale.</p>
      <h3>Sources examinées</h3>` + i.sources.map(s =>
        `<details><summary>${esc(s.dispositif)} · ${esc(s.n)}</summary>
        ${fields([["Population",s.population],["Lecture",s.portee_lue],["Risque de biais",s.risque],
          ["Limites",s.motif_risque],["Financement",s.financement]])}
        ${link(s.source,"Consulter la source")}</details>`).join("");
  }
  function detail(item) {
    $("#action").innerHTML = bookmark(item.id, true);
    $("#detail").innerHTML = `<span class="tag">${esc(item.group)}</span>
      <h2 id="modal-heading">${esc(item.title)}</h2>${content(item)}
      <h3>Fiches associées</h3>` + item.fiches_liees.map(source => {
        const a = articleMap.get(source);
        return `<a class="related" href="${esc(a.url)}">${esc(a.title)} ${icon("arrow")}</a>`;
      }).join("") + '<p class="muted">Cette synthèse ne remplace pas un avis médical.</p>';
    refreshSaved();
    dialog.showModal();
    dialog.scrollTop = 0;
    $(".close").focus();
  }
  const tools = createTools(data, articleMap, normalize);
  function route(event) {
    const [page, id] = location.hash.slice(1).split("/");
    const item = byId.get(id);
    if (item && page === item.kind && hasDialog(page)) {
      returnTo = event ? new URL(event.oldURL).hash : null;
      if (returnTo == null) browse(page);
      detail(item);
      return;
    }
    if (dialog.open) {
      dialog.close();
      if (returnTo === location.hash) {
        returnTo = null;
        return;
      }
    }
    if (tools.open(page, id)) {
      view = page;
      return;
    }
    if (page === "theme" && topicMap.has(id)) browse("fiches", id);
    else browse(page);
    if (page === "outils") {
      $("#outils").scrollIntoView();
      $("#outils a").focus({preventScroll:true});
    } else window.scrollTo(0,0);
  }
  function closeDetail() {
    if (returnTo != null) history.back();
    else {
      history.replaceState(null, "", "#" + view);
      route();
    }
  }
  document.addEventListener("click", event => {
    if (event.target.closest(".skip")) {
      event.preventDefault();
      $("#contenu").focus();
    }
    if (event.target.closest("#reset")) {
      browse(view, topic);
      query.focus();
    }
  });
  dialog.addEventListener("cancel", e => { e.preventDefault(); closeDetail(); });
  $(".close").addEventListener("click", closeDetail);
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) closeDetail();
  });
  document.addEventListener("selection", () => {
    if (view === "favoris") renderList();
  });
  $("#types").addEventListener("click", e => {
    const button = e.target.closest("button");
    if (!button) return;
    selectedType = button.dataset.type;
    renderList();
    $(`[data-type="${selectedType}"]`).focus({preventScroll:true});
  });
  $("#filters").addEventListener("change", renderList);
  function search() {
    if (!$("#home").hidden) {
      history.pushState(null,"","#recherche");
      browse("recherche", null, true);
      window.scrollTo(0,0);
    } else renderList();
  }
  query.addEventListener("input", search);
  form.addEventListener("submit", e => { e.preventDefault(); search(); });
  $("#clear").addEventListener("click", () => {
    query.value = "";
    renderList();
    query.focus();
  });
  document.addEventListener("keydown", e => {
    if (dialog.open || e.ctrlKey || e.metaKey || e.altKey || e.target.matches("input,select")) return;
    if (e.key === "/") {
      e.preventDefault();
      if ($("#workspace").hidden) query.focus();
      else $('#panel input[type="search"]')?.focus();
    }
  });
  addEventListener("hashchange", route);
  route();
}
