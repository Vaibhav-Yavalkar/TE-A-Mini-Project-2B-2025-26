/* Flight Price Predictor - Vanilla HTML/CSS/JS */
const API_BASE = window.location.origin;

async function get(path, params) {
  const url = new URL(path, API_BASE);
  if (params) Object.keys(params).forEach(k => url.searchParams.set(k, params[k]));
  const r = await fetch(url);
  const data = await r.json().catch(() => null);
  if (!r.ok) {
    const d = data?.detail;
    const msg = typeof d === 'string' ? d : Array.isArray(d) ? d.map(x => x.msg || x).join(', ') : r.statusText;
    throw new Error(msg || 'Request failed');
  }
  return data;
}

async function post(path, body) {
  const r = await fetch(new URL(path, API_BASE), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });
  const data = await r.json().catch(() => null);
  if (!r.ok) {
    const d = data?.detail;
    const msg = typeof d === 'string' ? d : Array.isArray(d) ? d.map(x => x.msg || x).join(', ') : r.statusText;
    throw new Error(msg || 'Request failed');
  }
  return data;
}

let options = null;
let optionsError = '';

async function loadOptions() {
  try {
    options = await get('/meta/options');
  } catch (err) {
    optionsError = err?.message || 'Unable to load dropdown options.';
  }
}

function populateSelect(selId, items, placeholder) {
  const sel = document.getElementById(selId);
  if (!sel) return;
  const current = sel.value;
  sel.innerHTML = `<option value="">${placeholder || 'Select'}</option>`;
  (items || []).forEach(x => {
    const o = document.createElement('option');
    o.value = x;
    o.textContent = x;
    sel.appendChild(o);
  });
  if (items && items.includes(current)) sel.value = current;
}

function showError(id, msg) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = msg || '';
  el.style.display = msg ? 'block' : 'none';
}

function showEl(id, show) {
  const el = document.getElementById(id);
  if (el) el.style.display = show ? 'block' : 'none';
}

// Routing
const pages = ['home','predict','analytics','insights','recommendations','tools','alerts','overpriced','about'];

function showPage(name) {
  pages.forEach(p => {
    const page = document.getElementById('page-' + p);
    const link = document.querySelector('.nav-link[href="#' + p + '"]');
    if (page) page.classList.toggle('active', p === name);
    if (link) link.classList.toggle('active', p === name);
  });
}

function route() {
  const hash = (location.hash || '#home').slice(1) || 'home';
  const page = pages.includes(hash) ? hash : 'home';
  showPage(page);
  if (page === 'analytics') loadAnalytics();
}

// Home
async function loadHome() {
  try {
    const s = await get('/stats/summary');
    document.getElementById('home-records').textContent = s.flights.toLocaleString('en-IN');
    document.getElementById('home-avg').textContent = '₹' + s.avg_price.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    document.getElementById('home-max').textContent = '₹' + s.max_price.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    document.getElementById('home-airlines').textContent = s.airlines;
    showError('home-error', '');
  } catch (err) {
    showError('home-error', err?.message || 'Unable to load dataset stats.');
  }
}

// Predict
async function handlePredict(e) {
  e.preventDefault();
  const form = e.target;
  const btn = document.getElementById('predict-btn');
  const errEl = document.getElementById('predict-error');
  const resEl = document.getElementById('predict-result');
  const priceEl = document.getElementById('predict-price');

  btn.disabled = true;
  btn.textContent = 'Predicting...';
  showError('predict-error', '');
  resEl.style.display = 'none';

  const payload = {
    airline: form.airline.value,
    source: form.source.value,
    destination: form.destination.value,
    date_of_journey: form.date_of_journey.value,
    dep_time: form.dep_time.value,
    arrival_time: form.arrival_time.value,
    duration: Number(form.duration.value),
    total_stops: Number(form.total_stops.value),
    additional_info: form.additional_info.value || 'No Info'
  };

  try {
    const data = await post('/predict', payload);
    const price = Number(data?.price ?? data?.prediction ?? 0);
    priceEl.textContent = '₹' + price.toLocaleString('en-IN', { maximumFractionDigits: 0 });
    resEl.style.display = 'block';
  } catch (err) {
    errEl.textContent = err?.message || 'Prediction failed. Ensure backend is running on ' + API_BASE;
    errEl.style.display = 'block';
  } finally {
    btn.disabled = false;
    btn.textContent = '🚀 Predict';
  }
}

// Analytics
let chartHistogram = null;
let chartAirlines = null;

