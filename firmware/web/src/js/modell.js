/* Modell des Dashboards: der zuletzt uebernommene Zustand vom Board, die
 * Prell-Historie ueber mehrere Zustaende hinweg und je Karte ein
 * Aenderungsflag. Ohne DOM, deshalb unter node --test pruefbar
 * (web/test/modell.test.js).
 *
 * UMD: im Browser als window.Dash.modell, unter Node als module.exports. */
(function (wurzel, fabrik) {
  'use strict';
  const modul = fabrik();
  if (typeof module === 'object' && module.exports) {
    module.exports = modul;
  } else {
    wurzel.Dash = wurzel.Dash || {};
    wurzel.Dash.modell = modul;
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* Schema des JSON aus /api/zustand und /api/live, Feld "v". Weicht es ab,
   * liest die Seite keine Felder daraus, sondern meldet es. Konstanten, die die
   * Firmware kennt (Ringpuffer, Bauziel des Flash, Toleranz, Entprellzeit),
   * stehen seit v=2 im Block "konst" -- nicht hier. */
  const SCHEMA = 2;

  /* Welche Abschnitte des Zustands jede Karte liest. Aendert sich einer davon,
   * setzt uebernehmen() das Flag der Karte, und zeichnen() ruft nur diese
   * Karten. Zeitabhaengige Texte (seit, vor, Laufzeit) haengen an Feldern, die
   * das Board mit jedem Zustand neu rechnet -- sie ziehen deshalb mit. */
  const KARTEN = {
    kopf: ['wlan', 'laufzeit_ms'],
    led: ['led'],
    pwm: ['pwm', 'led'],
    pegel: ['pegel', 'konst'],
    taster: ['taster', 'laufzeit_ms', 'konst'],
    board: ['knoten', 'board', 'pullup', 'wlan', 'heap', 'tasks', 'http', 'konst'],
    can: ['can', 'knoten'],
    partner: ['partner', 'latenz', 'can', 'konst'],
  };

  /* Stufe 2: Karten 05 und 06 nur mit CAN -- solo liefert can.aktiv false, eine
   * Firmware von Stufe 1 gar keinen Block can. */
  function mitCan(z) {
    return !!(z && z.can && z.can.aktiv);
  }

  function neu() {
    return {
      zustand: null,
      historie: new Map(),   /* nr -> Ereignis, Zeit als Laufzeit des Boards */
      zuletztGesehen: 0,
      verpasst: 0,
      flags: {},             /* Karte -> seit dem letzten Zustand geaendert */
      schluessel: {},        /* Karte -> Abschnitte des letzten Zustands als JSON */
    };
  }

  function schemaHinweis(daten) {
    const v = daten && typeof daten === 'object' && daten.v !== undefined ? daten.v : '–';
    return {titel: 'Fremdes Schema',
            text: `Das Board liefert v=${v}, die Seite erwartet v=${SCHEMA} – `
              + 'Firmware und Dashboard stammen aus verschiedenen Ständen.'};
  }

  /* Uebernimmt die Flanken eines Zustands in die Historie. Springt nr ueber
   * zuletztGesehen + 1, kamen zwischen zwei Zustaenden mehr Flanken, als der
   * Ringpuffer des Boards haelt. Die Historie haelt so viele wie er. */
  function historieNachziehen(m, z) {
    const max = z.konst.ereignis_anzahl;
    const liste = z.taster.ereignisse;
    if (liste.length && m.zuletztGesehen && liste[0].nr > m.zuletztGesehen + 1) {
      m.verpasst += liste[0].nr - m.zuletztGesehen - 1;
    }
    for (const e of liste) {
      m.historie.set(e.nr, {nr: e.nr, d: e.d, roh: e.roh, ms: e.ms, t: z.laufzeit_ms - e.alter_ms});
    }
    if (liste.length) m.zuletztGesehen = Math.max(m.zuletztGesehen, liste[liste.length - 1].nr);
    const nummern = [...m.historie.keys()].sort((x, y) => x - y);
    while (nummern.length > max) m.historie.delete(nummern.shift());
  }

  function flagsSetzen(m, z) {
    for (const karte of Object.keys(KARTEN)) {
      const schluessel = JSON.stringify(KARTEN[karte].map(feld => z[feld]));
      m.flags[karte] = schluessel !== m.schluessel[karte];
      m.schluessel[karte] = schluessel;
    }
  }

  /* Uebernimmt einen Zustand vom Board und liefert {ok, neustart, hinweis}.
   * ok false: fremdes Schema, der alte Zustand bleibt stehen. neustart true:
   * die Laufzeit ist gesunken, Historie und Zaehler beginnen von vorn. */
  function uebernehmen(m, daten) {
    if (!daten || typeof daten !== 'object' || daten.v !== SCHEMA) {
      return {ok: false, neustart: false, hinweis: schemaHinweis(daten)};
    }
    const neustart = !!m.zustand && daten.laufzeit_ms < m.zustand.laufzeit_ms;
    let hinweis = null;
    if (neustart) {
      m.historie.clear();
      m.zuletztGesehen = 0;
      m.verpasst = 0;
      hinweis = {titel: 'Board neu gestartet',
                 text: 'Die Laufzeit ist gesunken – Zähler und Prell-Historie beginnen von vorn.'};
    }
    m.zustand = daten;
    historieNachziehen(m, daten);
    flagsSetzen(m, daten);
    return {ok: true, neustart, hinweis};
  }

  return {SCHEMA, KARTEN, neu, uebernehmen, mitCan};
});
