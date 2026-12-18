/* Verbindung zum Board.
 *
 * Normalfall: das Board schickt jede Aenderung sofort ueber /api/live
 * (Server-Sent Events), sonst spaetestens jede Sekunde. Bleibt das aus, fragt
 * die Seite /api/zustand im Takt POLL_MS ab, bis EventSource wieder verbunden
 * ist. Der WebServer des Kerns wartet bis zu 5 s auf eine Anfrage -- TIMEOUT_MS
 * bleibt darunter.
 *
 * Kennt keine Karten: starten() bekommt Rueckrufe fuer neue Daten, fuer den
 * Verbindungsstatus, fuer Hinweise und fuer die Sperre der Bedienung. */
(function () {
  'use strict';
  const Dash = window.Dash = window.Dash || {};

  const LIVE_STILL_MS = 2500;
  const POLL_MS = 300;
  const TIMEOUT_MS = 3000;
  const BACKOFF_MAX_MS = 5000;
  const LANGSAM_MS = 1000;
  const FEHLER_GETRENNT = 3;

  /* Fuer die Anzeige lesbar, geschrieben nur in dieser Datei. */
  const lage = {fehlerInFolge: 0, antwortMs: 0, letzterErfolg: 0};
  let timer = 0;
  let abrufLaeuft = false;
  let liveQuelle = null;        /* EventSource auf api/live */
  let liveSeit = -Infinity;     /* performance.now() des letzten Ereignisses */
  let rueck = null;             /* {daten, status, hinweis, gesperrt} aus starten() */

  async function holen(url, optionen = {}) {
    const abbruch = new AbortController();
    const t0 = performance.now();
    const wecker = setTimeout(() => abbruch.abort(), TIMEOUT_MS);
    try {
      const antwort = await fetch(url, {cache: 'no-store', signal: abbruch.signal, ...optionen});
      const daten = await antwort.json().catch(() => null);
      return {ok: antwort.ok, status: antwort.status, daten, ms: performance.now() - t0};
    } finally {
      clearTimeout(wecker);
    }
  }

  const liveLaeuft = () => performance.now() - liveSeit < LIVE_STILL_MS;

  function erfolg(daten, ms) {
    lage.fehlerInFolge = 0;
    if (ms !== null) lage.antwortMs = ms;
    lage.letzterErfolg = performance.now();
    rueck.daten(daten);
  }

  function fehlschlag() {
    lage.fehlerInFolge += 1;
    rueck.status();
  }

  function liveStarten() {
    if (liveQuelle || !('EventSource' in window)) return;
    liveQuelle = new EventSource('api/live');
    liveQuelle.onmessage = ev => {
      let daten;
      try { daten = JSON.parse(ev.data); } catch (e) { return; }
      liveSeit = performance.now();
      erfolg(daten, null);
    };
    /* EventSource verbindet selbst neu; bis dahin uebernimmt die Abfrage. */
    liveQuelle.onerror = () => {
      liveSeit = -Infinity;
      rueck.status();
      planen();
    };
  }

  function liveBeenden() {
    if (liveQuelle) liveQuelle.close();
    liveQuelle = null;
    liveSeit = -Infinity;
  }

  async function abrufen() {
    if (abrufLaeuft || document.hidden) return;
    if (liveLaeuft()) {
      rueck.status();
      planen();
      return;
    }
    abrufLaeuft = true;
    clearTimeout(timer);
    try {
      const r = await holen('api/zustand');
      if (!r.ok || !r.daten) throw new Error(`HTTP ${r.status}`);
      erfolg(r.daten, r.ms);
    } catch (e) {
      fehlschlag();
    } finally {
      abrufLaeuft = false;
      planen();
    }
  }

  function planen() {
    clearTimeout(timer);
    if (document.hidden) return;
    const warten = lage.fehlerInFolge === 0 ? POLL_MS
      : Math.min(BACKOFF_MAX_MS, POLL_MS * 2 ** lage.fehlerInFolge);
    timer = setTimeout(abrufen, warten);
  }

  async function aktion(url, felder = {}) {
    if (rueck.gesperrt()) return;
    try {
      const r = await holen(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: new URLSearchParams(felder).toString(),
      });
      if (r.ok && r.daten) {
        erfolg(r.daten, r.ms);
      } else {
        rueck.hinweis(`Befehl abgelehnt · HTTP ${r.status}`,
          r.daten && r.daten.fehler ? r.daten.fehler : url);
      }
    } catch (e) {
      fehlschlag();
      rueck.hinweis('Befehl nicht angekommen', `${url} – keine Antwort binnen ${TIMEOUT_MS / 1000} s`);
    }
  }

  /* Verdeckt: Live-Verbindung schliessen und nicht abfragen -- das gibt den Platz
   * auf dem Board frei (LIVE_ANZAHL). */
  function sichtbarkeitGeaendert() {
    if (document.hidden) {
      clearTimeout(timer);
      liveBeenden();
    } else {
      liveStarten();
      abrufen();
    }
  }

  /* rueckrufe: daten(zustand), status(), hinweis(titel, text), gesperrt() */
  function starten(rueckrufe) {
    rueck = rueckrufe;
    document.addEventListener('visibilitychange', sichtbarkeitGeaendert);
    liveStarten();
    abrufen();
  }

  Dash.transport = {starten, aktion, liveLaeuft, lage, TIMEOUT_MS, LANGSAM_MS, FEHLER_GETRENNT};
})();
