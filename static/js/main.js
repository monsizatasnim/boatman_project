document.addEventListener('DOMContentLoaded', function () {
  const sidebar = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebarOverlay = document.getElementById('sidebarOverlay');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => { sidebar.classList.toggle('open'); sidebarOverlay.classList.toggle('show'); });
    if (sidebarOverlay) { sidebarOverlay.addEventListener('click', () => { sidebar.classList.remove('open'); sidebarOverlay.classList.remove('show'); }); }
  }
  document.querySelectorAll('.alert-auto-dismiss').forEach(alert => {
    setTimeout(() => { if (alert) { alert.style.transition = 'opacity 0.5s'; alert.style.opacity = '0'; setTimeout(() => alert.remove(), 500); } }, 4000);
  });
  const geoBtn = document.getElementById('getLocationBtn');
  if (geoBtn) {
    geoBtn.addEventListener('click', function () {
      if (navigator.geolocation) {
        geoBtn.innerHTML = '<span class="loading-spinner"></span> অবস্থান নির্ণয়...';
        navigator.geolocation.getCurrentPosition(
          function (pos) {
            document.getElementById('id_latitude').value = pos.coords.latitude;
            document.getElementById('id_longitude').value = pos.coords.longitude;
            document.getElementById('id_location').value = `অক্ষাংশ: ${pos.coords.latitude.toFixed(4)}, দ্রাঘিমাংশ: ${pos.coords.longitude.toFixed(4)}`;
            geoBtn.innerHTML = 'অবস্থান পাওয়া গেছে!'; geoBtn.classList.add('btn-success');
          },
          function () { geoBtn.innerHTML = 'অবস্থান পাওয়া যায়নি'; geoBtn.classList.add('btn-danger'); }
        );
      }
    });
  }
  const earningsChartEl = document.getElementById('earningsChart');
  if (earningsChartEl && typeof Chart !== 'undefined') {
    const chartData = JSON.parse(earningsChartEl.dataset.chart || '[]');
    new Chart(earningsChartEl, {
      type: 'bar',
      data: {
        labels: chartData.map(d => d.month_bn || d.month),
        datasets: [
          { label: 'আয় (টাকা)', data: chartData.map(d => d.earning), backgroundColor: 'rgba(0,119,182,0.8)', borderColor: '#0077b6', borderWidth: 2, borderRadius: 8, yAxisID: 'y' },
          { label: 'যাত্রা সংখ্যা', data: chartData.map(d => d.trips), backgroundColor: 'rgba(0,180,216,0.3)', borderColor: '#00b4d8', borderWidth: 2, type: 'line', tension: 0.4, yAxisID: 'y1' }
        ]
      },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'top' } }, scales: { y: { type: 'linear', position: 'left', ticks: { callback: v => '\u09F3' + v } }, y1: { type: 'linear', position: 'right', grid: { drawOnChartArea: false } } } }
    });
  }
  const dashChartEl = document.getElementById('dashChart');
  if (dashChartEl && typeof Chart !== 'undefined') {
    const chartData = JSON.parse(dashChartEl.dataset.chart || '[]');
    new Chart(dashChartEl, {
      type: 'line',
      data: { labels: chartData.map(d => d.month), datasets: [{ label: 'মাসিক আয়', data: chartData.map(d => d.earning), borderColor: '#0077b6', backgroundColor: 'rgba(0,119,182,0.15)', borderWidth: 3, tension: 0.4, fill: true, pointBackgroundColor: '#0077b6', pointRadius: 5 }] },
      options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { ticks: { callback: v => '\u09F3' + v } } } }
    });
  }
  const sosForm = document.getElementById('sosForm');
  if (sosForm) { sosForm.addEventListener('submit', function (e) { if (!confirm('আপনি কি সত্যিই জরুরি সংকেত পাঠাতে চান?')) e.preventDefault(); }); }
  document.querySelectorAll('.trip-action-form').forEach(form => {
    form.addEventListener('submit', function (e) {
      const action = this.dataset.action;
      let msg = 'আপনি কি নিশ্চিত?';
      if (action === 'delete') msg = 'এই যাত্রা মুছে ফেলতে চান?';
      if (action === 'complete') msg = 'যাত্রা সম্পন্ন করতে চান?';
      if (!confirm(msg)) e.preventDefault();
    });
  });
  document.querySelectorAll('.animate-number').forEach(el => {
    const target = parseInt(el.dataset.target || el.textContent);
    const step = target / (1500 / 16); let current = 0;
    const timer = setInterval(() => { current += step; if (current >= target) { current = target; clearInterval(timer); } el.textContent = Math.floor(current).toLocaleString(); }, 16);
  });
  const clock = document.getElementById('liveClock');
  if (clock) { const updateClock = () => { clock.textContent = new Date().toLocaleTimeString('bn-BD', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true }); }; updateClock(); setInterval(updateClock, 1000); }
  const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  if (tooltipTriggerList.length) { tooltipTriggerList.forEach(el => new bootstrap.Tooltip(el)); }
});
function readText(text) {
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'bn-BD'; utterance.rate = 0.85;
    window.speechSynthesis.speak(utterance);
  }
}
