/* django-naija-geo: chained <select> boxes, no dependencies. */
(function () {
  "use strict";

  function option(value, text) {
    var o = document.createElement("option");
    o.value = value;
    o.textContent = text;
    return o;
  }

  function reset(select, placeholder) {
    select.innerHTML = "";
    select.appendChild(option("", placeholder || select.dataset.naijaEmpty || "---------"));
  }

  function load(child, parentValue) {
    var token = (child._naijaToken || 0) + 1;
    child._naijaToken = token;
    if (!parentValue) {
      reset(child);
      child.disabled = true;
      child.dispatchEvent(new Event("change", { bubbles: true }));
      return;
    }
    reset(child, "Loading…");
    child.disabled = true;
    var url = child.dataset.naijaUrl + "?" + encodeURIComponent(child.dataset.naijaParam) + "=" + encodeURIComponent(parentValue);
    fetch(url, { headers: { Accept: "application/json" }, credentials: "same-origin" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) {
        if (child._naijaToken !== token) return; // a newer request superseded this one
        reset(child);
        data.results.forEach(function (row) { child.appendChild(option(row.id, row.name)); });
        child.disabled = data.results.length === 0;
        child.dispatchEvent(new Event("change", { bubbles: true }));
      })
      .catch(function () {
        if (child._naijaToken !== token) return;
        reset(child, "Could not load options");
      });
  }

  function bind(child) {
    if (child._naijaBound) return;
    var parent = document.getElementById(child.dataset.naijaParent);
    if (!parent) return;
    child._naijaBound = true;
    if (!parent.value) child.disabled = true;
    parent.addEventListener("change", function () { load(child, parent.value); });
  }

  function init(root) {
    (root || document).querySelectorAll("select[data-naija-parent]").forEach(bind);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { init(); });
  else init();
  // Re-bind after Django admin inlines or HTMX swaps add new forms.
  document.addEventListener("formset:added", function (e) { init(e.target); });
  document.addEventListener("htmx:afterSwap", function (e) { init(e.target); });
  window.naijaGeo = { init: init };
})();
