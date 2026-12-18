/* Start des Dashboards: haelt das Modell, zeichnet die geaenderten Karten,
 * zeigt Kopf, Verbindung und Hinweise, sperrt die Bedienung, verdrahtet Knoepfe
 * und Regler und startet den Transport. Laeuft als letzte Datei
 * (web/manifest.txt) -- alle anderen Module stehen dann in window.Dash. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText, ansagen} = Dash.dom;
  const {dauer, netzText} = Dash.format;
  const transport = Dash.transport;
  const karten = Dash.karten;

  const modell = Dash.modell.neu();
  const regler = {zieht: false, wunsch: null, unterwegs: false};
  let hinweisTimer = 0;
  let canSichtbar = false;

  const gesperrt = () => !modell.zustand || transport.lage.fehlerInFolge >= transport.FEHLER_GETRENNT;

  function hinweisZeigen(titel, text) {
    setText('hinweis-titel', titel);
    setText('hinweis-text', text);
    $('hinweis').hidden = false;
    clearTimeout(hinweisTimer);
    hinweisTimer = setTimeout(() => { $('hinweis').hidden = true; }, 15000);
  }

  /* Neuer Zustand vom Transport. Bei fremdem Schema bleibt der alte stehen. */
  function daten(d) {
    const r = Dash.modell.uebernehmen(modell, d);
    if (r.hinweis) hinweisZeigen(r.hinweis.titel, r.hinweis.text);
    if (!r.ok) {
      verbindungZeigen();
      return;
    }
    zeichnen();
  }

  /* Nur Karten, deren Abschnitte sich geaendert haben (modell.js, KARTEN);
   * Verbindung und Sperre immer. */
  function zeichnen() {
    const z = modell.zustand;
    const geaendert = modell.flags;
    if (geaendert.kopf) kopfZeigen(z);
    if (geaendert.led) karten.led.zeigen(z, regler);
    if (geaendert.pwm) karten.pwm.zeigen(z);
    if (geaendert.pegel) karten.pwm.pegelZeigen(z);
    if (geaendert.taster) karten.taster.zeigen(z, modell);
    if (geaendert.board) karten.board.zeigen(z);
    canKartenZeigen(z, geaendert);
    verbindungZeigen();
  }

  /* Stufe 2: Karten 05 und 06 samt Chip Knoten nur mit CAN (modell.mitCan). Werden
   * sie sichtbar, zeichnen sie sofort, auch ohne Aenderungsflag. */
  function canKartenZeigen(z, geaendert) {
    const can = Dash.modell.mitCan(z);
    const neu = can && !canSichtbar;
    if (can !== canSichtbar) {
      canSichtbar = can;
      for (const id of ['karte-can', 'karte-partner', 'c-knoten']) $(id).hidden = !can;
    }
    if (!can) return;
    if (neu || geaendert.can) karten.can.zeigen(z);
    if (neu || geaendert.partner) karten.partner.zeigen(z);
  }

  function verbindungZeigen() {
    const lage = transport.lage;
    let klasse = 'ok';
    let wort = 'verbunden';
    let text = `Abfrage · ${Math.round(lage.antwortMs)} ms`;
    if (!modell.zustand) {
      klasse = 'bad'; wort = 'verbinde'; text = lage.fehlerInFolge ? 'keine Antwort …' : 'verbinde …';
    } else if (lage.fehlerInFolge >= transport.FEHLER_GETRENNT) {
      klasse = 'bad'; wort = 'getrennt';
      text = `getrennt · Stand vor ${dauer(performance.now() - lage.letzterErfolg)}`;
    } else if (transport.liveLaeuft()) {
      wort = 'live'; text = 'live · Push vom Board';
    } else if (lage.fehlerInFolge > 0 || lage.antwortMs > transport.LANGSAM_MS) {
      klasse = 'warn'; wort = 'langsam'; text = `langsam · ${Math.round(lage.antwortMs)} ms`;
    }
    $('c-verbindung').className = `chip ${klasse}`;
    setText('c-verbindung-text', text);
    ansagen('verbindung', `Verbindung ${wort}`);
    document.body.classList.toggle('getrennt', !!modell.zustand && lage.fehlerInFolge >= transport.FEHLER_GETRENNT);
    bedienungSperren();
  }

  function bedienungSperren() {
    const aus = gesperrt();
    const blinkt = !!(modell.zustand && modell.zustand.led.blinkt);
    $('b-led').disabled = aus;
    $('r-hell').disabled = aus;
    $('b-blinken').disabled = aus || blinkt;
    $('b-pegel').disabled = aus || blinkt;
    for (const b of $('stufen').children) b.disabled = aus;
  }

  function kopfZeigen(z) {
    const w = z.wlan;
    setText('c-netz', netzText(w) + (w.modus === 'access_point' ? (w.ap_offen ? ' · offen' : ' · WPA2') : ''));
    setText('c-adresse', w.ip);
    setText('c-laufzeit', dauer(z.laufzeit_ms));
  }

  /* Hoechstens eine Anfrage unterwegs; danach geht der zuletzt gewuenschte Wert. */
  async function reglerSenden(prozent) {
    regler.wunsch = prozent;
    if (regler.unterwegs) return;
    regler.unterwegs = true;
    while (regler.wunsch !== null) {
      const wert = regler.wunsch;
      regler.wunsch = null;
      if (modell.zustand && modell.zustand.led.hell_prozent === wert) continue;
      await transport.aktion('api/hell', {prozent: wert});
    }
    regler.unterwegs = false;
  }

  /* ----------------------------------------------------------- Bedienung */
  $('b-led').addEventListener('click', () => transport.aktion('api/led'));
  $('b-blinken').addEventListener('click', () => transport.aktion('api/blinken'));
  $('b-pegel').addEventListener('click', () => transport.aktion('api/pegel'));

  const r = $('r-hell');
  r.addEventListener('input', () => {
    regler.zieht = true;
    karten.led.reglerLabel(Number(r.value), modell.zustand);
    reglerSenden(Number(r.value));
  });
  r.addEventListener('change', () => {
    regler.zieht = false;
    reglerSenden(Number(r.value));
  });

  karten.pwm.einrichten(modell);
  bedienungSperren();
  transport.starten({daten, status: verbindungZeigen, hinweis: hinweisZeigen, gesperrt});
})();
