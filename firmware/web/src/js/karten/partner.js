/* Karte 06 -- Partner und Kreuz: Lage aus den Heartbeats, Alter, Alive, Luecken,
 * Timeouts und seine LED; darunter L1 und RTT mit Urteil. In der Schleife ist der
 * Partner dieser Knoten selbst (Auftrag, Abschnitt 3). Im Format FD dazu die Diagnose des
 * Partners (docs/entwurf/stufe-3.md, 10). Sichtbar nur mit can.aktiv (start.js). Felder:
 * src/net/zustand_json.cpp, Bloecke partner und latenz. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText, ansagen} = Dash.dom;
  const {zahl, dauer, zeitText} = Dash.format;

  /* Soll aus dem Auftrag -- die Firmware kennt nur die Grenze (konst.l1_deadline_us):
   * LNFA-11 L1 in der Schleife hoechstens 3 ms, LNFA-01 L1 zwischen zwei Knoten 5 ms. */
  const SOLL_SCHLEIFE_US = 3000;
  const SOLL_KNOTEN_US = 5000;

  const QUELLE = {start: 'Start', taster: 'Taster', befehl: 'serieller Befehl',
                  dashboard: 'Dashboard', blinktest: 'Blinktest', can: 'CAN'};
  const LAGE = {lebt: 'ok', abwesend: 'bad', unbekannt: 'warn'};

  const us = v => zeitText(v / 1000);

  function ledText(led) {
    if (!led.bekannt) return '–';
    if (led.blinkt) return 'blinkt';
    return `${led.soll ? 'an' : 'aus'} · ${QUELLE[led.quelle] || led.quelle}`;
  }

  function urteil(l, schleife, grenze) {
    if (!l.l1_anzahl) return ['', 'noch keine Quittung – Taster drücken'];
    const soll = schleife ? SOLL_SCHLEIFE_US : SOLL_KNOTEN_US;
    if (l.l1_p95_us <= soll && !l.deadline_verfehlt) {
      return ['good', `ok – L1 p95 ${us(l.l1_p95_us)} höchstens ${us(soll)} (${schleife ? 'LNFA-11' : 'LNFA-01'})`];
    }
    if (!l.deadline_verfehlt) {
      return ['warn', `über dem Soll – L1 p95 ${us(l.l1_p95_us)} gegen ${us(soll)}, Grenze ${us(grenze)} gehalten`];
    }
    return ['bad', `Grenze verletzt – ${zahl(l.deadline_verfehlt, 0)}-mal über ${us(grenze)}`];
  }

  /* Kommt nur im Format FD -- bis dahin verborgen. */
  function diagnoseZeigen(d) {
    $('partner-diagnose').hidden = !d;
    if (!d) return;
    setText('pd-kennung', d.kennung);
    setText('pd-heap', `${zahl(d.heap_frei / 1024, 0)} KiB · ${zahl(d.heap_min / 1024, 0)} KiB`);
    setText('pd-takt', `${us(d.tick_max_us)} · ${us(d.http_max_us)}`);
    setText('pd-rtt', `${us(d.rtt_p50_us)} · ${us(d.rtt_p95_us)} · ${us(d.rtt_max_us)}`);
    setText('pd-alter', `${dauer(d.alter_ms)} · ${zahl(d.anzahl, 0)}`);
  }

  function zeigen(z) {
    const p = z.partner;
    const l = z.latenz;
    const schleife = z.can.schleife;
    const bekannt = p.alive_empfangen > 0; /* nie gehoert: kein Alter, kein Alive -- auch wenn abwesend */
    setText('partner-note', schleife ? 'Schleife · Partner = dieser Knoten' : `Knoten ${p.id === 1 ? 'A' : 'B'}`);
    $('partner-lage').className = `chip ${LAGE[p.zustand] || 'warn'}`;
    setText('partner-lage-text', p.zustand);
    ansagen('partner', `Partner ${p.zustand}`);
    setText('partner-alter', bekannt ? dauer(p.alter_ms) : '–');
    setText('partner-alive', bekannt ? String(p.alive) : '–');
    setText('partner-verpasst', zahl(p.verpasst, 0));
    setText('partner-timeouts', zahl(p.timeouts, 0));
    setText('partner-led', ledText(p.led));
    diagnoseZeigen(p.diagnose);

    const direkt = schleife && l.l1_direkt_us ? us(l.l1_direkt_us) : '–';
    setText('lat-l1', l.l1_anzahl ? `${us(l.l1_letzte_us)} · ${direkt}` : '–');
    setText('lat-l1-p95', l.l1_anzahl ? `${us(l.l1_p95_us)} · ${us(l.l1_max_us)} · ${zahl(l.l1_anzahl, 0)} Drücke` : '–');
    setText('lat-deadline', `${zahl(l.deadline_verfehlt, 0)} von ${zahl(l.l1_anzahl, 0)} über ${us(z.konst.l1_deadline_us)}`
      + ` · Quittungen fremd ${zahl(l.quittung_fremd, 0)}`);
    setText('lat-rtt', l.pongs ? `${us(l.rtt_p50_us)} · ${us(l.rtt_p95_us)} · ${us(l.rtt_max_us)}` : '–');
    setText('lat-pings', `${zahl(l.pings, 0)} · ${zahl(l.pongs, 0)} · fremd ${zahl(l.pong_fremd, 0)}`);

    const [klasse, text] = urteil(l, schleife, z.konst.l1_deadline_us);
    $('lat-urteil').className = klasse ? `verdict ${klasse}` : 'verdict';
    setText('lat-urteil', text);
    $('latenz-block').className = `block ist${!l.l1_anzahl ? ' leer' : klasse === 'good' ? '' : ' warn'}`;
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.partner = {zeigen};
})();
