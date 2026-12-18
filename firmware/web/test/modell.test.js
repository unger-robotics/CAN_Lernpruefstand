'use strict';
/* T-L06, Teil modell.js: fremdes Schema gibt einen Hinweis statt eines
 * Absturzes, sinkende Laufzeit heisst Neustart, dazu Historie und die
 * Aenderungsflags je Karte.
 * Lauf aus Code/esp32s3: node --test "web/test/*.test.js" */
const test = require('node:test');
const assert = require('node:assert/strict');
const modell = require('../src/js/modell.js');

function ereignis(nr, alter_ms, d, roh = 1, ms = 0) {
  return {nr, alter_ms, d, roh, ms};
}

/* Ein vollstaendiger Zustand im Schema v2 (src/net/zustand_json.cpp);
 * aenderung ueberschreibt Abschnitte. */
function zustand(laufzeit_ms, ereignisse = [], aenderung = {}) {
  return Object.assign({
    v: modell.SCHEMA, laufzeit_ms,
    knoten: {id: 0, rolle: 'solo', stufe: 1, fd: false, bau: 'Sep 11 2026 18:00:00'},
    led: {soll: false, hell_prozent: 50, tastgrad_high: 256, periode: 256, quelle: 'start', seit_ms: 900, blinkt: false},
    pwm: {hz: 1000, stufen: [1000, 5000], bits: 8, kanal: 0, periode: 256},
    pegel: {nr: 0, alter_ms: 0, gueltig: false, led_soll: false, hz: 0, perioden: 0, fenster_us: 0,
            proben: 0, auf_an: 0, soll_prozent: 0, ist_prozent: 0, luecke_max_us: 0, ok: false},
    taster: {pad_high: true, gedrueckt: false, druck_ms: 0, betaetigungen: 0, rohflanken: 0,
             ereignis_nr: ereignisse.length ? ereignisse[ereignisse.length - 1].nr : 0, ereignisse},
    pullup: {gehalten: true},
    board: {chip: 'ESP32-S3', rev: 0, kerne: 2, mhz: 240, flash_mb: 16, psram_mb: 8, mac: 'E0:72:A1:D8:63:F8',
            idf: 'v4.4.7-dirty', kern: '2.0.17'},
    wlan: {modus: 'access_point', ssid: 'AMR-ESP32S3', ip: '192.168.4.1', rssi: null, verbunden: true,
           host: 'amr-esp32s3', ap_offen: true, geraete: 1, modem_sleep: false},
    heap: {frei: 245120, min_frei: 231000, psram_frei: 8150000},
    tasks: {tick_max_us: 180, tick_max_us_1s: 40, tick_verfehlt: 0, anwendung_max_us: 90, anwendung_max_us_1s: 60,
            diag_max_us: 20400, http_max_ms: 3.1, log_verworfen: 0, befehle_verworfen: 0, pegel_verworfen: 0,
            pegel_zeitueberschreitung: 0, stack_frei: {anwendung: 2100, diag: 800, http: 5200}},
    http: {anfragen: 12, live: 0},
    konst: {ereignis_anzahl: 16, flash_gebaut_mb: 8, toleranz_pp: 5, entprell_ms: 20},
  }, aenderung);
}

/* Stufe 2: ein Knoten mit CAN in der Schleife (Bloecke can, partner, latenz). */
function knoten(laufzeit_ms, aenderung = {}) {
  return zustand(laufzeit_ms, [], Object.assign({
    knoten: {id: 1, rolle: 'A', stufe: 2, fd: false, bau: 'Sep 12 2026 12:00:00'},
    can: {aktiv: true, modus: 'schleife_extern', opmod: 5, wechsel: false, schleife: true, zustand: 'normal',
          bitrate: 500000, bitrate_daten: 0, tec: 0, rec: 0, bus_off: false, rx: 10, tx: 10, rx_ueberlauf: 0,
          ueberlauf_gesaettigt: false, tx_voll: 0, rx_stau: 0, rx_fremd: 0, fehler_treiber: 0, tx_puffer_max: 1,
          rx_puffer_max: 1, polls: 20, max_us: 300, max_us_1s: 120, modus_zeit: 0, handler_stack_frei: 400,
          flut: {laeuft: false, nachlauf: false, schleife: true, rest_ms: 0, gesendet: 0, empfangen: 0, luecken: 0,
                 tx_voll: 0, nr: 0},
          flut_partner: {laeuft: false, empfangen: 0, luecken: 0, rx_ueberlauf: 0, verfehlt: 0, dauer_ms: 0, nr: 0,
                         ende: 'vollstaendig', ab_anfang: false}},
    partner: {id: 2, zustand: 'lebt', lebt: true, alter_ms: 40, alive: 7, alive_empfangen: 70, verpasst: 0,
              timeouts: 0, neustarts: 0, betriebsart: 5, laufzeit_s: 1, taster: {gedrueckt: false, betaetigungen: 0},
              led: {bekannt: true, soll: false, hell_prozent: 50, quelle: 'start', blinkt: false}},
    latenz: {l1_letzte_us: 0, l1_direkt_us: 0, l1_max_us: 0, l1_p95_us: 0, l1_anzahl: 0, deadline_verfehlt: 0,
             quittung_fremd: 0, rtt_letzte_us: 900, rtt_p50_us: 900, rtt_p95_us: 1000, rtt_max_us: 1200,
             pings: 10, pongs: 10, pong_fremd: 0},
    konst: {ereignis_anzahl: 16, flash_gebaut_mb: 8, toleranz_pp: 5, entprell_ms: 20, partner_timeout_ms: 500,
            l1_deadline_us: 10000},
  }, aenderung));
}

