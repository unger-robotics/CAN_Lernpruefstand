/* JSON-Schreiber -- Schnittstelle: json.h. */
#include "json.h"

#include <cstdio>

void json_beginnen(JsonPuffer &json)
{
    json.laenge = 0;
    json.voll   = json.groesse == 0;
    if (!json.voll) {
        json.daten[0] = '\0';
    }
}

void json_anhaengen_v(JsonPuffer &json, const char *format, va_list argumente)
{
    if (json.voll) {
        return;
    }
    const size_t frei = json.groesse - json.laenge;
    const int    n    = vsnprintf(json.daten + json.laenge, frei, format, argumente);
    if (n < 0 || static_cast<size_t>(n) >= frei) {
        json.voll = true;
        return;
    }
    json.laenge += static_cast<size_t>(n);
}

void json_anhaengen(JsonPuffer &json, const char *format, ...)
{
    va_list argumente;
    va_start(argumente, format);
    json_anhaengen_v(json, format, argumente);
    va_end(argumente);
}

void json_text(JsonPuffer &json, const char *text)
{
    json_anhaengen(json, "\"");
    for (const char *c = text; *c != '\0'; ++c) {
        const unsigned char z = static_cast<unsigned char>(*c);
        if (z == '"' || z == '\\') {
            json_anhaengen(json, "\\%c", z);
        } else if (z < 0x20) {
            json_anhaengen(json, "\\u%04x", static_cast<unsigned>(z));
        } else {
            json_anhaengen(json, "%c", z);
        }
    }
    json_anhaengen(json, "\"");
}

const char *json_wahr(bool wert)
{
    return wert ? "true" : "false";
}