async function loadAnalytics() {
  showError('analytics-error', '');
  try {
    const [summary, dist, airlines] = await Promise.all([
      get('/stats/summary'),
      get('/stats/price-distribution'),
      get('/stats/airline-avg')
    ]);

    document.getElementById('analytics-summary').style.display = 'grid';
    document.getElementById('a-flights').textContent = summary.flights.toLocaleString('en-IN');
    document.getElementById('a-avg').textContent = '₹' + summary.avg_price.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    document.getElementById('a-max').textContent = '₹' + summary.max_price.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    document.getElementById('a-airlines').textContent = summary.airlines;

    // Histogram
    const labels = [];
    const { bins, counts } = dist;
    for (let i = 0; i < bins.length - 1; i++) {
      const mid = (bins[i] + bins[i + 1]) / 2;
      labels.push('₹' + mid.toFixed(0));
    }
    if (chartHistogram) chartHistogram.destroy();
    chartHistogram = new Chart(document.getElementById('chart-histogram'), {
      type: 'bar',
      data: {
        labels,
        datasets: [{ label: 'Flights', backgroundColor: '#667eea', data: counts }]
      },
      options: {
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { display: false } },
          y: { grid: { color: 'rgba(148,163,184,0.15)' }, ticks: { color: '#9ca3af' } }
        }
      }
    });

    // Airlines
    if (chartAirlines) chartAirlines.destroy();
    chartAirlines = new Chart(document.getElementById('chart-airlines'), {
      type: 'bar',
      data: {
        labels: airlines.airlines,
        datasets: [{ label: 'Avg Price', backgroundColor: '#764ba2', data: airlines.avg_prices }]
      },
      options: {
        indexAxis: 'y',
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { color: 'rgba(148,163,184,0.15)' }, ticks: { color: '#9ca3af' } },
          y: { grid: { color: 'rgba(148,163,184,0.15)' }, ticks: { color: '#9ca3af' } }
        }
      }
    });
  } catch (err) {
    showError('analytics-error', err?.message || 'Unable to load analytics.');
  }
}

// Insights
let chartTrend = null;
let chartDemand = null;

async function runInsights() {
  const src = document.getElementById('insights-source').value;
  const dest = document.getElementById('insights-dest').value;
  const airline = document.getElementById('insights-airline').value || undefined;
  if (!src || !dest) return;

  const btn = document.getElementById('insights-btn');
  btn.disabled = true;
  btn.textContent = 'Loading…';
  showError('insights-error', '');

  try {
    const [t, b, d] = await Promise.all([
      get('/insights/trend', { source: src, destination: dest, airline }),
      get('/insights/best-booking-time', { source: src, destination: dest }),
      get('/insights/demand', { source: src, destination: dest })
    ]);

    document.getElementById('insights-trend').textContent = 
      `Direction: ${t.direction} | slope/day: ${t.slope_per_day?.toFixed(2) ?? '—'}`;
    document.getElementById('insights-best').textContent = 
      b.best_weekday ? `Best weekday: ${b.best_weekday} | Best month: ${b.best_month}` : 'No data';
    const ww = d.weekend_vs_weekday;
    document.getElementById('insights-demand').textContent = ww
      ? `Weekend avg: ${ww.weekend_avg?.toFixed?.(0) ?? '—'} | Weekday avg: ${ww.weekday_avg?.toFixed?.(0) ?? '—'}`
      : 'No data';

    if (t.series?.length) {
      if (chartTrend) chartTrend.destroy();
      chartTrend = new Chart(document.getElementById('chart-trend'), {
        type: 'line',
        data: {
          labels: t.series.map(p => p.date),
          datasets: [{ label: 'Avg Price', data: t.series.map(p => p.avg_price), borderColor: '#667eea', tension: 0.3 }]
        },
        options: {
          plugins: { legend: { display: false } },
          scales: {
            x: { ticks: { color: '#9ca3af' } },
            y: { grid: { color: 'rgba(148,163,184,0.15)' }, ticks: { color: '#9ca3af' } }
          }
        }
      });
    }

    if (d.month_avg && Object.keys(d.month_avg).length) {
      if (chartDemand) chartDemand.destroy();
      chartDemand = new Chart(document.getElementById('chart-demand'), {
        type: 'bar',
        data: {
          labels: Object.keys(d.month_avg),
          datasets: [{ label: 'Avg', backgroundColor: '#764ba2', data: Object.values(d.month_avg) }]
        },
        options: {
          plugins: { legend: { display: false } },
          scales: {
            x: { ticks: { color: '#9ca3af' } },
            y: { grid: { color: 'rgba(148,163,184,0.15)' }, ticks: { color: '#9ca3af' } }
          }
        }
      });
    }
  } catch (err) {
    showError('insights-error', err?.message || 'Unable to load insights.');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Run Insights';
  }
}