test('Karten 05 und 06 nur mit CAN: solo, Firmware ohne Block, Knoten', () => {
  assert.equal(modell.mitCan(zustand(1000)), false);                          /* Stufe 1: kein Block */
  assert.equal(modell.mitCan(zustand(1000, [], {can: {aktiv: false}})), false); /* solo */
  assert.equal(modell.mitCan(knoten(1000)), true);
  assert.equal(modell.mitCan(null), false);
});

test('Aenderungsflags der CAN-Karten: can zieht beide Karten, latenz nur die Partner-Karte', () => {
  const m = modell.neu();
  modell.uebernehmen(m, knoten(1000));
  assert.equal(m.flags.can, true);
  assert.equal(m.flags.partner, true);
  modell.uebernehmen(m, knoten(1000));
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]), []);

  const mehr = knoten(1000);
  mehr.can = Object.assign({}, mehr.can, {rx: 11, tx: 11});
  modell.uebernehmen(m, mehr);
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['can', 'partner']);

  const flut = knoten(1000, {can: Object.assign({}, mehr.can, {
    flut_partner: Object.assign({}, mehr.can.flut_partner, {laeuft: true, empfangen: 250})})});
  modell.uebernehmen(m, flut); /* Flut des Partners (Stufe 2b): nur die CAN-Karten */
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['can', 'partner']);

  const l1 = knoten(1000, {can: flut.can});
  l1.latenz = Object.assign({}, l1.latenz, {l1_letzte_us: 1150, l1_anzahl: 1});
  modell.uebernehmen(m, l1);
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['partner']);
});

test('Stufe 3: Format, Mischbetrieb und Diagnose des Partners ziehen die CAN-Karten', () => {
  const fd = knoten(1000, {knoten: {id: 2, rolle: 'B', stufe: 3, fd: true, bau: 'Sep 16 2026 22:00:00',
                                    kennung: '04f3e51+09162200'}});
  fd.can = Object.assign({}, fd.can, {modus: 'normal', opmod: 0, schleife: false, bitrate_daten: 2000000,
    fd_faehig: true, format: 'fd', format_wechsel: 0, rx_format: 0,
    mischbetrieb: {erkannt: false, anzahl: 0, hinweise: 0, seit_ms: 0}});
  fd.partner = Object.assign({}, fd.partner, {fd: true, diagnose: null});
  const m = modell.neu();
  assert.equal(modell.uebernehmen(m, fd).ok, true);
  assert.equal(modell.mitCan(fd), true);

  const diagnose = knoten(1000, {knoten: fd.knoten, can: fd.can});
  diagnose.partner = Object.assign({}, fd.partner, {diagnose: {alter_ms: 200, anzahl: 1, heap_frei: 245000,
    heap_min: 231000, tick_max_us: 900, http_max_us: 12000, rtt_p50_us: 1900, rtt_p95_us: 2100, rtt_max_us: 2400,
    kennung: '04f3e51+09162201'}});
  modell.uebernehmen(m, diagnose);
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['partner']);

  const classic = knoten(1000, {knoten: fd.knoten, partner: diagnose.partner});
  classic.can = Object.assign({}, fd.can, {format: 'classic', bitrate_daten: 0, format_wechsel: 1, rx_format: 3,
    mischbetrieb: {erkannt: true, anzahl: 1, hinweise: 3, seit_ms: 40}});
  modell.uebernehmen(m, classic);
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['can', 'partner']);
});

test('fremdes Schema: Hinweis statt Absturz, kein Zustand uebernommen', () => {
  const m = modell.neu();
  const r = modell.uebernehmen(m, zustand(1000, [], {v: modell.SCHEMA + 1}));
  assert.equal(r.ok, false);
  assert.equal(r.hinweis.titel, 'Fremdes Schema');
  assert.match(r.hinweis.text, new RegExp(`v=${modell.SCHEMA + 1}\\b`));
  assert.match(r.hinweis.text, new RegExp(`v=${modell.SCHEMA}\\b`));
  assert.equal(m.zustand, null);
  for (const kaputt of [null, undefined, 'kaputt', 42, {}, {v: '1'}]) {
    assert.doesNotThrow(() => modell.uebernehmen(m, kaputt));
    assert.equal(modell.uebernehmen(m, kaputt).ok, false);
  }
  assert.equal(m.zustand, null);
});

