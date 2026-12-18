/* Karte 04 -- Board und WLAN: Chip, Flash, PSRAM, MAC, Kern, Pull-up-Gegenprobe,
 * WLAN, Adresse, Heap, Takt der Tasks, HTTP. */
(function () {
  'use strict';
  const Dash = window.Dash;
  const {$, setText} = Dash.dom;
  const {zahl, netzText, zeitText} = Dash.format;

  function zeigen(z) {
    const b = z.board;
    const w = z.wlan;
    const t = z.tasks;
    setText('bd-bau', `Bau ${z.knoten.bau}`);
    setText('bd-chip', `${b.chip} Rev. ${b.rev} · ${b.kerne} Kerne · ${b.mhz} MHz`);
    const gebaut = z.konst.flash_gebaut_mb ? `gebaut für ${z.konst.flash_gebaut_mb} MB` : 'Bauziel unbekannt';
    setText('bd-flash', `${b.flash_mb} MB laut Flash-ID · ${gebaut}`);
    setText('bd-psram', `${zahl(b.psram_mb, 2)} MB als Heap`);
    setText('bd-mac', b.mac);
    setText('bd-idf', `${b.idf} · Arduino-Kern ${b.kern}`);
    setText('bd-pullup', z.pullup.gehalten
      ? 'extern, hält gegen den internen Pull-down · ok (Probe beim Start)'
      : 'FEHLT? D1 fiel gegen den internen Pull-down auf LOW – oder der Taster war gedrückt');
    $('bd-pullup').style.color = z.pullup.gehalten ? 'var(--green)' : 'var(--orange)';
    let netz = `${netzText(w)} „${w.ssid}“`;
    if (w.modus === 'heimnetz') netz += w.verbunden ? ` · RSSI ${w.rssi} dBm` : ' · getrennt';
    if (w.modus === 'access_point') netz += ` · ${w.ap_offen ? 'offen' : 'WPA2'} · ${w.geraete} Gerät(e)`;
    if (w.modem_sleep) netz += ' · Modem-Sleep an';
    setText('bd-wlan', netz);
    setText('bd-adresse', w.modus === 'heimnetz' ? `http://${w.ip}/ · http://${w.host}/` : `http://${w.ip}/`);
    $('ap-warnung').hidden = !(w.modus === 'access_point' && w.ap_offen);
    setText('bd-heap', `${zahl(z.heap.frei / 1024, 0)} KiB frei · min. ${zahl(z.heap.min_frei / 1024, 0)} KiB · `
      + `PSRAM ${zahl(z.heap.psram_frei / 1048576, 2)} MiB frei`);
    /* Takt von task_anwendung: Abweichung vom 1-ms-Abstand (LNFA-06). */
    setText('bd-tasks', `Takt ±${zeitText(t.tick_max_us_1s / 1000)} letzte Sekunde · `
      + `±${zeitText(t.tick_max_us / 1000)} seit Start · ${zahl(t.tick_verfehlt, 0)} verfehlt · `
      + `Tick-Arbeit max ${zeitText(t.anwendung_max_us / 1000)}`);
    setText('bd-http', `${zahl(z.http.anfragen, 0)} Anfragen · längste ${zahl(t.http_max_ms, 1)} ms · `
      + `${z.http.live ?? 0} Live-Verbindung(en)`);
  }

  Dash.karten = Dash.karten || {};
  Dash.karten.board = {zeigen};
})();
