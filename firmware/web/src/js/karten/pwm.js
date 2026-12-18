/* Karte 02 -- PWM an D0: Frequenzstufen, Sollverlauf ueber drei Perioden mit
 * Fadenkreuz, Kennwerte; darunter der Ist-Block der Pegelprobe (pegelZeigen). */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText, ansagen, svgEl} = Dash.dom;
  const {zahl, dauer, zeitText, hzText, anteilLow} = Dash.format;

  let signalSchluessel = '';
  let signalGeo = null;
  let stufenSchluessel = '';

  function zeigen(z) {
    const p = z.pwm;
    setText('pwm-kanal', String(p.kanal));
    setText('pwm-bits', String(p.bits));
    const schluessel = p.stufen.join(',');
    if (schluessel !== stufenSchluessel) {
      stufenSchluessel = schluessel;
      $('stufen').replaceChildren(...p.stufen.map(f => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'btn';
        b.dataset.hz = f;
        b.textContent = hzText(f);
        b.addEventListener('click', () => Dash.transport.aktion('api/pwm', {hz: f}));
        return b;
      }));
    }
    for (const b of $('stufen').children) b.setAttribute('aria-pressed', String(Number(b.dataset.hz) === p.hz));
    if (!p.hz) {
      setText('pwm-hz', 'Fehler');
      return;
    }
    const a = anteilLow(z);
    setText('pwm-hz', hzText(p.hz));
    setText('pwm-t', zeitText(1000 / p.hz));
    setText('pwm-low', a === 0 ? '0' : zeitText(a * 1000 / p.hz));
    signalZeichnen(p.hz, a, false);
  }

  /* Sollverlauf ueber drei Perioden. LEDC laeuft mit hpoint 0: jede Periode
   * beginnt HIGH und endet LOW. Gezeichnet in Pixeln der Plotbreite, damit die
   * Schrift bei jeder Breite 11 px bleibt. */
  function signalZeichnen(f, a, erzwingen) {
    const plot = $('plot');
    const w = Math.max(240, Math.round(plot.clientWidth));
    const h = 150;
    const schluessel = `${w}|${f}|${a}`;
    if (!erzwingen && schluessel === signalSchluessel) return;
    signalSchluessel = schluessel;

    const L = 46, R = 14, O = 14, U = 30, PERIODEN = 3;
    const x0 = L, x1 = w - R, yH = O + 10, yL = h - U - 10;
    const breite = (x1 - x0) / PERIODEN;
    const svg = $('signal');
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
    svg.setAttribute('height', h);
    svg.replaceChildren();

    for (let k = 0; k <= PERIODEN; k++) {
      const x = x0 + k * breite;
      svg.append(svgEl('line', {class: 'gitter', x1: x, x2: x, y1: O, y2: h - U}));
    }
    svg.append(svgEl('line', {class: 'gitter', x1: x0, x2: x1, y1: yH, y2: yH}));
    svg.append(svgEl('line', {class: 'gitter', x1: x0, x2: x1, y1: yL, y2: yL}));

    const high = 1 - a;
    let d;
    if (a <= 0) {
      d = `M${x0},${yH}H${x1}`;
    } else if (a >= 1) {
      svg.append(svgEl('rect', {class: 'leuchtet', x: x0, y: O, width: x1 - x0, height: h - U - O}));
      d = `M${x0},${yL}H${x1}`;
    } else {
      d = `M${x0},${yH}`;
      for (let k = 0; k < PERIODEN; k++) {
        const xa = x0 + k * breite;
        const xw = xa + high * breite;
        const xe = xa + breite;
        svg.append(svgEl('rect', {class: 'leuchtet', x: xw, y: O, width: xe - xw, height: h - U - O}));
        d += `H${xw}V${yL}H${xe}` + (k < PERIODEN - 1 ? `V${yH}` : '');
      }
    }
    svg.append(svgEl('path', {class: 'signal', d}));

    svg.append(svgEl('text', {class: 'achsentext pegel', x: L - 8, y: yH + 4, 'text-anchor': 'end'}, 'HIGH'));
    svg.append(svgEl('text', {class: 'achsentext pegel', x: L - 8, y: yL + 4, 'text-anchor': 'end'}, 'LOW'));
    const T = 1000 / f;
    const eng = breite < 96;
    for (let k = 0; k <= PERIODEN; k++) {
      const anker = k === 0 ? 'start' : k === PERIODEN ? 'end' : 'middle';
      const text = k === 0 ? '0' : eng ? `${k}T` : `${k}T = ${zeitText(k * T)}`;
      svg.append(svgEl('text', {class: 'achsentext', x: x0 + k * breite, y: h - 10, 'text-anchor': anker}, text));
    }
    svg.setAttribute('aria-label', `Sollverlauf an D0 bei ${hzText(f)}: je Periode ${zahl(high * 100, 1)} % HIGH, `
      + `danach ${zahl(a * 100, 1)} % LOW, in der LOW-Zeit leuchtet die LED`);
    signalGeo = {x0, x1, breite, high, a, T, O, unten: h - U};
  }

  function fadenkreuz(ev) {
    const g = signalGeo;
    if (!g) return;
    const svg = $('signal');
    const r = svg.getBoundingClientRect();
    const x = ev.clientX - r.left;
    if (x < g.x0 || x > g.x1) { fadenkreuzWeg(); return; }
    const rel = (x - g.x0) / g.breite;
    const phase = rel - Math.floor(rel);
    const low = g.a >= 1 || (g.a > 0 && phase >= g.high);
    let linie = svg.querySelector('.fadenkreuz');
    if (!linie) {
      linie = svgEl('line', {class: 'fadenkreuz'});
      svg.append(linie);
    }
    for (const [k, v] of [['x1', x], ['x2', x], ['y1', g.O], ['y2', g.unten]]) linie.setAttribute(k, v);
    const tip = $('tip');
    tip.hidden = false;
    tip.textContent = `t = ${zeitText(rel * g.T)} · ${low ? 'LOW · LED leuchtet' : 'HIGH · LED aus'}`;
    tip.style.left = `${Math.min(Math.max(x, 90), r.width - 90)}px`;
  }

  function fadenkreuzWeg() {
    $('tip').hidden = true;
    const linie = $('signal').querySelector('.fadenkreuz');
    if (linie) linie.remove();
  }

  function pegelZeigen(z) {
    const p = z.pegel;
    const block = $('ist-block');
    const urteil = $('pg-urteil');
    setText('pg-tol', zahl(z.konst.toleranz_pp, 0));
    if (!p.nr) {
      block.className = 'block ist leer';
      urteil.className = 'verdict';
      setText('pg-urteil', 'noch keine Pegelprobe');
      $('sk-ist').hidden = true;
      return;
    }
    const ist = p.ist_prozent;
    const soll = p.soll_prozent;
    const tol = z.konst.toleranz_pp;
    const von = Math.max(0, soll - tol);
    $('sk-band').style.left = `${von}%`;
    $('sk-band').style.width = `${Math.min(100, soll + tol) - von}%`;
    $('sk-soll').style.left = `${soll}%`;
    const punkt = $('sk-ist');
    punkt.hidden = !p.gueltig;
    punkt.style.left = `${ist}%`;
    punkt.classList.toggle('warn', !p.ok);
    $('skala').setAttribute('aria-label', p.gueltig
      ? `Pegelprobe: Pad LOW ${zahl(ist, 1)} Prozent, Soll ${soll} Prozent, Toleranz plus minus ${zahl(tol, 0)}`
      : 'Pegelprobe ungültig');

    setText('pg-ist', p.gueltig ? `${zahl(ist, 1)} %` : '–');
    $('pg-ist').className = `v ${!p.gueltig ? 'mut' : p.ok ? 'green' : 'orange'}`;
    setText('pg-soll', `${soll} %`);
    setText('pg-proben', zahl(p.proben, 0));
    setText('pg-fenster', `${p.perioden} T · ${zeitText(p.fenster_us / 1000)}`);
    block.className = `block ist${p.gueltig && p.ok ? '' : ' warn'}`;

    let wort;
    if (!p.gueltig) {
      urteil.className = 'verdict warn';
      wort = 'ungültig';
      setText('pg-urteil', 'ungültig – keine Probe im Fenster');
    } else if (p.ok) {
      urteil.className = 'verdict good';
      wort = 'ok';
      setText('pg-urteil', `ok – Pad ${zahl(ist, 1)} % LOW gegen Soll ${soll} %, `
        + `${zahl(Math.abs(ist - soll), 1)} Prozentpunkte daneben`);
    } else {
      urteil.className = 'verdict warn';
      wort = 'Abweichung';
      setText('pg-urteil', `Abweichung – Pad ${zahl(ist, 1)} % LOW gegen Soll ${soll} %: zieht außen etwas an D0?`);
    }
    ansagen('pegel', `Pegelprobe ${wort}`);
    setText('pg-alter', `Probe #${p.nr} · vor ${dauer(p.alter_ms)} · bei ${hzText(p.hz)}`);
  }

  /* Fadenkreuz ueber dem Signalbild und Neuzeichnen, wenn sich die Plotbreite
   * aendert. modell: das Modell aus start.js (liest nur modell.zustand). */
  function einrichten(modell) {
    $('plot').addEventListener('pointermove', fadenkreuz);
    $('plot').addEventListener('pointerleave', fadenkreuzWeg);
    new ResizeObserver(() => {
      const z = modell.zustand;
      if (z && z.pwm.hz) signalZeichnen(z.pwm.hz, anteilLow(z), true);
    }).observe($('plot'));
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.pwm = {zeigen, pegelZeigen, einrichten};
})();
