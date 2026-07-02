/**
 * ApisSync 6G Apiculture Smart System — app.js
 * Full backend-integrated client application
 */

const API    = window.location.origin;
let TOKEN    = localStorage.getItem('token') || new URLSearchParams(location.search).get('token') || '';
let MAP      = null;
let HIVES    = [];
let PEST_RESOLVED = false;
let TICK_INTERVAL = null;

// ─── Chart instances ─────────────────────
let chWeight=null, chHealth=null, chNetMini=null,
    chWeightFull=null, chNetwork=null, chML=null,
    chThreat=null, chInventory=null;

// ─── Helpers ─────────────────────────────
const $ = id => document.getElementById(id);
const api = (path, opts={}) => {
  const sep = path.includes('?') ? '&' : '?';
  return fetch(`${API}${path}${sep}token=${TOKEN}`, {
    headers: {'Content-Type':'application/json'},
    ...opts
  }).then(r => r.json());
};

function showToast(msg='Done!', dur=2500){
  const t=$('toast'); t.textContent='✓ '+msg; t.style.display='block';
  setTimeout(()=>t.style.display='none', dur);
}

function clamp(v,lo,hi){ return Math.max(lo,Math.min(hi,v)); }

// ─── Auth guard ──────────────────────────
if (!TOKEN) { location.href='/'; }

// ─── Boot ────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  // Populate user info
  const name = localStorage.getItem('userName') || 'Beekeeper';
  $('user-name-label').textContent = name;
  $('user-avatar').textContent = name[0].toUpperCase();

  // Navigation
  document.querySelectorAll('.nav-item').forEach(el => {
    el.addEventListener('click', () => {
      const v = el.dataset.v;
      document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
      el.classList.add('active');
      switchView(v);
    });
  });

  // Initial data load
  await loadHives();
  buildDashboard();
  buildDashboardCharts();
  buildTables();

  // Alert polling
  await checkAlerts();

  // Tick every 5 seconds
  TICK_INTERVAL = setInterval(async () => {
    if (document.hidden) return;
    const fresh = await api('/api/hives/tick', {method:'POST'});
    if (Array.isArray(fresh)) { HIVES = fresh; refreshDashboard(); }
    await checkAlerts();
  }, 5000);

  // Fast sub-THz latency & weather fluctuation every 1.5 seconds
  setInterval(() => {
    if (document.hidden) return;
    // 6G Latency fluctuates between 0.72ms and 0.88ms
    const latencyVal = (0.72 + Math.random() * 0.16).toFixed(2);
    const elLat = $('latency-val');
    if (elLat) elLat.textContent = `${latencyVal}ms`;

    // Ambient Temp/Hum fluctuates slightly
    const ambTemp = (27.5 + Math.random() * 1.2).toFixed(1);
    const ambHum = Math.round(59 + Math.random() * 5);
    const elTemp = $('env-temp');
    const elHum = $('env-hum');
    if (elTemp) elTemp.textContent = `${ambTemp}°C`;
    if (elHum) elHum.textContent = `${ambHum}%`;
  }, 1500);

  // Leaflet dark-theme fix: force spectrogram bars to exist
  buildSpectroBars();
  requestAnimationFrame(animateSp);
});

// ─── View Switching ──────────────────────
const viewMeta = {
  'dashboard':   {title:'Dashboard Overview',      desc:'Real-time apiary telemetry via 6G sub-THz edge nodes.'},
  'map-view':    {title:'Apiary Map Viewer',        desc:'GPS-tracked hive coordinates across remote apiary regions.'},
  'analytics':   {title:'Advanced Analytics',       desc:'Comparing 3G/4G, 5G & 6G network performance metrics and ML classifiers.'},
  'pest':        {title:'Pest Detection Console',   desc:'AI acoustic signature analysis and Varroa threat level estimation.'},
  'ledger':      {title:'Honey Supply Chain Ledger',desc:'Blockchain-secured honey traceability from hive to consumer.'},
  'inspections': {title:'Beekeeper Inspection Logs',desc:'Regulatory-compliant inspection, treatment and harvest records.'},
};

