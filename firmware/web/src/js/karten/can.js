/* Karte 05 -- CAN ueber den MCP2518FD: Modus, OPMOD und begin() als Soll; Rahmen,
 * Fehlerzaehler, Ueberlauf und Urteil als Ist; die eigene Flut, solange sie laeuft oder eine
 * hinter ihr liegt, und ausser der Schleife die Flut des Partners mit der Bilanz dieses
 * Knotens als Empfaenger (docs/entwurf/stufe-2b.md, 8); dazu der Chip Knoten in der Leiste. In FD-faehigen
 * Builds der Umschalter Classic | FD (docs/entwurf/stufe-3.md, 7.3).
 * Sichtbar nur mit can.aktiv (start.js). Felder: src/net/zustand_json.cpp, Block can. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText, ansagen} = Dash.dom;
  const {zahl, dauer, zeitText} = Dash.format;

  const MODUS = {normal: 'Normal', schleife_extern: 'Schleife extern', schleife_intern: 'Schleife intern'};
  const ENDE = {vollstaendig: 'vollständig', abwesend: 'abgebrochen: Partner abwesend',
                neustart: 'abgebrochen: Neustart des Partners', moduswechsel: 'abgebrochen: Moduswechsel'};

  const hex8 = n => `0x${Number(n).toString(16).toUpperCase().padStart(8, '0')}`;

  let formatVerbunden = false;

  function bitrateText(c) {
    const nominal = `${zahl(c.bitrate / 1000, 0)} kbit/s`;
    return c.format === 'fd' ? `${nominal} + ${zahl(c.bitrate_daten / 1e6, 0)} Mbit/s FD` : `${nominal} Classic`;
  }

  /* Umschalter Classic | FD -- einmal verbinden; waehrend eines Wechsels gesperrt. */
  function formatZeigen(c) {
    const zeile = $('can-format');
    zeile.hidden = !c.fd_faehig;
    if (!c.fd_faehig) return;
    if (!formatVerbunden) {
      formatVerbunden = true;
      for (const b of zeile.children) {
        b.addEventListener('click', () => Dash.transport.aktion('api/can_format', {fd: b.dataset.fd}));
      }
    }
    for (const b of zeile.children) {
      b.setAttribute('aria-pressed', String((b.dataset.fd === '1') === (c.format === 'fd')));
      b.disabled = Boolean(c.wechsel);
    }
  }

  function urteil(c) {
    if (c.fehler_treiber) {
      return ['bad', `begin() meldet ${hex8(c.fehler_treiber)} – 5 V am Modul, SPI-Leitungen, Quarz?`];
    }
    if (c.zustand === 'bus_off') return ['bad', 'Bus-Off – der Controller sendet nicht mehr'];
    if (c.wechsel || c.zustand === 'konfig') return ['warn', 'Moduswechsel läuft'];
    if (c.mischbetrieb && c.mischbetrieb.erkannt) {
      return ['bad', `Mischbetrieb Classic/FD – der Partner sendet nicht ${c.format === 'fd' ? 'FD' : 'Classic'}`
        + ` (rx Format ${zahl(c.rx_format, 0)}); Format an beiden Knoten gleich stellen`];
    }
    if (c.zustand === 'eingeschraenkt') {
      const ohne = c.modus === 'normal' ? ' – ohne Partner oder Abschluss fehlt die Bestätigung' : '';
      return ['warn', `eingeschränkt: TEC ${c.tec}, REC ${c.rec}${ohne}`];
    }
    return ['good', `normal – ${MODUS[c.modus] || c.modus}, TEC ${c.tec}, REC ${c.rec}`];
  }

  /* empfangen null (Stufe 2b, Normal): den Empfang zaehlt der Partner -- zahl(null) ergaebe 0. */
  function flutText(f) {
    const zaehlt = f.empfangen !== null && f.empfangen !== undefined;
    const rest = zaehlt
      ? ` · empfangen ${zahl(f.empfangen, 0)} · Lücken ${zahl(f.luecken, 0)} · tx voll ${zahl(f.tx_voll, 0)}`
      : ` · tx voll ${zahl(f.tx_voll, 0)} · Empfang zählt der Partner`;
    if (f.laeuft || f.nachlauf) {
      const lage = f.laeuft ? `Flut läuft, noch ${dauer(f.rest_ms)}` : 'Flut im Nachlauf';
      return `${lage} · gesendet ${zahl(f.gesendet, 0)}${rest}`;
    }
    if (f.nr) {
      return `letzte Flut (#${f.nr}): gesendet ${zahl(f.gesendet, 0)}${rest}`;
    }
    return '';
  }

  /* Bilanz als Empfaenger -- in der Schleife rechnet der Sender selbst ab. */
  function flutPartnerText(c) {
    const p = c.flut_partner;
    if (!p || c.schleife) return '';
    const bilanz = `empfangen ${zahl(p.empfangen, 0)} · Lücken ${zahl(p.luecken, 0)}`;
    if (p.laeuft) {
      return `Flut des Partners läuft seit ${dauer(p.dauer_ms)} · ${bilanz}${p.ab_anfang ? '' : ' · ohne Anfang'}`;
    }
    if (p.nr) {
      const summe = p.empfangen + p.luecken;
      const verlust = summe ? ` · Verlust ${zahl(100 * p.luecken / summe, 3)} %` : '';
      return `letzte Flut des Partners (#${p.nr}): ${bilanz}${verlust} · rx Überlauf ${zahl(p.rx_ueberlauf, 0)} · `
        + `${ENDE[p.ende] || p.ende}${p.ab_anfang ? '' : ' · ohne Anfang'}`;
    }
    return '';
  }

  function zeigen(z) {
    const c = z.can;
    const modus = MODUS[c.modus] || c.modus;
    setText('c-knoten-text', `${z.knoten.rolle} · ${modus}${c.fd_faehig ? (c.format === 'fd' ? ' · FD' : ' · Classic') : ''}`);
    setText('can-note', `${bitrateText(c)} · INT gepollt`);
    formatZeigen(c);
    setText('can-modus', c.wechsel ? `${modus} …` : modus);
    setText('can-opmod', String(c.opmod));
    setText('can-begin', c.fehler_treiber ? hex8(c.fehler_treiber) : '0 · ok');
    setText('can-rx', zahl(c.rx, 0));
    setText('can-tx', zahl(c.tx, 0));
    setText('can-txvoll', zahl(c.tx_voll, 0));
    setText('can-tecrec', `${c.tec} / ${c.rec}`);
    setText('can-ueberlauf', c.ueberlauf_gesaettigt ? '≥ 255' : zahl(c.rx_ueberlauf, 0));
    setText('can-stau', `${zahl(c.rx_stau, 0)} · ${zahl(c.rx_fremd, 0)}`);
    setText('can-tick', `max ${zeitText(c.max_us_1s / 1000)} letzte Sekunde, ${zeitText(c.max_us / 1000)} seit Start`);
    setText('can-polls', zahl(c.polls, 0));

    const [klasse, text] = urteil(c);
    $('can-urteil').className = `verdict ${klasse}`;
    setText('can-urteil', text);
    $('can-ist').className = `block ist${klasse === 'good' ? '' : ' warn'}`;
    ansagen('can', `CAN ${c.zustand}`);

    const flut = flutText(c.flut);
    $('can-flut').hidden = !flut;
    setText('can-flut', flut);
    const partner = flutPartnerText(c);
    $('can-flut-partner').hidden = !partner;
    setText('can-flut-partner', partner);
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.can = {zeigen};
})();
