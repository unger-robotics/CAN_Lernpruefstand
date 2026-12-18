/* DOM-Helfer fuer alle Karten: Element holen, Text nur bei Aenderung setzen,
 * HTML- und SVG-Bausteine ohne innerHTML, eine gemeinsame Live-Region.
 * Laeuft am Ende von <body> -- der Baum steht also schon. */
(function () {
  'use strict';
  const Dash = window.Dash = window.Dash || {};
  const SVGNS = 'http://www.w3.org/2000/svg';
  const $ = id => document.getElementById(id);

  /* Eine Live-Region fuer Zustandswechsel -- nicht fuer jede neue Zahl. */
  const live = document.createElement('span');
  live.className = 'sr';
  live.setAttribute('aria-live', 'polite');
  document.body.append(live);
  $('c-verbindung').removeAttribute('aria-live');
  $('pg-urteil').removeAttribute('aria-live');
  const angesagt = {};

  function ansagen(schluessel, text) {
    if (angesagt[schluessel] === text) return;
    angesagt[schluessel] = text;
    live.textContent = text;
  }

  function setText(id, text) {
    const e = $(id);
    if (e.textContent !== text) e.textContent = text;
  }

  /* HTML-Element mit Klasse und Text; eine leere Klasse setzt kein Attribut. */
  function el(name, klasse, text) {
    const e = document.createElement(name);
    if (klasse) e.className = klasse;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function svgEl(name, attribute, text) {
    const e = document.createElementNS(SVGNS, name);
    for (const k in attribute) e.setAttribute(k, attribute[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }

  Dash.dom = {$, ansagen, setText, el, svgEl};
})();
