/* T-L05 -- JSON-Schreiber (net/json), auf dem Host.
 *
 * Ueberlauf setzt voll und haelt jede weitere Ausgabe an; der Aufrufer
 * antwortet dann mit 500 statt mit abgeschnittenem JSON. Zeichenketten werden
 * nach RFC 8259 maskiert -- die SSID aus zugang.h darf alles enthalten.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/net/json.h"

void setUp() {}
void tearDown() {}

namespace {

void test_anhaengen(void)
{
    char       daten[64];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    json_beginnen(json);
    json_anhaengen(json, "{\"v\":%d,\"ok\":%s}", 2, json_wahr(true));
    TEST_ASSERT_FALSE(json.voll);
    TEST_ASSERT_EQUAL_STRING("{\"v\":2,\"ok\":true}", json.daten);
    TEST_ASSERT_EQUAL_UINT32(17, json.laenge);
    TEST_ASSERT_EQUAL_STRING("false", json_wahr(false));
}

/* 8 Byte fassen 7 Zeichen und die Null. */
void test_ueberlauf(void)
{
    char       daten[8];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    json_beginnen(json);
    json_anhaengen(json, "%s", "1234567");
    TEST_ASSERT_FALSE(json.voll);
    TEST_ASSERT_EQUAL_UINT32(7, json.laenge);

    json_anhaengen(json, "x");
    TEST_ASSERT_TRUE(json.voll);
    TEST_ASSERT_EQUAL_UINT32(7, json.laenge);

    json_anhaengen(json, ""); /* bleibt voll, auch wenn es passte */
    TEST_ASSERT_TRUE(json.voll);

    json_beginnen(json);
    TEST_ASSERT_FALSE(json.voll);
    TEST_ASSERT_EQUAL_UINT32(0, json.laenge);
    json_anhaengen(json, "%s", "12345678");
    TEST_ASSERT_TRUE(json.voll);
}

void test_ohne_puffer(void)
{
    JsonPuffer json = {nullptr, 0, 0, false};
    json_beginnen(json);
    TEST_ASSERT_TRUE(json.voll);
    json_anhaengen(json, "x");
    json_text(json, "y");
    TEST_ASSERT_EQUAL_UINT32(0, json.laenge);
}

void test_maskieren(void)
{
    char       daten[64];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    json_beginnen(json);
    json_text(json, "a\"b\\c\n\x1f" "d");
    TEST_ASSERT_FALSE(json.voll);
    TEST_ASSERT_EQUAL_STRING("\"a\\\"b\\\\c\\u000a\\u001fd\"", json.daten);

    json_beginnen(json);
    json_text(json, "Heimnetz \xc3\xa4"); /* UTF-8 bleibt unveraendert */
    TEST_ASSERT_EQUAL_STRING("\"Heimnetz \xc3\xa4\"", json.daten);
}

/* Im Text laeuft der Puffer mitten in der Maskierung ueber. */
void test_maskieren_ueberlauf(void)
{
    char       daten[6];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    json_beginnen(json);
    json_text(json, "\n");
    TEST_ASSERT_TRUE(json.voll);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_anhaengen);
    RUN_TEST(test_ueberlauf);
    RUN_TEST(test_ohne_puffer);
    RUN_TEST(test_maskieren);
    RUN_TEST(test_maskieren_ueberlauf);
    return UNITY_END();
}