// Recommendations
async function runRecommendations() {
  const src = document.getElementById('rec-source').value;
  const dest = document.getElementById('rec-dest').value;
  const pref = document.getElementById('rec-pref').value;
  const preferredAirline = pref === 'preferred_airline' ? document.getElementById('rec-airline').value : undefined;
  if (!src || !dest) return;

  const btn = document.getElementById('rec-btn');
  btn.disabled = true;
  btn.textContent = 'Loading…';
  showError('rec-error', '');

  try {
    const params = { source: src, destination: dest, preference: pref, limit: 10 };
    if (preferredAirline) params.preferred_airline = preferredAirline;
    const data = await get('/recommendations', params);
    const items = data.items || [];
    document.getElementById('rec-count').textContent = items.length + ' results';

    const tbody = document.getElementById('rec-tbody');
    tbody.innerHTML = items.length ? items.map(row => `
      <tr>
        <td>${row.airline}</td>
        <td>${row.date_of_journey}</td>
        <td>${row.dep_time}</td>
        <td>${row.arrival_time}</td>
        <td>${row.total_stops}</td>
        <td>${Math.round(row.duration || 0)} min</td>
        <td>₹${Number(row.price || 0).toFixed(0)}</td>
      </tr>
    `).join('') : '<tr><td colspan="7" class="muted-cell">No results — choose route and click "Get recommendations".</td></tr>';
  } catch (err) {
    showError('rec-error', err?.message || 'Unable to load recommendations.');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Get recommendations';
  }
}

// Tools
async function checkBudget() {
  const budget = document.getElementById('tool-budget').value;
  if (!budget || Number(budget) <= 0) return;
  showError('tool-budget-err', '');
  showEl('tool-budget-result', false);
  try {
    const data = await get('/tools/budget', { budget: Number(budget) });
    document.getElementById('tool-budget-badge').textContent = 
      `Flights affordable: ${data.affordable_count} (${data.percentage.toFixed(1)}%)`;
    document.getElementById('tool-budget-result').style.display = 'flex';
  } catch (err) {
    showError('tool-budget-err', err?.message || 'Unable to calculate affordability.');
  }
}

async function compareAirlines() {
  const a1 = document.getElementById('tool-a1').value;
  const a2 = document.getElementById('tool-a2').value;
  if (!a1 || !a2) return;
  showError('tool-compare-err', '');
  showEl('tool-compare-result', false);
  try {
    const data = await get('/tools/compare-airlines', { a1, a2 });
    const html = Object.entries(data).map(([name, info]) =>
      `<span class="badge">${name}: ${info.avg_price != null ? '₹' + info.avg_price.toFixed(0) + ' (' + info.count + ' flights)' : 'no data'}</span>`
    ).join('');
    document.getElementById('tool-compare-result').innerHTML = html;
    document.getElementById('tool-compare-result').style.display = 'flex';
  } catch (err) {
    showError('tool-compare-err', err?.message || 'Unable to compare.');
  }
}

async function analyzeRoute() {
  const src = document.getElementById('tool-src').value;
  const dest = document.getElementById('tool-dest').value;
  if (!src || !dest) return;
  showError('tool-route-err', '');
  showEl('tool-route-result', false);
  try {
    const data = await get('/tools/route-summary', { source: src, destination: dest });
    document.getElementById('tool-route-badge').textContent = 
      'Records: ' + data.count + (data.avg_price != null ? ' | Avg price: ₹' + data.avg_price.toFixed(0) : '');
    document.getElementById('tool-route-result').style.display = 'flex';
  } catch (err) {
    showError('tool-route-err', err?.message || 'Unable to load route.');
  }
}

// Alerts
let alertId = null;

async function createAlert() {
  const src = document.getElementById('alerts-source').value;
  const dest = document.getElementById('alerts-dest').value;
  const budget = Number(document.getElementById('alerts-budget').value);
  const airline = document.getElementById('alerts-airline').value || null;
  if (!src || !dest || budget <= 0) return;

  const btn = document.getElementById('alerts-create-btn');
  btn.disabled = true;
  btn.textContent = 'Working…';
  showError('alerts-error', '');
  document.getElementById('alerts-id-msg').style.display = 'none';
  document.getElementById('alerts-result').style.display = 'none';

  try {
    const data = await post('/alerts', { source: src, destination: dest, budget, airline });
    alertId = data.alert_id;
    document.getElementById('alerts-id').textContent = '#' + alertId;
    document.getElementById('alerts-id-msg').style.display = 'block';
    document.getElementById('alerts-check-btn').disabled = false;
  } catch (err) {
    showError('alerts-error', err?.message || 'Unable to create alert.');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Create alert';
  }
}

