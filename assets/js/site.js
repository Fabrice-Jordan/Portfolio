/* Portfolio de ATANGANA ATANGANA Fabrice : comportements communs */
(function () {
  "use strict";

  /* ===== COORDONNÉES : seul endroit à modifier pour l'e-mail et LinkedIn =====
     Laisser une valeur vide ("") pour ne pas afficher le bouton correspondant. */
  var CONTACT = {
    email: "afabrice268@gmail.com",
    linkedin: "",
    github: "https://github.com/Fabrice-Jordan"
  };

  var root = document.documentElement;

  /* ----- Thème clair / sombre ----- */
  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t) return t;
    return "light";
  }
  var toggle = document.getElementById("theme-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* stockage indisponible */ }
    });
  }

  /* ----- Coordonnées ----- */
  function link(href, label, cls) {
    var a = document.createElement("a");
    a.href = href;
    a.textContent = label;
    if (cls) a.className = cls;
    if (/^https?:/.test(href)) { a.rel = "noopener"; }
    return a;
  }
  var boxes = document.querySelectorAll("[data-contact]");
  Array.prototype.forEach.call(boxes, function (box) {
    var asButtons = box.getAttribute("data-contact") === "buttons";
    var items = [];
    if (CONTACT.email) items.push(["mailto:" + CONTACT.email, CONTACT.email]);
    if (CONTACT.linkedin) items.push([CONTACT.linkedin, "LinkedIn"]);
    if (CONTACT.github) items.push([CONTACT.github, "GitHub"]);
    box.textContent = "";
    items.forEach(function (it, i) {
      box.appendChild(link(it[0], it[1], asButtons ? (i === 0 ? "btn p" : "btn") : ""));
    });
  });

  /* ----- Filtre des projets ----- */
  var chips = document.getElementById("chips");
  if (chips) {
    var cards = document.querySelectorAll("[data-themes]");
    chips.addEventListener("click", function (e) {
      var b = e.target.closest(".chip");
      if (!b) return;
      var f = b.getAttribute("data-f");
      Array.prototype.forEach.call(chips.querySelectorAll(".chip"), function (c) {
        c.setAttribute("aria-pressed", c === b ? "true" : "false");
      });
      Array.prototype.forEach.call(cards, function (c) {
        var themes = c.getAttribute("data-themes").split("|");
        c.hidden = !(f === "all" || themes.indexOf(f) !== -1);
      });
    });
  }

  /* ----- CV : masquer le bouton seulement si le PDF est absent (erreur 404) ----- */
  var cv = document.getElementById("cv-link");
  if (cv && window.fetch) {
    fetch(cv.getAttribute("href"), { method: "HEAD" })
      .then(function (r) {
        if (r.status === 404) {
          cv.hidden = true;
          var m = document.getElementById("cv-missing");
          if (m) m.hidden = false;
        }
      })
      .catch(function () { /* ouverture en local : on laisse le bouton visible */ });
  }
})();

/* Compétences : tout déplier / replier */
(function(){var b=document.getElementById("open-all");if(!b)return;
b.addEventListener("click",function(){var open=b.getAttribute("aria-pressed")!=="true";
document.querySelectorAll(".cgrid details").forEach(function(d){d.open=open});
b.setAttribute("aria-pressed",open?"true":"false");b.textContent=open?"Tout replier":"Tout déplier"})})();