function switchView(v){
  document.querySelectorAll('.view').forEach(s => s.classList.remove('active'));
  $(`v-${v}`).classList.add('active');
  const m = viewMeta[v] || {};
  $('view-title').textContent  = m.title || v;
  $('view-desc').textContent   = m.desc  || '';

  if (v==='map-view')    { setTimeout(initMap, 100); }
  if (v==='analytics')   { buildAnalyticsCharts(); }
  if (v==='pest')        { buildThreatChart(); }
  if (v==='ledger')      { loadLedger(); }
  if (v==='inspections') { loadInspections(); }
}

// ─── Load Hives from backend ─────────────
async function loadHives(){
  const data = await api('/api/hives');
  HIVES = Array.isArray(data) ? data : [];
}

// ─── Dashboard: render telemetry rows ────
function buildDashboard(){
  buildTelemetryRows();
  buildHeatmap();
  updateKPIs();
}

function refreshDashboard(){
  buildTelemetryRows();
  buildHeatmap();
  updateKPIs();
  updateWeightChart();
}

function updateKPIs(){
  if(!HIVES.length) return;
  const total_w = HIVES.reduce((s,h)=>s+h.weight,0);
  const avg_hat = HIVES.reduce((s,h)=>s+h.hatching,0)/HIVES.length;
  const avg_var = HIVES.reduce((s,h)=>s+h.varroa,0)/HIVES.length;
  $('k-hives').textContent  = HIVES.length;
  $('k-weight').textContent = total_w.toFixed(1)+' kg';
  $('k-hatch').textContent  = avg_hat.toFixed(1)+'%';
  $('k-varroa').textContent = avg_var.toFixed(1)+'%';
}

function buildTelemetryRows(){
  const container = $('tel-rows');
  if(!container) return;
  container.innerHTML = '';
  HIVES.forEach(h => {
    const isWarn = h.status==='Warning';
    const row = document.createElement('div');
    row.className = `tel-row${isWarn?' warn':''}${SELECTED_HIVE===h.hive_id?' selected':''}`;
    row.onclick = () => { SELECTED_HIVE = h.hive_id; buildHeatmap(); buildTelemetryRows(); };
    row.innerHTML = `
      <div class="tel-cell">
        <div class="lbl">Hive Name</div>
        <div class="val ${isWarn?'danger-c':'ok'}">${h.name}</div>
        <div class="sub">${h.apiary}</div>
      </div>
      <div class="tel-cell">
        <div class="lbl">Temperature</div>
        <div class="val ${h.temp<31?'danger-c':''}">${h.temp.toFixed(1)} °C</div>
      </div>
      <div class="tel-cell">
        <div class="lbl">Humidity</div>
        <div class="val">${h.humidity.toFixed(0)} %</div>
      </div>
      <div class="tel-cell">
        <div class="lbl">Weight</div>
        <div class="val warn-c">${h.weight.toFixed(1)} kg</div>
      </div>
      <div class="tel-cell">
        <div class="lbl">Varroa Density</div>
        <div class="val ${h.varroa>8?'danger-c':h.varroa>5?'warn-c':'ok'}">${h.varroa.toFixed(1)} %</div>
      </div>
      <div class="tel-cell">
        <div class="lbl">Acoustics</div>
        <div class="val" style="font-size:.82rem">${h.sound}</div>
      </div>
    `;
    container.appendChild(row);
  });
}

let SELECTED_HIVE = 'HIVE-01';
function buildHeatmap(){
  const el = $('heatmap'); if(!el) return;
  el.innerHTML = '';
  const hive = HIVES.find(h=>h.hive_id===SELECTED_HIVE) || HIVES[0];
  if(!hive) return;
  const base = hive.temp;
  for(let r=0;r<8;r++){
    for(let c=0;c<8;c++){
      const dist = Math.sqrt((r-3.5)**2+(c-3.5)**2);
      let t = base + (4-dist)*0.8 + (Math.random()-.5)*0.25;
      if(hive.varroa>8 && !PEST_RESOLVED){
        if(r<3||c>5) t -= 3.2;
      }
      let bg;
      if(t>=35)       bg='rgba(255,82,82,0.85)';
      else if(t>=33.5)bg='rgba(255,179,0,0.9)';
      else if(t>=31)  bg='rgba(0,230,118,0.8)';
      else            bg='rgba(0,229,255,0.75)';
      const cell = document.createElement('div');
      cell.className='hcell';
      cell.style.backgroundColor=bg;
      cell.innerHTML=`<div class="hcell-tip">[${r+1},${c+1}]: ${t.toFixed(1)}°C</div>`;
      el.appendChild(cell);
    }
  }
}

