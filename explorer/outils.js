"use strict";

// Les six vues utilisent le même index local que la recherche et les fenêtres d’étude.
function createTools(data, articles, normalize) {
  const panel = $("#panel"), workspace = $("#workspace");
  const {noeuds, liens, hypotheses, symptomes} = data.parcours;
  const byId = (rows, id) => rows.find(row => row.id === id);
  const number = n => n.toLocaleString("fr-FR", {maximumFractionDigits:3});
  const options = pairs => pairs.map(([key, text]) =>
    `<option value="${esc(key)}">${esc(text)}</option>`).join("");
  const references = paths => `<div class="sources">` + paths.map(path => {
    const article = articles.get(path);
    return `<a class="related" href="${esc(article.url)}">${esc(article.title)} ${icon("arrow")}</a>`;
  }).join("") + "</div>";
  const search = (id, label) => `<label class="tool-search">${icon("search")}
    <input type="search" id="${id}" aria-label="${esc(label)}" placeholder="${esc(label)}" autocomplete="off"></label>`;
  const filter = (id, label, pairs) => `<select id="${id}" aria-label="${esc(label)}">
    ${options([["",label], ...pairs])}</select>`;
  const download = (path, label) => `<a class="file" download href="${path}">${label} ↓</a>`;
  const matches = (id, ...fields) => {
    const text = normalize(fields.join(" "));
    return normalize($(id).value).split(" ").every(word => text.includes(word));
  };
  const count = (n, name) => n ? n + " " + name + (n > 1 ? "s" : "") : "Aucun résultat. Élargissez vos filtres.";
  const compareLink = id => `<a class="next" href="#hypotheses/${id}">Comparer cette piste ${icon("arrow")}</a>`;

  // Les points d’arrivée restent au bord des nœuds, indépendamment de la largeur de la carte.
  let diagramObserver;
  function drawEdges() {
    const diagram = $("#diagram");
    const box = diagram.getBoundingClientRect();
    const nodes = $$(".node").map(link => link.getBoundingClientRect());
    const point = (from, to, margin) => {
      const dx = to.x - from.x, dy = to.y - from.y;
      const scale = Math.min(from.width / Math.abs(dx), from.height / Math.abs(dy)) / 2
        + margin / Math.hypot(dx, dy);
      return [from.x - box.x + from.width/2 + scale*dx, from.y - box.y + from.height/2 + scale*dy];
    };
    const rect = id => nodes[noeuds.findIndex(n => n.id === id)];
    $("#edges").innerHTML = ["source","degradation","hypothese"].map(type =>
      `<marker id="tip-${type}" class="${type}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5"
        markerHeight="5" orient="auto"><path fill="currentColor" d="M0 0L10 5 0 10Z"/></marker>`
    ).join("") + liens.map(link => {
      const a = rect(link.de), b = rect(link.vers);
      return `<path class="${link.type}" d="M${point(a,b,1)} L${point(b,a,3)}" marker-end="url(#tip-${link.type})"/>`;
    }).join("");
    highlight(diagram.dataset.active);
  }
  function highlight(id) {
    $$("#edges > path").forEach((path, i) => {
      path.classList.toggle("dim", ![liens[i].de, liens[i].vers].includes(id));
    });
  }
  function map(id) {
    if (!$("#diagram")) {
      panel.innerHTML = `<div class="duo map-view">
        <div class="map-paper">
          <div id="diagram">
            <svg id="edges" aria-hidden="true"></svg>
            ${noeuds.map(n => `<a class="node" href="#carte/${n.id}">${esc(n.nom)}</a>`).join("")}
          </div>
          <div class="legend"><span class="source">Apport ou production</span>
            <span class="degradation">Dégradation</span><span class="hypothese">Lien à étudier</span></div>
        </div><div class="sheet" id="node-detail" aria-live="polite"></div></div>`;
      diagramObserver = new ResizeObserver(drawEdges);
      diagramObserver.observe($("#diagram"));
    }
    const node = byId(noeuds, id) || byId(noeuds, "histamine") || noeuds[4];
    $("#diagram").dataset.active = node.id;
    $$(".node").forEach(a => a.setAttribute("aria-current", a.hash === "#carte/" + node.id));
    highlight(node.id);
    const paths = liens.filter(l => l.de === node.id || l.vers === node.id);
    $("#node-detail").innerHTML = `<h2>${esc(node.nom)}</h2><p>${esc(node.role)}</p>
      <p class="caution">${esc(node.limite)}</p>
      <ul class="connections">${paths.map(l => {
        const other = byId(noeuds, l.de === node.id ? l.vers : l.de);
        return `<li class="${l.type}"><a href="#carte/${other.id}">${esc(other.nom)}</a>
          · ${esc(l.legende)}${l.type === "hypothese" ? " (hypothèse)" : ""}</li>`;
      }).join("")}</ul>
      ${node.id === "aliments" ? '<a class="next" href="#aliments">Explorer les aliments →</a>' : compareLink(node.hypothese)}
      ${references(node.fiches)}`;
  }

  const foodStatus = {mesure:"Teneur mesurée", non_detecte:"Non détectée", incoherent:"À vérifier"};
  function foodDetail(food) {
    const measured = food.statut === "mesure";
    const unit = food.unite === "mg/L" ? "mL" : "g";
    const value = n => n === null ? "ND" : number(n);
    const start = food.minimum ?? 0;
    const spread = food.maximum - start;
    const marker = measured && spread ? (food.moyenne - start) / spread : 0.5;
    const quantities = measured ? `
      <div class="concentrations">
        <div class="tag">Histamine · <span class="unit">${food.unite}</span></div>
        <div class="scale" aria-hidden="true"><i style="left:${100 * marker}%"></i></div>
        <div class="measurements">
          <div>Minimum<strong>${value(food.minimum)}</strong></div>
          <div>Moyenne<strong>${value(food.moyenne)}</strong></div>
          <div>Maximum<strong>${value(food.maximum)}</strong></div>
        </div>
      </div>
      <div class="calculator">
        <label for="portion">Portion en ${unit}</label>
        <input type="number" step="any" min="0" inputmode="decimal" id="portion" value="100" aria-describedby="estimate">
        <output for="portion" id="estimate" aria-live="polite"></output>
      </div>
      <p class="muted">Teneur × portion / 1 000. Le maximum est celui des échantillons, sans valeur de seuil individuel.
      ${food.minimum === null ? "ND signifie non détectée. Pour le graphique seul, l’axe débute à zéro. Le minimum réel reste inconnu." : ""}</p>` :
      `<p class="caution"><strong>${foodStatus[food.statut]}.</strong> ${food.statut === "non_detecte" ?
        "L’histamine n’a pas été détectée dans ces échantillons. Cela ne garantit pas une teneur nulle." :
        "Les chiffres publiés sont incohérents. Le calcul par portion a été désactivé."}</p>`;
    $("#food-detail").innerHTML = `<p class="tag">${esc(food.categorie)} · ${food.n} échantillons</p>
      <h2>${esc(food.aliment)}</h2>${quantities}
      <p><strong>Conservation.</strong> ${esc(food.conservation)}</p>
      <p><strong>Préparation.</strong> ${esc(food.preparation)}</p>
      <p><strong>Limites.</strong> ${esc(food.limites)}</p>
      <a class="next" href="${esc(food.source)}" rel="noopener noreferrer" target="_blank">${esc(food.provenance)} ${icon("link")}</a>
      ${byId(data.regimes,"sighi").exemples?.some(e => e.aliment === food.id) ?
        `<a class="next diet-link" href="#regimes/sighi">Lire cet exemple dans la fiche SIGHI ${icon("arrow")}</a>` : ""}
      ${references(["revue/alimentation-v2.md","synthese-clinique/05-alimentation.md"])}`;
    if (measured) {
      const field = $("#portion");
      function calculate() {
        const amount = field.valueAsNumber;
        const mass = n => (n * amount / 1000 < 0.0005 && n > 0) ? "< 0,001" : number(n * amount / 1000);
        $("#estimate").textContent = amount > 0 && Number.isFinite(food.maximum * amount) ?
          `En moyenne ${mass(food.moyenne)} mg · Au maximum observé ${mass(food.maximum)} mg` :
          "Indiquez une quantité positive.";
      }
      field.oninput = calculate;
      calculate();
    }
  }

  // La recherche garde le document sélectionné tant qu’il reste dans les résultats.
  function picker(id, {key, route, rows, noun, defaultId, include, label, describe}) {
    const list = $("#" + key + "-list"), detail = $("#" + key + "-detail");
    const filters = $("#panel .tool-filters");
    const clear = $("#" + key + "-reset");
    const fields = [...filters.querySelectorAll("input,select")];
    const reset = () => fields.forEach(field => field.value = "");
    function render(identifier, filtered) {
      let results = rows.filter(include);
      // Un lien direct ou un retour dans l’historique a priorité sur les filtres locaux.
      if (!filtered && byId(rows,identifier) && !byId(results,identifier)) {
        reset();
        results = rows;
      }
      if (clear) clear.hidden = !fields.some(field => field.value);
      const selected = byId(results,identifier) || byId(results,defaultId) || results[0];
      if (filtered) history.replaceState(null, "", "#" + route + (selected ? "/" + selected.id : ""));
      $("#" + key + "-count").textContent = count(results.length,noun);
      list.innerHTML = results.map(row => `
        <a href="#${route}/${row.id}" aria-current="${row === selected}">${label(row)}</a>`).join("");
      list.hidden = detail.hidden = !selected;
      if (!selected) {
        detail.replaceChildren();
        return;
      }
      describe(selected);
      const link = list.querySelector('[aria-current="true"]');
      if (link.offsetTop < list.scrollTop || link.offsetTop + link.clientHeight > list.scrollTop + list.clientHeight) {
        list.scrollTop = link.offsetTop - list.clientHeight / 3;
      }
      if (!filtered && identifier) link.focus({preventScroll:true});
    }
    filters.oninput = () => render(list.querySelector('[aria-current="true"]')?.hash.split("/")[1],true);
    if (clear) clear.onclick = () => {
      reset();
      render(null,true);
      filters.querySelector("input").focus();
    };
    render(id,false);
  }

  const uniqueChoices = (values, labels = {}) => [...new Set(values)].sort((a,b) => a.localeCompare(b,"fr"))
    .map(v => [v,labels[v] || v]);

  function foods(id) {
    const rows = data.aliments;
    if (!$("#food-list")) {
      panel.innerHTML = `<div class="tool-filters">${search("food-search","Rechercher un aliment…")}
        ${filter("food-category","Toutes les catégories",uniqueChoices(rows.map(f => f.categorie)))}
        ${filter("food-status","Tous les résultats",Object.entries(foodStatus))}</div>
        <div class="tally"><span id="food-count" role="status"></span>${download("data/aliments.csv","Données CSV")}</div>
        <div class="duo foods-view"><div class="picker-list" id="food-list"></div><div class="sheet" id="food-detail" aria-live="polite"></div></div>`;
    }
    const category = $("#food-category"), status = $("#food-status");
    picker(id, {
      key:"food", route:"aliments", rows, noun:"aliment", defaultId:"fromage",
      include:f => (!category.value || f.categorie === category.value) && (!status.value || f.statut === status.value)
        && matches("#food-search",f.aliment,f.id),
      label:f => `<strong>${esc(f.aliment)}</strong>
        <span>${f.statut === "mesure" ? "Moy. " + number(f.moyenne) + " " + f.unite : foodStatus[f.statut]}</span>`,
      describe:foodDetail
    });
  }

  function guidelines(id) {
    const rows = data.referentiels;
    if (!$("#ref-list")) {
      panel.innerHTML = `<div class="tool-filters" id="ref-filters">
        ${search("ref-search","Rechercher…")}
        ${filter("ref-country","Tous les pays",uniqueChoices(rows.flatMap(r => r.pays)))}
        ${filter("ref-subject","Tous les sujets",uniqueChoices(rows.map(r => r.sujet),{"Intolérances alimentaires":"Intolérances"}))}
        ${filter("ref-type","Tous les types",uniqueChoices(rows.map(r => r.type)))}
        ${filter("ref-mention","Mention SIGHI",[["cite","Cite la SIGHI"],["Liste citée","Liste citée"],
          ["Fiche citée","Fiche citée"],["Site cité","Site cité"],["Source SIGHI","Source SIGHI"],["Non citée","SIGHI non citée"]])}
        </div><div class="tally"><span id="ref-count" role="status"></span>
          <button type="button" id="ref-reset">Effacer les filtres</button>
          <a class="file" id="ref-method" href="${esc(articles.get("revue/recherche-referentiels.md").url)}">Méthode</a>
          ${download("data/referentiels.json","Données JSON")}</div>
        <div class="duo foods-view"><div class="picker-list" id="ref-list"></div>
          <div class="sheet" id="ref-detail" aria-live="polite"></div></div>`;
    }
    const country = $("#ref-country"), subject = $("#ref-subject"), mention = $("#ref-mention");
    const type = $("#ref-type");
    const cites = r => ["Liste citée","Fiche citée","Site cité"].includes(r.sighi);
    picker(id, {
      key:"ref", route:"referentiels", rows, noun:"document",
      include:r => (!country.value || r.pays.includes(country.value)) && (!subject.value || r.sujet === subject.value)
        && (!type.value || r.type === type.value)
        && (!mention.value || (mention.value === "cite" ? cites(r) : r.sighi === mention.value))
        && matches("#ref-search",r.nom,r.type,r.sujet,r.pays.join(" "),r.annee,r.apport,r.limite),
      label:r => `<strong>${esc(r.nom)}</strong><span>${esc(r.pays.join(" · "))} · ${r.annee}</span>`,
      describe:r => {
        const diet = byId(data.regimes, cites(r) ? "sighi" : r.id);
        $("#ref-detail").innerHTML = `<p class="tag">${esc(r.pays.join(" · "))} · ${r.annee} · ${esc(r.type)}</p>
          <h2>${esc(r.nom)}</h2>
          <div class="source-role">${esc(r.sujet)}<span>${r.sighi === "Source SIGHI" ? r.sighi : "SIGHI · " + esc(r.sighi)}</span></div>
          <p>${esc(r.apport)}</p><p class="caution">${esc(r.limite)}</p>
          <a class="next" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">Source originale · ${esc(r.repere)} ${icon("link")}</a>
          ${diet ? `<div><a class="next" href="#regimes/${diet.id}">${esc(diet.nom)} ${icon("arrow")}</a></div>` : ""}
          ${references(["revue/referentiels-internationaux.md"])}`;
      }
    });
  }

  function diets(id) {
    const diet = byId(data.regimes, id) || data.regimes[0];
    if (!$("#diet-detail")) {
      panel.innerHTML = `<div class="duo foods-view">
        <div id="diets">${data.regimes.map(item => `
          <a href="#regimes/${item.id}"><span>${esc(item.nom)}</span>${icon("arrow")}</a>`).join("")}
        </div><div class="sheet" id="diet-detail" aria-live="polite"></div></div>`;
    }
    $$("#diets a").forEach(a => a.setAttribute("aria-current", a.hash === "#regimes/" + diet.id));
    const documents = (diet.documents || []).map(doc => `
      <a target="_blank" rel="noopener noreferrer" href="${esc(doc.url)}">
        <strong>${esc(doc.nom)} ${icon("link")}</strong>
        <span>PDF en français · ${esc(doc.version)}</span>
        <span>${esc(new URL(doc.url).hostname)}</span></a>`).join("");
    const examples = (diet.exemples || []).map(item => {
      const food = byId(data.aliments,item.aliment);
      const result = food.statut === "mesure" ? "Moyenne de " + number(food.moyenne) + " " + food.unite
        : foodStatus[food.statut];
      return `<a href="#aliments/${food.id}">
        <strong>${esc(food.aliment)} ${icon("arrow")}</strong>
        <span>${result} · ${food.n} échantillons</span>
        <p>${esc(item.lecture)} <small>Liste détaillée, p. ${item.page}.</small></p></a>`;
    }).join("");
    $("#diet-detail").innerHTML = `<p class="tag">${esc(diet.nature)}</p>
      <h2>${esc(diet.nom)}</h2><p>${esc(diet.principe)}</p>
      ${documents ? `<div class="diet-docs">${documents}</div>` : ""}
      <p>${esc(diet.repere)}</p>
      <p class="caution">${esc(diet.limite)}</p>
      ${examples ? `<h3>Comparer avec les teneurs mesurées</h3><div class="diet-examples">${examples}</div>` : ""}
      ${byId(data.referentiels,diet.id) ? `<a class="next" href="#referentiels/${diet.id}">Situer cette source parmi les référentiels ${icon("arrow")}</a>` : ""}
      ${references(diet.fiches)}`;
  }

  function compare(id) {
    const choices = options(hypotheses.map(h => [h.id,h.nom]));
    panel.innerHTML = `<div class="pair">
      <label>Première hypothèse<select id="left">${choices}</select></label>
      <label>Seconde hypothèse<select id="right">${choices}</select></label>
      </div><div id="comparison" aria-live="polite"></div>`;
    const left = $("#left"), right = $("#right");
    const [a,b] = (id || "").split("+");
    left.value = (byId(hypotheses,a) || hypotheses[0]).id;
    right.value = (byId(hypotheses,b) || hypotheses[1]).id;
    if (left.value === right.value) right.value = hypotheses.find(h => h.id !== left.value).id;
    function render(event) {
      for (const [select, other] of [[left,right],[right,left]]) {
        for (const option of select.options) option.disabled = option.value === other.value;
      }
      if (event) history.replaceState(null,"","#hypotheses/" + left.value + "+" + right.value);
      const pair = [left,right].map(s => byId(hypotheses,s.value));
      $("#comparison").innerHTML = [
        ["soutien","Ce qui l’appuie"],["limite","Ce qui limite l’interprétation"],
        ["manque","Ce qu’il faudrait encore démontrer"],["fiches","Remonter aux sources"]
      ].map(([field,label]) => `<section class="contrast"><h2>${label}</h2><div class="pair">
        ${pair.map(h => `<div><h3>${esc(h.nom)}</h3>
        ${field === "fiches" ? references(h.fiches) : `<p>${esc(h[field])}</p>`}</div>`).join("")}</div></section>`).join("");
    }
    left.onchange = right.onchange = render;
    render();
  }

  function symptoms() {
    panel.innerHTML = `<p class="urgent"><strong>Urgence en France.</strong> En cas de gêne respiratoire,
      de gonflement du visage ou de la gorge ou de malaise, appelez immédiatement le <strong>15 ou le 112</strong>.
      Ne tentez aucune provocation à domicile.</p>
      <div class="duo symptom-view">
        <div class="situations" role="group" aria-label="Situations à explorer">
        ${symptomes.map(s => `<button data-symptom="${s.id}">${esc(s.nom)} ${icon("arrow")}</button>`).join("")}
        </div><div class="sheet" id="symptom-detail" aria-live="polite"></div></div>`;
    function select(item) {
      $$("[data-symptom]").forEach(b => b.setAttribute("aria-pressed", b.dataset.symptom === item.id));
      $("#symptom-detail").innerHTML = `<h2>${esc(item.nom)}</h2><p>${esc(item.repere)}</p>
        <div class="notes"><h3>À signaler en consultation</h3><p>${esc(item.noter)}</p></div>
        <h3>Pistes à comparer</h3><div class="suggestions">
        ${item.hypotheses.map(id => {
          const other = item.hypotheses.find(key => key !== id);
          const pair = other ? id + "+" + other : id;
          return `<a href="#hypotheses/${pair}">${esc(byId(hypotheses,id).nom)} ${icon("arrow")}</a>`;
        }).join("")}</div>
        ${references(item.fiches)}`;
    }
    $(".situations").onclick = event => {
      const button = event.target.closest("button");
      if (button) select(byId(symptomes,button.dataset.symptom));
    };
    select(symptomes[0]);
  }

  function timeline() {
    const groups = [["ABC","Études chez l’humain"],["D","Tissus et cellules humains"],
      ["E","Modèles animaux ou in vitro"],["F","Revues et recommandations"]];
    panel.innerHTML = `<div class="tool-filters">${search("year-search","Auteur, mécanisme, résultat…")}
      ${filter("study-group","Tous les travaux",groups)}
      <select id="sort-year" aria-label="Ordre chronologique"><option value="1">Plus anciens d’abord</option>
      <option value="-1">Plus récents d’abord</option></select></div>
      <div class="tally"><span id="year-count" role="status"></span>${download("data/etudes.csv","Études CSV")}</div>
      <div id="timeline"></div>`;
    function render() {
      const group = $("#study-group").value;
      const studies = data.studies.filter(s => (!group || group.includes(s.niveau_preuve[0]))
        && matches("#year-search", s.annee, s.premier_auteur, s.identifiant, s.voie_etudiee,
          s.population, s.resultat_cle, s.type_etude, s.pays, s.biomarqueur_principal))
        .sort((a,b) => (a.annee - b.annee) * Number($("#sort-year").value));
      $("#year-count").textContent = count(studies.length, "publication");
      let previous;
      $("#timeline").innerHTML = studies.map(s => {
        const first = s.annee !== previous;
        previous = s.annee;
        return `<div class="event">
          <time datetime="${esc(s.annee)}">${first ? esc(s.annee) : ""}</time>
          <a href="#etudes/${esc(s.id)}">
            <span class="tag">${esc(s.type_etude)} · ${esc(s.pays)}</span>
            <h2>${esc(s.voie_etudiee)} <em>· ${esc(s.premier_auteur)}</em></h2>
            <p>${esc(s.resultat_cle)}</p><span class="more">Limites et sources ${icon("arrow")}</span>
          </a></div>`;
      }).join("");
    }
    $("#year-search").oninput = $("#study-group").onchange = $("#sort-year").onchange = render;
    render();
  }

  function watch() {
    const w = data.veille;
    const labels = {
      analyse:"Retenue pour le bilan", registre:"Essai ajouté au suivi", contexte:"Contexte",
      cite:"Déjà cité par DOI", hors_champ:"Hors périmètre", incertain:"À vérifier", attente:"À trier"
    };
    const decision = row => row.tri?.decision || "attente";
    const choices = Object.entries(labels).flatMap(([key,label]) => {
      const n = w.candidats.filter(r => decision(r) === key).length;
      return n ? [[key, label + " (" + n + ")"]] : [];
    });
    const screened = w.candidats.filter(r => r.tri).length;
    const date = new Date(w.date).toLocaleDateString("fr-FR",{dateStyle:"long",timeZone:"UTC"});
    const origins = {pubmed:"PubMed", europe_pmc:"Europe PMC", clinicaltrials:"ClinicalTrials.gov"};
    panel.innerHTML = `<div class="watch-summary">
        <div><p class="tag">Relevé du ${esc(date)}</p>
          <h2>${screened} sur ${w.candidats.length} références triées</h2>
          <p>Sur ${w.distincts} résultats distincts, ${w.connus} ont été reconnus automatiquement lors de ce relevé. Les autres figurent ci-dessous avec leur statut de lecture.</p>
          <a class="next" href="${esc(articles.get("revue/veille-alimentation.md").url)}">Lire le bilan sur les régimes ${icon("arrow")}</a></div>
        <div class="counts">${Object.entries(origins).map(([key,title]) =>
          `<span><strong>${w.totaux[key]}</strong>${title}</span>`).join("")}</div></div>
      <details class="queries"><summary>Comment fonctionne la veille mensuelle ?</summary>
        <p>Le 2 de chaque mois, GitHub Actions interroge trois bases et compare les identifiants au relevé publié.
        La recherche vise les publications depuis 2025 et les essais sans limite de date.
        Elle peut manquer des travaux ou inclure des prépublications, des études animales et des sujets voisins.
        Les titres sont repris dans leur langue d’origine.</p>
        <p>Les nouvelles notices sont proposées à la relecture. Une personne doit vérifier les résultats et valider une mise à jour avant publication.
        <a href="${esc(workspace.dataset.workflow)}">Consulter les exécutions</a></p>
        ${Object.entries(origins).map(([key,title]) => `<h3>${title}</h3><code>${esc(w.requetes[key])}</code>`).join("")}
      </details><div class="tool-filters">${search("watch-search","Titre, DOI ou identifiant…")}
      ${filter("watch-origin","Toutes les bases",Object.values(origins).map(v => [v,v]))}
      ${filter("watch-decision","Toutes les décisions",choices)}</div>
      <div class="tally"><span id="watch-count" role="status"></span>
        <div class="links">${download("revue/tri-veille.tsv","Journal TSV")} ${download("data/veille.json","Relevé JSON")}</div></div>
      <div id="candidates"></div>`;
    function render() {
      const origin = $("#watch-origin").value;
      const candidates = w.candidats.filter(r => (!origin || r.origines.includes(origin))
        && (!$("#watch-decision").value || decision(r) === $("#watch-decision").value)
        && matches("#watch-search",r.titre,r.annee,r.id,r.doi,r.pmcid,r.tri?.motif));
      $("#watch-count").textContent = count(candidates.length, "référence");
      $("#candidates").innerHTML = candidates.map(r => `<a href="${esc(r.url)}" rel="noopener noreferrer" target="_blank">
        <span class="tag">${esc(r.origines.join(" · "))}${r.annee ? " · " + esc(r.annee) : ""}</span>
        <strong>${esc(r.titre)} ${icon("link")}</strong>
        <span class="muted">${esc(r.id)}${r.doi ? " · " + esc(r.doi) : ""}</span>
        <span class="screened">${labels[decision(r)]}${r.tri ? " · " + esc(r.tri.lecture) : ""}</span>
        ${r.tri ? `<p>${esc(r.tri.motif)}</p>` : ""}</a>`).join("");
    }
    $("#watch-search").oninput = $("#watch-origin").onchange = $("#watch-decision").onchange = render;
    render();
  }

  const views = {
    carte:["Carte des mécanismes","Sélectionnez un élément pour suivre ses liens avec l’histamine. Les flèches décrivent des rôles biologiques ou des hypothèses. Elles ne prédisent pas vos symptômes.", map],
    aliments:["Histamine dans les aliments",`Explorez ${data.aliments.length} catégories de produits analysés en Espagne. Les concentrations varient d’un échantillon à l’autre. Aucune valeur ne détermine ce que vous pouvez manger.`, foods],
    regimes:["Régimes alimentaires","Les listes de compatibilité et les analyses alimentaires répondent à des questions différentes. Ces repères ne prescrivent aucun régime.", diets],
    referentiels:["Référentiels internationaux","Quels guides et études citent la liste, la fiche ou le site de la SIGHI ?", guidelines],
    hypotheses:["Comparer deux hypothèses","Choisissez deux pistes pour confronter les résultats et leurs limites. Plusieurs mécanismes peuvent coexister. La comparaison ne donne pas de probabilité individuelle.", compare],
    symptomes:["Explorer les symptômes","Choisissez une situation pour préparer une consultation. Cet outil ne pose aucun diagnostic et n’enregistre pas votre sélection.", symptoms],
    chronologie:["Chronologie des études","Parcourez une sélection de travaux par année de publication. Ouvrez une étude pour voir les limites, la population et les sources.", timeline],
    veille:["Veille bibliographique","Le tri indique pourquoi une référence a été retenue ou écartée. Une sélection par titre ne suffit pas à valider un résultat clinique.", watch]
  };
  function open(page, id) {
    const active = Object.hasOwn(views, page);
    workspace.hidden = !active;
    const changed = page !== workspace.dataset.view;
    if (workspace.dataset.view && changed) {
      diagramObserver?.disconnect();
      panel.replaceChildren();
    }
    workspace.dataset.view = active ? page : "";
    if (!active) return false;
    $("#home").hidden = $("#browse").hidden = true;
    $$(".bar [data-nav]").forEach(a => a.removeAttribute("aria-current"));
    $('[data-nav="outils"]').setAttribute("aria-current","page");
    const section = ["regimes","referentiels"].includes(page) ? "aliments" : page;
    $("#food-tabs").hidden = section !== "aliments";
    $$("#food-tabs a").forEach(a => {
      if (a.hash.split("/")[0] === "#" + page) a.setAttribute("aria-current","page");
      else a.removeAttribute("aria-current");
    });
    $$("#workspace nav a").forEach(a => {
      if (a.hash === "#" + section) a.setAttribute("aria-current","page");
      else a.removeAttribute("aria-current");
    });
    const [title, intro, render] = views[page];
    document.title = title + " · Atlas Histamine";
    $("#tool-heading").textContent = title;
    $("#tool-intro").textContent = intro;
    render(id);
    if (changed) {
      window.scrollTo(0,0);
      $("#tool-heading").focus({preventScroll:true});
    }
    return true;
  }
  return {open};
}
