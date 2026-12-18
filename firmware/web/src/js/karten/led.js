/* Karte 01 -- rote LED an D0: Soll-Zustand, Quelle, Leuchtanteil, Tastgrad HIGH
 * und LED-Symbol. Den Regler bedient start.js; hier wird er nur nachgezogen,
 * solange niemand zieht und kein Wert unterwegs ist. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText} = Dash.dom;
  const {dauer, tastgradHigh} = Dash.format;

  const QUELLE = {start: 'Start', taster: 'Taster', befehl: 'serieller Befehl',
                  dashboard: 'Dashboard', blinktest: 'Blinktest', can: 'CAN'};

  /* regler: {zieht, wunsch, unterwegs} aus start.js */
  function zeigen(z, regler) {
    const l = z.led;
    setText('led-soll', l.soll ? 'an' : 'aus');
    setText('led-quelle', QUELLE[l.quelle] || l.quelle);
    setText('led-seit', dauer(l.seit_ms));
    setText('led-zustand', l.blinkt ? 'blinkt' : l.soll ? 'an' : 'aus');
    setText('led-anteil', `${l.hell_prozent} %`);
    setText('led-high', `${l.tastgrad_high}/${l.periode}`);
    $('led-glas').style.opacity = l.soll ? 0.2 + 0.8 * l.hell_prozent / 100 : 0.1;
    $('led-schein').style.opacity = l.soll ? l.hell_prozent / 100 : 0;
    $('b-led').setAttribute('aria-pressed', String(l.soll));
    const r = $('r-hell');
    if (!regler.zieht && !regler.unterwegs && regler.wunsch === null) r.value = l.hell_prozent;
    reglerLabel(Number(r.value), z);
  }

  /* z darf null sein, solange kein Zustand da ist: dann gilt die Periode 256. */
  function reglerLabel(prozent, z) {
    const periode = z ? z.led.periode : 256;
    const high = tastgradHigh(prozent, periode);
    setText('r-hell-val', `${prozent} % · HIGH ${high}/${periode}`);
    $('r-hell').setAttribute('aria-valuetext', `${prozent} Prozent, Tastgrad HIGH ${high} von ${periode}`);
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.led = {zeigen, reglerLabel};
})();