// ─── Dashboard Charts ─────────────────────
function buildDashboardCharts(){
  const defaults = {
    color:'#7a9e90',
    borderColor:'rgba(255,255,255,0.04)',
    font:{family:'Inter'}
  };

  // Weight trend (7 days)
  const wCtx = $('ch-weight')?.getContext('2d');
  if(wCtx && !chWeight){
    chWeight = new Chart(wCtx, {
      type:'line',
      data:{
        labels:['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
        datasets:[
          {label:'Apex Apiary', data:[155,158,162,161,165,167,164], borderColor:'#ffb300', backgroundColor:'rgba(255,179,0,0.08)', tension:.35, fill:true, borderWidth:2, pointRadius:3},
          {label:'Valley Apiary', data:[148,150,153,155,158,160,161], borderColor:'#00e5ff', backgroundColor:'rgba(0,229,255,0.07)', tension:.35, fill:true, borderWidth:2, pointRadius:3}
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:'#7a9e90'}}},scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}},y:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}}}}
    });
  }

  // Colony health doughnut
  const hCtx = $('ch-health')?.getContext('2d');
  if(hCtx && !chHealth){
    chHealth = new Chart(hCtx, {
      type:'doughnut',
      data:{
        labels:['Excellent','Healthy','Caution','Warning'],
        datasets:[{data:[2,1,0,1],backgroundColor:['#00e676','#00b8d4','#ffb300','#ff5252'],borderWidth:0,hoverOffset:8}]
      },
      options:{responsive:true,maintainAspectRatio:false,cutout:'72%',plugins:{legend:{position:'bottom',labels:{color:'#7a9e90',padding:12,font:{size:11}}}}}
    });
  }

  // Network mini comparison
  const nCtx = $('ch-network-mini')?.getContext('2d');
  if(nCtx && !chNetMini){
    chNetMini = new Chart(nCtx, {
      type:'bar',
      data:{
        labels:['4G','5G','6G'],
        datasets:[{label:'Latency (ms)',data:[120,15,0.8],backgroundColor:['rgba(255,82,82,0.7)','rgba(255,179,0,0.7)','rgba(0,229,255,0.8)'],borderRadius:5}]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}},y:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'},type:'logarithmic'}}}
    });
  }
}

function updateWeightChart(){
  if(!chWeight) return;
  chWeight.data.datasets[0].data = chWeight.data.datasets[0].data.map(v=>+(v+(Math.random()-.3)*0.4).toFixed(1));
  chWeight.data.datasets[1].data = chWeight.data.datasets[1].data.map(v=>+(v+(Math.random()-.3)*0.4).toFixed(1));
  chWeight.update('none');
}

// ─── Analytics Charts ────────────────────
function buildAnalyticsCharts(){
  if(chWeightFull) return; // already built

  // Weight full
  const ctx1 = $('ch-weight-full')?.getContext('2d');
  if(ctx1){
    chWeightFull = new Chart(ctx1, {
      type:'line',
      data:{
        labels:['Apr 1','Apr 15','May 1','May 15','Jun 1','Jun 15','Jul 1','Jul 15 ↗'],
        datasets:[
          {label:'Apex Apiary',data:[100,112,125,138,148,155,163,178],borderColor:'#ffb300',backgroundColor:'rgba(255,179,0,0.1)',tension:.3,fill:true,borderWidth:2},
          {label:'Valley Apiary',data:[95,108,118,130,140,150,161,174],borderColor:'#00e5ff',backgroundColor:'rgba(0,229,255,0.08)',tension:.3,fill:true,borderWidth:2}
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:'#7a9e90'}}},scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}},y:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}}}}
    });
  }

  // Network comparison grouped bar
  const ctx2 = $('ch-network')?.getContext('2d');
  if(ctx2){
    chNetwork = new Chart(ctx2, {
      type:'bar',
      data:{
        labels:['Latency (ms)','Data Accuracy (%)','Energy Efficiency (%)','Scalability (%)'],
        datasets:[
          {label:'3G/4G',data:[120,75,42.5,50],backgroundColor:'rgba(255,82,82,0.7)',borderRadius:4},
          {label:'5G',   data:[15,89.5,68,75], backgroundColor:'rgba(255,179,0,0.7)',borderRadius:4},
          {label:'6G',   data:[0.8,99.8,99.5,100],backgroundColor:'rgba(0,229,255,0.8)',borderRadius:4}
        ]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:'#7a9e90'}}},scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}},y:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'}}}}
    });
  }

  // ML bar
  const ctx3 = $('ch-ml')?.getContext('2d');
  if(ctx3){
    chML = new Chart(ctx3, {
      type:'bar',
      data:{
        labels:['Decision\nTree','Random\nForest','Grad\nBoost','XGBoost','KNN','Logistic\nReg','Naive\nBayes','SVM'],
        datasets:[{label:'Accuracy (%)',data:[89.5,88.5,85.0,83.6,76.5,75.0,73.2,69.0],
          backgroundColor:['#00e676','#00e676','#69f0ae','#69f0ae','#ffb300','#ffb300','#ffca28','#ff5252'],borderRadius:5}]
      },
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},
        scales:{x:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90',maxRotation:0}},y:{grid:{color:'rgba(255,255,255,0.04)'},ticks:{color:'#7a9e90'},min:50,max:100}}}
    });
  }
}