test('Firmware vor Stufe 1 (v=1) ergibt den Hinweis, nicht den Zustand', () => {
  assert.equal(modell.SCHEMA, 2);
  const m = modell.neu();
  const alt = {v: 1, bau: 'Sep 10 2026 21:00:00', laufzeit_ms: 5000, schleife: {max_ms: 21.4, max_ms_1s: 1.2}};
  const r = modell.uebernehmen(m, alt);
  assert.equal(r.ok, false);
  assert.match(r.hinweis.text, /v=1\b.*v=2\b/);
  assert.equal(m.zustand, null);
});

test('fremdes Schema laesst den letzten gueltigen Zustand stehen', () => {
  const m = modell.neu();
  const gut = zustand(1000);
  assert.equal(modell.uebernehmen(m, gut).ok, true);
  assert.equal(modell.uebernehmen(m, zustand(2000, [], {v: 99})).ok, false);
  assert.equal(m.zustand, gut);
});

test('Neustart: sinkende Laufzeit leert Historie und Zaehler', () => {
  const m = modell.neu();
  modell.uebernehmen(m, zustand(60000, [ereignis(1, 3000, 1), ereignis(2, 2800, 0, 3, 200), ereignis(3, 900, 1)]));
  assert.equal(m.historie.size, 3);
  assert.equal(modell.uebernehmen(m, zustand(61000)).neustart, false);

  const r = modell.uebernehmen(m, zustand(1200, [ereignis(1, 500, 1)]));
  assert.equal(r.ok, true);
  assert.equal(r.neustart, true);
  assert.equal(r.hinweis.titel, 'Board neu gestartet');
  assert.equal(r.hinweis.text, 'Die Laufzeit ist gesunken – Zähler und Prell-Historie beginnen von vorn.');
  assert.deepEqual([...m.historie.keys()], [1]);
  assert.equal(m.zuletztGesehen, 1);
  assert.equal(m.verpasst, 0);
});

test('gleiche oder steigende Laufzeit ist kein Neustart', () => {
  const m = modell.neu();
  assert.equal(modell.uebernehmen(m, zustand(5000)).neustart, false);
  assert.equal(modell.uebernehmen(m, zustand(5000)).neustart, false);
  const r = modell.uebernehmen(m, zustand(5300));
  assert.equal(r.neustart, false);
  assert.equal(r.hinweis, null);
});

test('Historie: Zeit als Laufzeit des Boards, Luecken zaehlen als verpasst', () => {
  const m = modell.neu();
  modell.uebernehmen(m, zustand(10000, [ereignis(1, 4000, 1), ereignis(2, 3800, 0, 11, 200), ereignis(3, 1000, 1)]));
  assert.equal(m.historie.get(2).t, 6200);
  assert.equal(m.historie.get(2).roh, 11);
  assert.equal(m.verpasst, 0);
  modell.uebernehmen(m, zustand(12000, [ereignis(7, 300, 1), ereignis(8, 100, 0, 2, 180)]));
  assert.equal(m.verpasst, 3);
  assert.equal(m.zuletztGesehen, 8);
});

test('Historie haelt so viele Flanken wie der Ringpuffer des Boards (konst), die neuesten', () => {
  const liste = [];
  for (let nr = 1; nr <= 20; nr++) liste.push(ereignis(nr, 21000 - nr * 1000, nr % 2));

  const m = modell.neu();
  modell.uebernehmen(m, zustand(30000, liste));
  assert.equal(m.historie.size, 16);
  assert.equal(Math.min(...m.historie.keys()), 5);

  const klein = modell.neu();
  const konst = {ereignis_anzahl: 8, flash_gebaut_mb: 8, toleranz_pp: 5, entprell_ms: 20};
  modell.uebernehmen(klein, zustand(30000, liste, {konst}));
  assert.equal(klein.historie.size, 8);
  assert.equal(Math.min(...klein.historie.keys()), 13);
});

test('Aenderungsflags: erster Zustand alle, danach nur betroffene Karten', () => {
  const m = modell.neu();
  modell.uebernehmen(m, zustand(1000));
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), Object.keys(modell.KARTEN).sort());

  modell.uebernehmen(m, zustand(1000));
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]), []);

  const an = zustand(1000);
  an.led = Object.assign({}, an.led, {soll: true, tastgrad_high: 128, quelle: 'taster'});
  modell.uebernehmen(m, an);
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['led', 'pwm']);

  modell.uebernehmen(m, Object.assign(zustand(1300), {led: an.led}));
  assert.deepEqual(Object.keys(m.flags).filter(k => m.flags[k]).sort(), ['kopf', 'taster']);
});
