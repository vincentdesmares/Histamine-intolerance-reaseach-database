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

  function foods(id) {
    const rows = data.aliments;
    if (!$("#food-list")) {
      const categories = [...new Set(rows.map(f => f.categorie))].sort((a,b) => a.localeCompare(b,"fr"));
      panel.innerHTML = `<div class="tool-filters">${search("food-search","Rechercher un aliment…")}
        ${filter("food-category","Toutes les catégories",categories.map(c => [c,c]))}
        ${filter("food-status","Tous les résultats",Object.entries(foodStatus))}</div>
        <div class="tally"><span id="food-count" role="status"></span>${download("data/aliments.csv","Données CSV")}</div>
        <div class="duo foods-view"><div id="food-list"></div><div class="sheet" id="food-detail" aria-live="polite"></div></div>`;
      $("#food-search").oninput = $("#food-status").onchange = $("#food-category").onchange = () => {
        const current = $("#food-list a[aria-current=true]")?.hash.split("/")[1];
        render(current, true);
      };
    }
    function render(identifier, filtered) {
      const category = $("#food-category").value, status = $("#food-status").value;
      let list = rows.filter(f => (!category || f.categorie === category) && (!status || f.statut === status)
        && matches("#food-search",f.aliment,f.id));
      if (!filtered && identifier && byId(rows,identifier) && !byId(list,identifier)) {
        $("#food-search").value = $("#food-category").value = $("#food-status").value = "";
        list = rows;
      }
      const selected = byId(list, identifier) || byId(list, "fromage") || list[0];
      if (filtered) history.replaceState(null, "", selected ? "#aliments/" + selected.id : "#aliments");
      $("#food-count").textContent = count(list.length,"aliment");
      $("#food-list").innerHTML = list.map(f => `
        <a href="#aliments/${f.id}" aria-current="${f === selected}">
          <strong>${esc(f.aliment)}</strong>
          <span>${f.statut === "mesure" ? "Moy. " + number(f.moyenne) + " " + f.unite : foodStatus[f.statut]}</span>
        </a>`).join("");
      $("#food-detail").hidden = !selected;
      if (selected) {
        foodDetail(selected);
        const link = $("#food-list a[aria-current=true]");
        const parent = $("#food-list");
        if (link.offsetTop < parent.scrollTop || link.offsetTop + link.clientHeight > parent.scrollTop + parent.clientHeight) {
          parent.scrollTop = link.offsetTop - parent.clientHeight / 3;
        }
        if (!filtered && identifier) link.focus({preventScroll:true});
      } else $("#food-detail").replaceChildren();
    }
    render(id, false);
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
    const date = new Date(w.date).toLocaleDateString("fr-FR",{dateStyle:"long",timeZone:"UTC"});
    const origins = {pubmed:"PubMed", europe_pmc:"Europe PMC", clinicaltrials:"ClinicalTrials.gov"};
    panel.innerHTML = `<div class="watch-summary">
        <div><p class="tag">Relevé du ${esc(date)}</p>
          <h2>${w.candidats.length} références à examiner</h2>
          <p>Sur ${w.distincts} résultats distincts, ${w.connus} étaient déjà répertoriés. Une notice peut apparaître dans plusieurs bases.</p></div>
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
      ${filter("watch-origin","Toutes les bases",Object.values(origins).map(v => [v,v]))}</div>
      <div class="tally"><span id="watch-count" role="status"></span>${download("data/veille.json","Relevé JSON")}</div>
      <div id="candidates"></div>`;
    function render() {
      const origin = $("#watch-origin").value;
      const candidates = w.candidats.filter(r => (!origin || r.origines.includes(origin))
        && matches("#watch-search",r.titre,r.annee,r.id,r.doi,r.pmcid));
      $("#watch-count").textContent = count(candidates.length, "référence");
      $("#candidates").innerHTML = candidates.map(r => `<a href="${esc(r.url)}" rel="noopener noreferrer" target="_blank">
        <span class="tag">${esc(r.origines.join(" · "))}${r.annee ? " · " + esc(r.annee) : ""}</span>
        <strong>${esc(r.titre)} ${icon("link")}</strong>
        <span class="muted">${esc(r.id)}${r.doi ? " · " + esc(r.doi) : ""}</span></a>`).join("");
    }
    $("#watch-search").oninput = $("#watch-origin").onchange = render;
    render();
  }

  const views = {
    carte:["Carte des mécanismes","Sélectionnez un élément pour suivre ses liens avec l’histamine. Les flèches décrivent des rôles biologiques ou des hypothèses. Elles ne prédisent pas vos symptômes.", map],
    aliments:["Histamine dans les aliments",`Explorez ${data.aliments.length} catégories de produits analysés en Espagne. Les concentrations varient d’un échantillon à l’autre. Aucune valeur ne détermine ce que vous pouvez manger.`, foods],
    hypotheses:["Comparer deux hypothèses","Choisissez deux pistes pour confronter les résultats et leurs limites. Plusieurs mécanismes peuvent coexister. La comparaison ne donne pas de probabilité individuelle.", compare],
    symptomes:["Explorer les symptômes","Choisissez une situation pour préparer une consultation. Cet outil ne pose aucun diagnostic et n’enregistre pas votre sélection.", symptoms],
    chronologie:["Chronologie des études","Parcourez une sélection de travaux par année de publication. Ouvrez une étude pour voir les limites, la population et les sources.", timeline],
    veille:["Veille bibliographique","Ces résultats de recherche sont en attente d’évaluation. Ils ne modifient pas les conclusions de l’Atlas.", watch]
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
    $$("#workspace nav a").forEach(a => {
      if (a.hash === "#" + page) a.setAttribute("aria-current","page");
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
