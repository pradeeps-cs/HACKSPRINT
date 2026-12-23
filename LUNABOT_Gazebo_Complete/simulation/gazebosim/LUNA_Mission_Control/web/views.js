'use strict';
(() => {
  const buttons = document.querySelectorAll('[data-view]');
  const plot = $('scanPlot').getContext('2d');
  let generation = 0, selected = 'map', imageURL;

  function drawScan({start, step, limit, ranges}) {
    const c = plot;
    c.clearRect(0, 0, 640, 640);
    c.strokeStyle = '#304452';
    c.fillStyle = '#a3b7c6';
    c.font = '19px monospace';
    c.beginPath();
    c.moveTo(32,320); c.lineTo(608,320);
    c.moveTo(320,32); c.lineTo(320,608); c.stroke();
    for (let i=1; i<=5; i++) {
      c.beginPath(); c.arc(320,320,56*i,0,2*Math.PI); c.stroke();
      c.fillText((limit*i/5).toFixed(0)+'m',326,315-56*i);
    }
    c.fillText('FRONT ↑',215,30);
    c.fillStyle = '#80bddb';
    c.beginPath(); c.moveTo(320,306); c.lineTo(310,331); c.lineTo(330,331); c.fill();
    ranges.forEach((r,i) => {
      if (!Number.isFinite(r)) return;
      const a = start + i*step, d = 280*r/limit;
      c.fillStyle = r < 2 ? '#ff806e' : '#a8d67c';
      c.fillRect(318-d*Math.sin(a),318-d*Math.cos(a),4,4);
    });
  }

  async function poll(name, token) {
    const rgb = name === 'camera';
    const media = $(rgb ? 'frontImage' : 'scanPlot'), status = $(name+'Status');
    const label = rgb ? 'FRONT RGB' : 'LiDAR 360°';
    while (token === generation) {
      let state = 'Waiting for data';
      try {
        const res = await fetch(rgb ? '/camera.jpg' : '/scan.json',
          {cache:'no-store', signal:AbortSignal.timeout(1500)});
        if (!res.ok) throw Error();
        if (res.status === 200) {
          const frame = await (rgb ? res.blob() : res.json());
          if (token !== generation) return;
          if (rgb) {
            if (imageURL) URL.revokeObjectURL(imageURL);
            media.src = imageURL = URL.createObjectURL(frame);
          } else drawScan(frame);
          state = 'Live';
        }
      } catch { state = 'Unavailable'; }
      if (token !== generation) return;
      media.hidden = state !== 'Live';
      status.classList.toggle('live', !media.hidden);
      status.textContent = label+' · '+state;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }

  function select(view) {
    selected = view;
    generation++;
    const map = view === 'map';
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.view === view));
    document.querySelectorAll('#mapWrap,.legend,.map-actions').forEach(el => el.hidden = !map);
    $('feeds').hidden = $('feedHint').hidden = map;
    $('feeds').classList.toggle('split', view === 'both');
    $('feedHint').textContent = view === 'camera' ? 'Forward camera · 15° down' :
      'Front up · Rings every 5 m · Red points within 2 m';
    for (const name of ['camera','lidar']) {
      const pane = $(name+'Pane');
      pane.hidden = view !== 'both' && view !== name;
      pane.firstElementChild.hidden = true;
      $(name+'Status').className = '';
      $(name+'Status').textContent = 'Waiting for '+name;
      if (!pane.hidden && !document.hidden) poll(name, generation);
    }
    if (map) draw();
  }
  buttons.forEach(b => b.onclick = () => { b.blur(); select(b.dataset.view); });
  document.addEventListener('visibilitychange', () => select(selected));
})();
