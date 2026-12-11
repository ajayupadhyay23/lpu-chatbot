/**
 * static/admin.js
 * ===============
 * Dashboard Controller for Administrative Analytics & Chart.js Visualizations.
 */

(function () {
  'use strict';

  let layersChart = null;
  let confidenceChart = null;

  async function loadDashboardData() {
    try {
      const response = await fetch('/admin/data');
      const data = await response.json();

      // 1. Update KPI Values
      document.getElementById('kpi-total').textContent = data.total_chats;
      document.getElementById('kpi-answer-rate').textContent = data.strict_answer_rate + '%';
      document.getElementById('kpi-version').textContent = data.active_version.toUpperCase();

      const upVotes = (data.feedback && data.feedback.up) || 0;
      const downVotes = (data.feedback && data.feedback.down) || 0;
      document.getElementById('kpi-feedback').textContent = `👍 ${upVotes} | 👎 ${downVotes}`;

      // 2. Render Layer Distribution Bar Chart
      renderLayersChart(data.layer_stats);

      // 3. Render Confidence Doughnut Chart
      renderConfidenceChart(data.confidence_stats);

      // 4. Populate Version Comparison Table
      populateVersionTable(data.version_stats);

      // 5. Populate Low Confidence Queries Table
      populateLowConfTable(data.low_confidence_queries);

      // 6. Populate Submitted Online Applications Table
      populateApplicationsTable(data.total_applications, data.recent_applications);

    } catch (err) {
      console.error('Failed to load admin metrics:', err);
    }
  }

  function renderLayersChart(layerStats) {
    const ctx = document.getElementById('layersChart').getContext('2d');
    const layers = ['L1_INTENT_RULES', 'L2_FAQ_MATCHER', 'L3_ENTITY_ANSWER', 'L4_CONTEXT_ANSWER', 'L5_SMART_GUIDED_REPLY', 'L6_SMALLTALK'];
    const friendlyLabels = ['L1 Rules', 'L2 FAQ Matcher', 'L3 Entity Card', 'L4 Context Memory', 'L5 Guided Reply', 'L6 Smalltalk'];
    const counts = layers.map(l => (layerStats && layerStats[l]) || 0);

    if (layersChart) layersChart.destroy();

    layersChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: friendlyLabels,
        datasets: [{
          label: 'Invocations',
          data: counts,
          backgroundColor: [
            'rgba(34, 197, 94, 0.75)',
            'rgba(56, 189, 248, 0.75)',
            'rgba(99, 102, 241, 0.75)',
            'rgba(234, 179, 8, 0.75)',
            'rgba(255, 119, 0, 0.75)',
            'rgba(168, 85, 247, 0.75)'
          ],
          borderColor: '#ff7700',
          borderWidth: 1,
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          x: {
            ticks: { color: '#94a3b8', font: { family: 'Poppins', size: 10 } },
            grid: { display: false }
          },
          y: {
            beginAtZero: true,
            ticks: { color: '#94a3b8', font: { family: 'Poppins', size: 11 } },
            grid: { color: 'rgba(255, 255, 255, 0.06)' }
          }
        }
      }
    });
  }

  function renderConfidenceChart(confStats) {
    const ctx = document.getElementById('confidenceChart').getContext('2d');
    if (confidenceChart) confidenceChart.destroy();

    const high = (confStats && confStats.high) || 0;
    const med = (confStats && confStats.medium) || 0;
    const low = (confStats && confStats.low) || 0;
    const total = high + med + low;

    const dataArr = total > 0 ? [high, med, low] : [1, 0, 0];
    const colors = total > 0 ? ['#22c55e', '#eab308', '#f97316'] : ['#334155', '#1e293b', '#0f172a'];

    confidenceChart = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: total > 0 ? ['High (L1-L3)', 'Medium (L4)', 'Low (L5-L6)'] : ['No Data', '', ''],
        datasets: [{
          data: dataArr,
          backgroundColor: colors,
          borderWidth: 0
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: { color: '#cbd5e1', font: { family: 'Poppins', size: 12 } }
          }
        },
        cutout: '70%'
      }
    });
  }

  function populateVersionTable(versionStats) {
    const tbody = document.getElementById('version-table-body');
    if (!tbody) return;

    if (!versionStats || versionStats.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No version log entries recorded yet.</td></tr>';
      return;
    }

    let rowsHtml = '';
    versionStats.forEach(v => {
      const isV2 = v.version === 'v2';
      const badgeStyle = isV2 ? 'background:rgba(34,197,94,0.2);color:#4ade80;' : 'background:rgba(255,119,0,0.2);color:#ff9933;';
      const label = isV2 ? 'Enhanced Model' : 'Baseline Model';

      rowsHtml += `
        <tr>
          <td><strong>${v.version.toUpperCase()}</strong></td>
          <td>${v.total}</td>
          <td>${v.answered}</td>
          <td><strong>${v.rate}%</strong></td>
          <td><span style="padding:3px 8px;border-radius:6px;font-size:0.75rem;${badgeStyle}">${label}</span></td>
        </tr>
      `;
    });

    tbody.innerHTML = rowsHtml;
  }

  function populateLowConfTable(lowQueries) {
    const tbody = document.getElementById('low-conf-table-body');
    if (!tbody) return;

    if (!lowQueries || lowQueries.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; color: var(--text-muted); padding: 18px;">All queries matched with High or Medium confidence!</td></tr>';
      return;
    }

    let rowsHtml = '';
    lowQueries.forEach(item => {
      const timeStr = item.timestamp ? item.timestamp.replace('T', ' ').substring(0, 19) : '-';
      rowsHtml += `
        <tr>
          <td>#${item.id}</td>
          <td><strong>${item.user_message}</strong></td>
          <td><code>${item.cleaned_message}</code></td>
          <td><span style="color:#38bdf8;">${item.layer_used}</span></td>
          <td>${item.bot_version.toUpperCase()}</td>
          <td>${timeStr}</td>
          <td><span class="badge-tag">Low Confidence</span></td>
        </tr>
      `;
    });

    tbody.innerHTML = rowsHtml;
  }

  function populateApplicationsTable(totalCount, recentApps) {
    const countEl = document.getElementById('applications-count');
    if (countEl) countEl.textContent = totalCount || 0;

    const tbody = document.getElementById('applications-table-body');
    if (!tbody) return;

    if (!recentApps || recentApps.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" style="text-align: center; color: var(--text-muted); padding: 20px;">No online applications submitted yet. Use the "Online Form" on the chat page to submit one!</td></tr>';
      return;
    }

    let rowsHtml = '';
    recentApps.forEach(app => {
      const timeStr = app.timestamp ? app.timestamp.replace('T', ' ').substring(0, 19) : '-';
      const scholarshipColor = app.scholarship_awarded && app.scholarship_awarded.includes('%') ? '#4ade80' : '#cbd5e1';
      rowsHtml += `
        <tr>
          <td><strong style="color: #ff9933;">${app.app_number}</strong></td>
          <td><strong>${app.name}</strong></td>
          <td><span style="font-size: 0.8rem;">${app.phone}<br><span style="color:var(--text-muted);">${app.email}</span></span></td>
          <td><span style="color: #38bdf8; font-weight: 600;">${app.programme.toUpperCase()}</span></td>
          <td>${app.percentage}%</td>
          <td><span style="color: ${scholarshipColor}; font-weight: 600;">${app.scholarship_awarded}</span></td>
          <td>${app.hostel_preference}</td>
          <td style="font-size: 0.78rem; color: var(--text-muted);">${timeStr}</td>
        </tr>
      `;
    });

    tbody.innerHTML = rowsHtml;
  }

  // Load metrics immediately and poll every 8 seconds
  loadDashboardData();
  setInterval(loadDashboardData, 8000);
})();
