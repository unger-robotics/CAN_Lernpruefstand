/* Karte 03 -- Taster an D1: entprellter Zustand, Zaehler, Druckdauer und die
 * Prell-Historie. Die Historie selbst fuehrt modell.js; hier wird sie nur
 * gezeichnet, aus DOM-Bausteinen statt innerHTML. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText, el} = Dash.dom;
  const {zahl, dauer, dauerKurz} = Dash.format;

  let historieSchluessel = '';

  /* modell: {historie, verpasst} aus modell.js */
  function zeigen(z, modell) {
    const t = z.taster;
    setText('t-entprell', String(z.konst.entprell_ms));
    $('t-zustand').classList.toggle('an', t.gedrueckt);
    setText('t-gross', t.gedrueckt ? 'gedrückt' : 'offen');
    setText('t-klein', `Pad D1 ${t.pad_high ? 'HIGH' : 'LOW'} · entprellt ${t.gedrueckt ? 'gedrückt' : 'offen'}`);
    setText('t-betaetigungen', zahl(t.betaetigungen, 0));
    setText('t-rohflanken', zahl(t.rohflanken, 0));

    const losgelassen = [...modell.historie.values()].filter(e => !e.d).sort((x, y) => y.nr - x.nr)[0];
    setText('t-druck', t.gedrueckt ? dauer(t.druck_ms) : losgelassen ? `${dauer(losgelassen.ms)}` : '–');
    setText('t-verpasst', modell.verpasst ? `${modell.verpasst} Flanken nicht abgerufen` : '');
    historieZeigen(z, modell);
  }

  function historieZeigen(z, modell) {
    const eintraege = [...modell.historie.values()].sort((x, y) => y.nr - x.nr);
    const schluessel = `${eintraege.length ? eintraege[0].nr : 0}|${eintraege.length}|${Math.floor(z.laufzeit_ms / 1000)}`;
    if (schluessel === historieSchluessel) return;
    historieSchluessel = schluessel;
    const box = $('historie');
    if (!eintraege.length) {
      box.replaceChildren(el('div', 'leer', 'noch keine Tasterflanke seit dem Start des Boards'));
      return;
    }
    const kopf = el('div', 'zeile kopf');
    kopf.setAttribute('aria-hidden', 'true');
    const kopfDauer = el('span', '', 'Dauer');
    kopfDauer.setAttribute('style', 'text-align:right');
    kopf.append(el('span', '', '#'), el('span', '', 'vor'), el('span'), el('span', '', 'Rohflanken'), kopfDauer);

    const skala = Math.max(5, ...eintraege.map(e => e.roh));
    const zeilen = eintraege.map(e => zeileBauen(z, e, skala));
    box.replaceChildren(kopf, ...zeilen);
  }

  /* Eine Zeile: #nr, Alter, Richtung, Balken mit Rohflanken, Druckdauer. Eine
   * gerade Zahl Rohflanken bekommt ein * -- dort fehlt mindestens eine. */
  function zeileBauen(z, e, skala) {
    const zeile = el('div', 'zeile');
    zeile.setAttribute('role', 'listitem');
    const roh = Number(e.roh);
    const breite = Math.max(4, Math.round(roh / skala * 70));
    const richtung = e.d ? 'gedrückt' : 'losgelassen';

    const rich = el('span', 'rich', e.d ? '↓' : '↑');
    rich.setAttribute('aria-hidden', 'true');

    const strich = el('span', `roh${roh > 1 ? ' prellt' : ''}`);
    strich.setAttribute('style', `width:${breite}%`);
    const anzahl = el('span', 'zahl', roh % 2 === 0 ? `${roh} ` : `${roh}`);
    if (roh % 2 === 0) anzahl.append(el('small', '', '*'));
    anzahl.append(el('span', 'sr', ` Rohflanken${roh > 1 ? ', geprellt' : ', sauber'}`));
    const balken = el('span', 'balken');
    balken.append(strich, anzahl);

    zeile.append(
      el('span', 'nr', `#${Number(e.nr)}`),
      el('span', 'alt', dauerKurz(z.laufzeit_ms - e.t)),
      rich,
      el('span', 'sr', `${richtung},`),
      balken,
      el('span', 'dauer', e.d ? '–' : dauer(Number(e.ms))));
    return zeile;
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.taster = {zeigen};
})();
