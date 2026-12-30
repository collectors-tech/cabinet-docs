(function () {
  var saved = localStorage.getItem("cabinet-docs-theme");
  if (saved === "dark" || (!saved && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
    document.documentElement.setAttribute("data-theme", "dark");
  }
  function updateLabel() {
    var btn = document.getElementById("theme-toggle");
    if (!btn) return;
    var isDark = document.documentElement.getAttribute("data-theme") === "dark";
    btn.textContent = isDark ? "Light" : "Dark";
  }
  document.addEventListener("DOMContentLoaded", function () {
    updateLabel();
    var btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        var isDark = document.documentElement.getAttribute("data-theme") === "dark";
        var next = isDark ? "light" : "dark";
        if (next === "dark") { document.documentElement.setAttribute("data-theme", "dark"); }
        else { document.documentElement.removeAttribute("data-theme"); }
        localStorage.setItem("cabinet-docs-theme", next);
        updateLabel();
      });
    }
    var searchInput = document.getElementById("docs-search-input");
    var resultsEl = document.getElementById("docs-search-results");
    if (searchInput && resultsEl) {
      fetch("/search-index.json").then(function (r) { return r.json(); }).then(function (items) {
        function render(q) {
          var needle = (q || "").trim().toLowerCase();
          var filtered = needle ? items.filter(function (it) { return (it.title + ' ' + it.summary + ' ' + it.text).toLowerCase().indexOf(needle) !== -1; }) : items;
          if (!filtered.length) {
            resultsEl.innerHTML = '<p style="color:var(--text-muted)">No matching documentation articles.</p>';
            return;
          }
          resultsEl.innerHTML = filtered.map(function (it) {
            return '<div class="search-result"><div class="card-cat">' + it.category + '</div><h3><a href="' + it.url + '">' + it.title + '</a></h3><p>' + it.summary + '</p></div>';
          }).join("");
        }
        searchInput.addEventListener("input", function () { render(searchInput.value); });
        render("");
      });
    }
  });
})();