async function checkAlert() {
  if (!alertId) return;
  const btn = document.getElementById('alerts-check-btn');
  btn.disabled = true;
  showError('alerts-error', '');
  try {
    const data = await get('/alerts/' + alertId + '/check');
    document.getElementById('alerts-result-value').textContent = data.triggered ? 'Triggered ✅' : 'Not triggered';
    document.getElementById('alerts-result-sub').textContent = 
      `Latest date: ${data.latest_date} | Latest avg: ₹${Number(data.latest_avg_price || 0).toFixed(0)} | Budget: ₹${Number(data.budget || 0).toFixed(0)}`;
    document.getElementById('alerts-result').style.display = 'block';
  } catch (err) {
    showError('alerts-error', err?.message || 'Unable to check alert.');
  } finally {
    btn.disabled = false;
  }
}

// Overpriced
async function runOverpriced() {
  const src = document.getElementById('overpriced-source').value;
  const dest = document.getElementById('overpriced-dest').value;
  const threshold = document.getElementById('overpriced-threshold').value;
  if (!src || !dest) return;

  const btn = document.getElementById('overpriced-btn');
  btn.disabled = true;
  btn.textContent = 'Scanning…';
  showError('overpriced-error', '');

  try {
    const data = await get('/anomalies/overpriced', { source: src, destination: dest, threshold, limit: 30 });
    document.getElementById('overpriced-thresh-caption').textContent = 
      'Threshold price: ' + (data.threshold_price != null ? '₹' + Number(data.threshold_price).toFixed(0) : '—');
    document.getElementById('overpriced-count').textContent = (data.count || 0) + ' flagged';

    const items = data.items || [];
    const tbody = document.getElementById('overpriced-tbody');
    tbody.innerHTML = items.length ? items.map(row => `
      <tr>
        <td>${row.airline}</td>
        <td>${row.date_of_journey}</td>
        <td>${row.total_stops}</td>
        <td>${Math.round(row.duration || 0)} min</td>
        <td>₹${Number(row.price || 0).toFixed(0)}</td>
      </tr>
    `).join('') : '<tr><td colspan="5" class="muted-cell">No results — choose route and click "Detect overpriced flights".</td></tr>';
  } catch (err) {
    showError('overpriced-error', err?.message || 'Unable to run anomaly detection.');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Detect overpriced flights';
  }
}

// Populate dropdowns from options
function populateAllSelects() {
  if (!options) return;
  populateSelect('predict-airline', options.airlines, 'Select airline');
  populateSelect('predict-source', options.sources, 'Select source');
  populateSelect('predict-dest', options.destinations, 'Select destination');
  populateSelect('predict-info', options.additional_info, 'Select');
  populateSelect('insights-source', options.sources, 'Select source');
  populateSelect('insights-dest', options.destinations, 'Select destination');
  populateSelect('insights-airline', options.airlines, 'All airlines');
  populateSelect('rec-source', options.sources, 'Select source');
  populateSelect('rec-dest', options.destinations, 'Select destination');
  populateSelect('rec-airline', options.airlines, 'Select airline');
  populateSelect('tool-a1', options.airlines, 'Select');
  populateSelect('tool-a2', options.airlines, 'Select');
  populateSelect('tool-src', options.sources, 'Select');
  populateSelect('tool-dest', options.destinations, 'Select');
  populateSelect('alerts-source', options.sources, 'Select source');
  populateSelect('alerts-dest', options.destinations, 'Select destination');
  populateSelect('alerts-airline', options.airlines, 'All airlines');
  populateSelect('overpriced-source', options.sources, 'Select source');
  populateSelect('overpriced-dest', options.destinations, 'Select destination');
}

// Prefer airline when preference is preferred_airline
document.addEventListener('DOMContentLoaded', () => {
  const recPref = document.getElementById('rec-pref');
  const recAirline = document.getElementById('rec-airline');
  if (recPref && recAirline) {
    recPref.addEventListener('change', () => {
      recAirline.disabled = recPref.value !== 'preferred_airline';
    });
  }
});

// Init
(async function init() {
  await loadOptions();
  populateAllSelects();
  loadHome();

  window.addEventListener('hashchange', route);
  route();

  document.getElementById('predict-form')?.addEventListener('submit', handlePredict);
  document.getElementById('insights-btn')?.addEventListener('click', runInsights);
  document.getElementById('rec-btn')?.addEventListener('click', runRecommendations);
  document.getElementById('tool-budget-btn')?.addEventListener('click', checkBudget);
  document.getElementById('tool-compare-btn')?.addEventListener('click', compareAirlines);
  document.getElementById('tool-route-btn')?.addEventListener('click', analyzeRoute);
  document.getElementById('alerts-create-btn')?.addEventListener('click', createAlert);
  document.getElementById('alerts-check-btn')?.addEventListener('click', checkAlert);
  document.getElementById('overpriced-btn')?.addEventListener('click', runOverpriced);
})();
