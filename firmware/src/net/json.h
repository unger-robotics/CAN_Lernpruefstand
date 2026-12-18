/* JSON-Schreiber -- haengt formatierten Text an einen festen Puffer.
 *
 * Zweck:          Antworten der HTTP-API ohne Heap und ohne Bibliothek. Laeuft der
 *                 Puffer ueber, bleibt voll gesetzt; der Aufrufer antwortet dann
 *                 mit 500 -- nie mit einem abgeschnittenen JSON.
 * Besitzer-Task:  task_http (Stufe 1 bis C5: loop()); ein Puffer je Schreiber.
 * Schnittstelle:  JsonPuffer ueber einem Feld des Aufrufers; json_beginnen(),
 *                 json_anhaengen() im printf-Stil, json_text() fuer Zeichenketten.
 * Zeitverhalten:  linear in der Textlaenge; der Gesamtzustand (rund 2 KB) braucht
 *                 unter 1 ms [erwartet, nicht gemessen].
 * Quellen:        Escaping nach RFC 8259, Abschnitt 7 (Anfuehrungszeichen,
 *                 Backslash, Steuerzeichen unter 0x20).
 * Hostfaehig:     ja, kein Arduino.h.
 */
#pragma once

#include <cstdarg>
#include <cstddef>

struct JsonPuffer {
    char  *daten;
    size_t groesse;
    size_t laenge;
    bool   voll;
};

void json_beginnen(JsonPuffer &json);

void json_anhaengen(JsonPuffer &json, const char *format, ...) __attribute__((format(printf, 2, 3)));
void json_anhaengen_v(JsonPuffer &json, const char *format, va_list argumente)
    __attribute__((format(printf, 2, 0)));

/* Zeichenkette als JSON-String. Die SSID stammt aus zugang.h und darf
 * Anfuehrungszeichen, Backslash oder Steuerzeichen enthalten. */
void json_text(JsonPuffer &json, const char *text);

const char *json_wahr(bool wert);
