'use strict';
/* T-L06, Teil format.js: Texte des Dashboards, Beispiele aus den Karten und
 * aus den Werten der README (Tastgrad HIGH 128/256 bei 50 %, 205/256 bei 20 %).
 * Lauf aus Code/esp32s3: node --test "web/test/*.test.js" */
const test = require('node:test');
const assert = require('node:assert/strict');
const f = require('../src/js/format.js');

test('zahl: deutsches Zahlformat mit fester Stellenzahl', () => {
  assert.equal(f.zahl(19356, 0), '19.356');
  assert.equal(f.zahl(49.3, 1), '49,3');
  assert.equal(f.zahl(8, 2), '8,00');
  assert.equal(f.zahl('5', 0), '5');
  assert.equal(f.zahl(0.7), '1');
});

test('dauer: ms, s, min und h', () => {
  assert.equal(f.dauer(380), '380 ms');
  assert.equal(f.dauer(999.4), '999 ms');
  assert.equal(f.dauer(1500), '1,5 s');
  assert.equal(f.dauer(61000), '1 min 1 s');
  assert.equal(f.dauer(3725000), '1 h 2 min');
});

test('dauerKurz: ganze Einheiten, abgerundet', () => {
  assert.equal(f.dauerKurz(59999), '59 s');
  assert.equal(f.dauerKurz(60000), '1 min');
  assert.equal(f.dauerKurz(3599999), '59 min');
  assert.equal(f.dauerKurz(7200000), '2 h');
});

test('zeitText: Perioden der drei PWM-Stufen und Fenster der Pegelprobe', () => {
  assert.equal(f.zeitText(1000 / 100), '10 ms');
  assert.equal(f.zeitText(1000 / 1000), '1 ms');
  assert.equal(f.zeitText(1000 / 5000), '200 µs');
  assert.equal(f.zeitText(2.5), '2,5 ms');
  assert.equal(f.zeitText(20000 / 1000), '20 ms');
});

test('hzText: Hz unter 1000, darueber kHz', () => {
  assert.equal(f.hzText(100), '100 Hz');
  assert.equal(f.hzText(1000), '1 kHz');
  assert.equal(f.hzText(5000), '5 kHz');
  assert.equal(f.hzText(1500), '1,5 kHz');
});

test('tastgradHigh: aktiv LOW, 0 % ist die ganze Periode HIGH', () => {
  assert.equal(f.tastgradHigh(50, 256), 128);
  assert.equal(f.tastgradHigh(20, 256), 205);
  assert.equal(f.tastgradHigh(0, 256), 256);
  assert.equal(f.tastgradHigh(100, 256), 0);
});

test('anteilLow: LOW-Anteil aus dem Tastgrad, auf 0 bis 1 begrenzt', () => {
  const led = (tastgrad_high, periode = 256) => ({led: {tastgrad_high, periode}});
  assert.equal(f.anteilLow(led(128)), 0.5);
  assert.equal(f.anteilLow(led(256)), 0);
  assert.equal(f.anteilLow(led(0)), 1);
  assert.equal(f.anteilLow(led(300)), 0);
});

test('netzText: drei Modi', () => {
  assert.equal(f.netzText({modus: 'heimnetz'}), 'Heimnetz');
  assert.equal(f.netzText({modus: 'access_point'}), 'Access Point');
  assert.equal(f.netzText({modus: 'verbinde'}), 'verbinde');
});