// ─── Tables ──────────────────────────────
function buildTables(){
  // Table 1
  const t1 = $('table1');
  if(!t1) return;
  const t1data = [
    ['Brood Area Coverage','50–100 cm²','100–200 cm²','300–450 cm²','78.6% colony survival increase'],
    ['Pollen Collection','5–10 gm','10–16 gm','17–26 gm','Optimized forage cycle'],
    ['Vitellogenin Rate','25%','56%','78%','Stronger immune response'],
    ['Hatching Success','45%','64.3%','89.5%','Precision climate control'],
    ['Varroa Density','35%','15%','6%','Early acoustic containment'],
    ['Immune Gene Expr.','41%','27%','5%','Minimal stress signature'],
    ['Egg Size','4.9 mm','5.2 mm','6.1 mm','Queen health profile'],
    ['Temp Adjust Rate','35°C in 72s','35°C in 30s','35°C in 3s','THz edge loop'],
    ['Adult Population','55K','65K','80K','Max honey capacity'],
  ];
  t1.innerHTML=`<thead><tr><th>Metric</th><th>3G/4G</th><th>5G</th><th>6G</th><th>Impact</th></tr></thead>
  <tbody>${t1data.map(r=>`<tr>${r.map((c,i)=>`<td${i===3?' style="color:var(--cyan);font-weight:600"':i===4?' style="color:var(--muted)"':''}>${c}</td>`).join('')}</tr>`).join('')}</tbody>`;

  // Table 2
  const t2 = $('table2');
  if(!t2) return;
  const t2data=[
    ['Decision Tree','89.5%','Excellent','#00e676'],
    ['Random Forest','88.5%','Excellent','#00e676'],
    ['Gradient Boosting','85.0%','Very Good','#69f0ae'],
    ['XG-Boosting','83.6%','Very Good','#69f0ae'],
    ['KNN','76.5%','Good','#ffb300'],
    ['Logistic Regression','75.0%','Good','#ffb300'],
    ['Naive Bayes','73.2%','Fair','#ffca28'],
    ['SVM','69.0%','Fair','#ff5252'],
  ];
  t2.innerHTML=`<thead><tr><th>Classifier</th><th>Accuracy</th><th>Rating</th></tr></thead>
  <tbody>${t2data.map(r=>`<tr><td>${r[0]}</td><td style="color:${r[3]};font-weight:700">${r[1]}</td><td style="color:${r[3]}">${r[2]}</td></tr>`).join('')}</tbody>`;
}

// ─── Threat polar chart ──────────────────
function buildThreatChart(){
  if(chThreat) return;
  const ctx = $('ch-threat')?.getContext('2d');
  if(!ctx) return;
  chThreat = new Chart(ctx, {
    type:'polarArea',
    data:{
      labels: HIVES.length ? HIVES.map(h=>h.name) : ['Hive-01','Hive-02','Hive-03','Hive-04'],
      datasets:[{
        data: HIVES.length ? HIVES.map(h=>h.varroa) : [3.2,4.5,12.8,2.1],
        backgroundColor:['rgba(0,230,118,0.5)','rgba(255,179,0,0.5)','rgba(255,82,82,0.65)','rgba(0,230,118,0.5)'],
        borderWidth:1,borderColor:'rgba(255,255,255,0.15)'
      }]
    },
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:'#7a9e90'}}},
      scales:{r:{grid:{color:'rgba(255,255,255,0.06)'},ticks:{color:'#7a9e90',backdropColor:'transparent'}}}}
  });
}

