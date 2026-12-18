/* Zahlen- und Zeittexte des Dashboards -- ohne DOM, deshalb auch unter
 * node --test pruefbar (web/test/format.test.js).
 *
 * UMD: im Browser als window.Dash.format, unter Node als module.exports. */
(function (wurzel, fabrik) {
  'use strict';
  const modul = fabrik();
  if (typeof module === 'object' && module.exports) {
    module.exports = modul;
  } else {
    wurzel.Dash = wurzel.Dash || {};
    wurzel.Dash.format = modul;
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const zahl = (v, stellen = 0) => Number(v).toLocaleString('de-DE',
    {minimumFractionDigits: stellen, maximumFractionDigits: stellen});

  function dauer(ms) {
    if (ms < 1000) return `${Math.round(ms)} ms`;
    const s = ms / 1000;
    if (s < 60) return `${zahl(s, 1)} s`;
    const min = Math.floor(s / 60);
    if (min < 60) return `${min} min ${Math.floor(s % 60)} s`;
    return `${Math.floor(min / 60)} h ${min % 60} min`;
  }

  function dauerKurz(ms) {
    const s = Math.floor(ms / 1000);
    if (s < 60) return `${s} s`;
    if (s < 3600) return `${Math.floor(s / 60)} min`;
    return `${Math.floor(s / 3600)} h`;
  }

  function zeitText(ms) {
    if (ms >= 1) return `${zahl(ms, ms < 10 && ms % 1 ? 1 : 0)} ms`;
    return `${Math.round(ms * 1000)} µs`;
  }

  const hzText = f => f >= 1000 ? `${zahl(f / 1000, f % 1000 ? 1 : 0)} kHz` : `${f} Hz`;

  /* Aktiv LOW: die LED leuchtet im LOW-Anteil, also im Rest nach der HIGH-Zeit. */
  function anteilLow(z) {
    const a = (z.led.periode - z.led.tastgrad_high) / z.led.periode;
    return Math.min(1, Math.max(0, a));
  }

  function tastgradHigh(prozent, periode) {
    const high = periode - Math.floor(periode * prozent / 100);
    return high >= periode ? periode : high;
  }

  const netzText = w => w.modus === 'heimnetz' ? 'Heimnetz'
    : w.modus === 'access_point' ? 'Access Point' : 'verbinde';

  return {zahl, dauer, dauerKurz, zeitText, hzText, anteilLow, tastgradHigh, netzText};
});
