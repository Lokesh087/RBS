// app/static/js/main.js – Core Client-Side Interactions

document.addEventListener('DOMContentLoaded', () => {
  // Mobile sidebar toggle
  const menuToggle = document.getElementById('menuToggle');
  const sidebar = document.getElementById('appSidebar');
  if (menuToggle && sidebar) {
    menuToggle.addEventListener('click', () => {
      sidebar.classList.toggle('active');
    });
  }

  // Auto-dismiss alert notifications
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.opacity = '0';
      alert.style.transition = 'opacity 0.4s ease';
      setTimeout(() => alert.remove(), 400);
    }, 4500);
  });

  // Global search input enter key
  const globalSearch = document.getElementById('globalSearchInput');
  if (globalSearch) {
    globalSearch.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        const q = globalSearch.value.trim().toLowerCase();
        if (q.includes('menu') || q.includes('item') || q.includes('food') || q.includes('price')) {
          window.location.href = '/menu?q=' + encodeURIComponent(q);
        } else if (q.includes('order')) {
          window.location.href = '/orders';
        } else if (q.includes('bill') || q.includes('inv')) {
          window.location.href = '/billing-history?q=' + encodeURIComponent(q);
        } else if (q.includes('cust')) {
          window.location.href = '/customers?q=' + encodeURIComponent(q);
        } else if (q.includes('bug')) {
          window.location.href = '/bugs?q=' + encodeURIComponent(q);
        } else if (q.includes('log')) {
          window.location.href = '/logs?q=' + encodeURIComponent(q);
        } else {
          window.location.href = '/menu?q=' + encodeURIComponent(q);
        }
      }
    });
  }

  // Instant defect filtering; the GET form remains usable when JavaScript is off.
  const bugFilterForm = document.getElementById('bugFilterForm');
  if (bugFilterForm) {
    const search = document.getElementById('bugSearchInput');
    const moduleSelect = bugFilterForm.elements.namedItem('module');
    const severitySelect = bugFilterForm.elements.namedItem('severity');
    const count = document.getElementById('bugFilterCount');
    const mainRows = Array.from(document.querySelectorAll('.bug-main-row'));
    const detailsById = new Map(Array.from(document.querySelectorAll('.bug-detail-row'))
      .map(row => [row.dataset.bugId, row]));

    const applyBugFilters = () => {
      const query = (search?.value || '').trim().toLowerCase();
      const module = moduleSelect?.value || 'All';
      const severity = severitySelect?.value || 'All';
      let visible = 0;
      mainRows.forEach(row => {
        const matches = (!query || row.dataset.search.includes(query))
          && (module === 'All' || row.dataset.module === module.toLowerCase())
          && (severity === 'All' || row.dataset.severity === severity.toLowerCase());
        row.hidden = !matches;
        const details = detailsById.get(row.dataset.bugId);
        if (details) details.hidden = !matches;
        if (matches) visible += 1;
      });
      if (count) count.textContent = `Showing ${visible} of ${mainRows.length} defects`;
    };

    bugFilterForm.addEventListener('submit', event => event.preventDefault());
    search?.addEventListener('input', applyBugFilters);
    moduleSelect?.addEventListener('change', applyBugFilters);
    severitySelect?.addEventListener('change', applyBugFilters);
    applyBugFilters();
  }

  // Keep improvement tabs accessible to keyboard and assistive technology.
  document.querySelectorAll('[data-tqm-tab]').forEach(button => {
    button.addEventListener('click', () => {
      document.querySelectorAll('[data-tqm-tab]').forEach(tab => {
        tab.setAttribute('aria-selected', String(tab === button));
      });
    });
  });
});

// Modal helpers
function openModal(id) {
  const modal = document.getElementById(id);
  if (modal) {
    modal.classList.add('active');
  }
}

function closeModal(id) {
  const modal = document.getElementById(id);
  if (modal) {
    modal.classList.remove('active');
  }
}

// Password toggle helper
function togglePasswordVisibility(fieldId, btn) {
  const input = document.getElementById(fieldId);
  if (input) {
    if (input.type === 'password') {
      input.type = 'text';
      btn.innerText = '🙈';
    } else {
      input.type = 'password';
      btn.innerText = '👁';
    }
  }
}

// Confirm dialog helper
function confirmAction(message, formElement) {
  if (confirm(message)) {
    formElement.submit();
  }
}
