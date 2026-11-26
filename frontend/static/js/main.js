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
    globalSearch.addEventListener('keypress', (e) => {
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
