/* ============================================================
   NHS Operational Incident Command — Client-side JavaScript
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {

  // --- Scenario card expand/collapse ---
  document.querySelectorAll('[data-toggle="scenario"]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var targetId = btn.getAttribute('data-target');
      var preview = document.getElementById(targetId);
      if (!preview) return;

      var isExpanded = preview.classList.contains('is-expanded');
      preview.classList.toggle('is-expanded');
      btn.textContent = isExpanded ? 'Show details' : 'Hide details';
      btn.setAttribute('aria-expanded', String(!isExpanded));
    });
  });

});