// ─── Pest control ────────────────────────
function buildSpectroBars(){
  const c = $('spectro-bars'); if(!c) return;
  c.innerHTML = '';
  for(let i=0;i<36;i++){
    const b = document.createElement('div');
    b.className='sbar'; b.style.height='20px'; c.appendChild(b);
  }
}

function animateSp(){
  const bars = document.querySelectorAll('.sbar');
  if(bars.length){
    const hive3warn = HIVES.find(h=>h.hive_id==='HIVE-03' && h.varroa>8 && !PEST_RESOLVED);
    bars.forEach((b,i)=>{
      let base=18, rand=45;
      if(hive3warn){ if(i>=20&&i<=28){base=110;rand=40;} }
      else { if(i>=5&&i<=13){base=80;rand=35;} }
      b.style.height=`${base+Math.random()*rand}px`;
    });
  }
  requestAnimationFrame(animateSp);
}

async function resolvePest(){
  const warnHive = HIVES.find(h=>h.varroa>8);
  if(!warnHive) return;
  await api(`/api/hives/${warnHive.hive_id}/resolve`, {method:'POST'});
  PEST_RESOLVED = true;
  await loadHives();
  refreshDashboard();
  if(chThreat){ chThreat.data.datasets[0].data=HIVES.map(h=>h.varroa); chThreat.update(); }

  const pa=$('pest-alert');
  pa.classList.add('resolved');
  pa.innerHTML=`<svg viewBox="0 0 24 24"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
    <div><h4>Bio-Intervention Successful!</h4><p>Formic acid applied. Varroa density normalized to 2.1%. All hive parameters stable.</p></div>`;
  $('rec-body').textContent = 'Colony stable. Acoustic resonance matches healthy queen pattern. No active threats detected.';
  showToast('Pest intervention deployed successfully!');
  $('alert-banner').style.display='none';
}

// ─── Alerts ──────────────────────────────
async function checkAlerts(){
  const alerts = await api('/api/alerts');
  const count = Array.isArray(alerts) ? alerts.length : 0;
  const badge = $('nav-alert-count');
  const banner = $('alert-banner');
  if(count>0){
    badge.style.display='inline-block'; badge.textContent=count;
    banner.style.display='flex';
    $('alert-banner-text').textContent=`${alerts[0].hive_ref} ANOMALY DETECTED!`;
  } else {
    badge.style.display='none'; banner.style.display='none';
  }
}

// ─── Map ─────────────────────────────────
function initMap(){
  if(MAP) return;
  MAP = L.map('map',{center:[17.444,81.773],zoom:15});
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',{
    attribution:'&copy; OSM &copy; CARTO', subdomains:'abcd', maxZoom:20
  }).addTo(MAP);

  const hivesToMap = HIVES.length ? HIVES : [
    {hive_id:'HIVE-01',name:'Hive-01',apiary:'Apex',lat:17.4485,lng:81.7771,temp:34.8,humidity:58,weight:85.2,varroa:3.2,status:'Excellent'},
    {hive_id:'HIVE-03',name:'Hive-03',apiary:'Valley',lat:17.4395,lng:81.7681,temp:29.5,humidity:72,weight:92.1,varroa:12.8,status:'Warning'}
  ];

  hivesToMap.forEach(h => {
    const clr = h.status==='Warning' ? '#ff5252' : '#00e676';
    const icon = L.divIcon({className:'',html:`<div style="width:16px;height:16px;border-radius:50%;background:${clr};border:3px solid #fff;box-shadow:0 0 12px ${clr};"></div>`,iconSize:[16,16],iconAnchor:[8,8]});
    L.marker([h.lat,h.lng],{icon}).addTo(MAP).bindPopup(`
      <div style="font-family:Inter,sans-serif;min-width:180px">
        <b style="color:#00e5ff;font-size:1rem">${h.name}</b> — <span style="color:${clr};font-weight:700">${h.status}</span>
        <table style="width:100%;margin-top:8px;font-size:.78rem;color:#aaa">
          <tr><td>Temp:</td><td style="color:#fff;font-weight:600;text-align:right">${h.temp?.toFixed(1)}°C</td></tr>
          <tr><td>Humidity:</td><td style="color:#fff;font-weight:600;text-align:right">${h.humidity?.toFixed(0)}%</td></tr>
          <tr><td>Weight:</td><td style="color:#ffb300;font-weight:600;text-align:right">${h.weight?.toFixed(1)} kg</td></tr>
          <tr><td>Varroa:</td><td style="color:${clr};font-weight:600;text-align:right">${h.varroa?.toFixed(1)}%</td></tr>
          <tr><td>6G Latency:</td><td style="color:#00e5ff;font-weight:600;text-align:right">0.8 ms</td></tr>
        </table>
      </div>`);
  });
}

