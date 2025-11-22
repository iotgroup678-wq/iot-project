function toggleRecognition() {
  fetch('/api/toggle_recognition', {
    method: 'POST'
  })
  .then(response => response.json())
  .then(data => {
    const btn = document.getElementById('toggleBtn');
    if (data.status === 'enabled') {
      btn.textContent = 'Disable Recognition';
      btn.classList.remove('btn-primary');
      btn.classList.add('btn-secondary');
    } else {
      btn.textContent = 'Enable Recognition';
      btn.classList.remove('btn-secondary');
      btn.classList.add('btn-primary');
    }
  })
  .catch(error => console.error('Error:', error));
}
function refreshLogs() {
  fetch('/api/logs')
    .then(response => response.json())
    .then(data => {
      const tbody = document.querySelector('.log-table tbody');
      if (tbody && data.length > 0) {
        tbody.innerHTML = data.slice(0, 10).map(log => `
          <tr>
            <td>${log.timestamp}</td>
            <td>${log.user_name}</td>
            <td><span class="badge badge-${log.status}">${log.status.toUpperCase()}</span></td>
            <td>${log.confidence}</td>
          </tr>
        `).join('');
      }
    });
}
if (window.location.pathname === '/') {
  setInterval(refreshLogs, 5000);
}