// ─── Ledger ──────────────────────────────
async function loadLedger(){
  const rows = await api('/api/ledger');
  const tl = $('ledger-timeline'); if(!tl) return;
  tl.innerHTML='';
  (Array.isArray(rows)?rows:[]).forEach(r=>{
    const isDone = r.status==='Sealed & Labeled';
    tl.innerHTML+=`<div class="tl-node${isDone?' done':''}">
      <div class="tl-hd"><span class="tl-title">${r.status}</span><span class="tl-time">${r.created||'—'}</span></div>
      <div class="tl-body">
        <b>Hive:</b> ${r.hive_ref} | <b>Qty:</b> ${r.weight_kg} kg | <b>Grade:</b> ${r.quality}
        <span class="hash">Hash: ${r.tx_hash||'—'}</span>
      </div>
    </div>`;
  });

  const inv = $('inv-tbody'); if(!inv) return;
  inv.innerHTML='';
  (Array.isArray(rows)?rows:[]).filter(r=>r.status==='Sealed & Labeled').forEach(r=>{
    inv.innerHTML+=`<tr><td>${r.tx_id}</td><td>${r.hive_ref}</td><td>${r.weight_kg} kg</td><td class="badge-ok">${r.quality}</td></tr>`;
  });

  buildInventoryChart(rows);
}

function buildInventoryChart(rows){
  if(chInventory) return;
  const ctx=$('ch-inventory')?.getContext('2d'); if(!ctx) return;
  const hiveCounts={};
  (Array.isArray(rows)?rows:[]).forEach(r=>{ hiveCounts[r.hive_ref]=(hiveCounts[r.hive_ref]||0)+r.weight_kg; });
  chInventory = new Chart(ctx,{
    type:'pie',
    data:{labels:Object.keys(hiveCounts),datasets:[{data:Object.values(hiveCounts),backgroundColor:['#ffb300','#00e5ff','#00e676','#ff5252'],borderWidth:0,hoverOffset:8}]},
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'right',labels:{color:'#7a9e90'}}}}
  });
}

async function addBatch(){
  await api('/api/ledger',{method:'POST',body:JSON.stringify({hive_ref:'HIVE-01',weight_kg:12.5,quality:'Grade-A+'})});
  await loadLedger();
  showToast('New honey batch logged to ledger!');
}

// ─── Inspections ─────────────────────────
async function loadInspections(){
  const rows = await api('/api/inspections');
  const list=$('insp-list'); if(!list) return;
  list.innerHTML='';
  (Array.isArray(rows)?rows:[]).forEach(r=>{
    list.innerHTML+=`<div class="insp-card">
      <div class="insp-hd"><span class="insp-date">${r.created||''}</span><span class="insp-hive">${r.hive_ref}</span></div>
      <div class="insp-type">${r.type}</div>
      <div class="insp-notes">${r.notes||''}</div>
    </div>`;
  });
}

async function submitInspection(e){
  e.preventDefault();
  await api('/api/inspections',{method:'POST',body:JSON.stringify({
    hive_ref: $('insp-hive').value,
    type:     $('insp-type').value,
    notes:    $('insp-notes').value
  })});
  $('insp-form').reset();
  await loadInspections();
  showToast('Inspection log saved!');
}

// ─── Logout ──────────────────────────────
async function doLogout(){
  await api('/api/auth/logout',{method:'POST'}).catch(()=>{});
  localStorage.clear();
  location.href='/';
}
