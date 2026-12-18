/* Flut-Test f -- Schnittstelle und Automat: flut.h. */
#include "flut.h"

#include "../can/betrieb.h"
#include "../can/zyklus.h"
#include "zustand.h"

namespace {

LogSatz satz(LogTyp typ, uint32_t t_ms, uint32_t a, uint32_t b, uint32_t c, uint32_t d)
{
    LogSatz s;
    s.typ  = typ;
    s.t_ms = t_ms;
    s.a    = a;
    s.b    = b;
    s.c    = c;
    s.d    = d;
    return s;
}

} // namespace

void flut_starten(Zustand &z, uint32_t jetzt_ms)
{
    FlutStand     &f  = z.can.flut;
    const uint32_t nr = f.nr;
    f                 = FlutStand{};
    f.nr              = nr;
    f.laeuft          = true;
    f.start_ms        = jetzt_ms;
    f.basis_empfangen = z.kreuz.partner.alive_empfangen;
    f.basis_verpasst  = z.kreuz.partner.verpasst;
    f.basis_ueberlauf = z.can.rx_ueberlauf;
    f.basis_stau      = z.can.rx_stau;
    f.basis_verfehlt  = z.lauf.tick_verfehlt;
    f.schleife        = betrieb_schleife(z.can.wechsel.modus);
    ++z.aenderung_nr;
}

void flut_beenden(FlutStand &f, uint32_t jetzt_ms)
{
    f.laeuft   = false;
    f.nachlauf = true;
    f.ende_ms  = jetzt_ms;
}

uint32_t flut_offen(const FlutStand &f, uint32_t frei, uint32_t jetzt_ms)
{
    if (!f.laeuft) {
        return 0;
    }
    const uint32_t soll = flut_soll(f.start_ms, jetzt_ms);
    const uint32_t rest = soll > f.gesendet ? soll - f.gesendet : 0U;
    return rest < frei ? rest : frei;
}

void flut_diagnose(FlutStand &f, uint32_t trec)
{
    if (!f.laeuft) {
        return;
    }
    const Fehlerzaehler fz = betrieb_trec(trec);
    if (fz.tec > f.tec_max) {
        f.tec_max = fz.tec;
    }
    f.bus_off = f.bus_off || fz.bus_off;
}

bool flut_tick(Zustand &z, uint32_t jetzt_ms, LogSatz *saetze)
{
    FlutStand &f = z.can.flut;
    if (f.laeuft) {
        if (jetzt_ms - f.start_ms >= FLUT_DAUER_MS) {
            flut_beenden(f, jetzt_ms);
        }
        return false;
    }
    if (!f.nachlauf || jetzt_ms - f.ende_ms < FLUT_NACHLAUF_MS) {
        return false;
    }
    const Partner &p = z.kreuz.partner;
    f.nachlauf       = false;
    if (f.schleife) {
        f.empfangen = p.alive_empfangen - f.basis_empfangen;
        f.luecken   = p.verpasst - f.basis_verpasst;
    }
    ++f.nr;
    /* ausser der Schleife: empfangen und Luecken zaehlt der Partner (UINT32_MAX) */
    saetze[0] = satz(LogTyp::flut_ende1, jetzt_ms, f.gesendet, f.schleife ? f.empfangen : UINT32_MAX,
                     f.schleife ? f.luecken : UINT32_MAX, z.can.rx_ueberlauf - f.basis_ueberlauf);
    saetze[1] = satz(LogTyp::flut_ende2, jetzt_ms, f.tx_voll, z.can.rx_stau - f.basis_stau,
                     z.lauf.tick_verfehlt - f.basis_verfehlt, f.tec_max | (f.bus_off ? 0x100U : 0U));
    ++z.aenderung_nr;
    return true;
}

FlutSicht flut_sicht(const Zustand &z)
{
    const FlutStand &f = z.can.flut;
    const Partner   &p = z.kreuz.partner;
    FlutSicht        s;
    const bool       gab_es = f.laeuft || f.nachlauf || f.nr > 0;
    s.zaehlt_hier           = gab_es ? f.schleife : betrieb_schleife(z.can.wechsel.modus);
    if (!s.zaehlt_hier) {
        return s;
    }
    if (f.laeuft || f.nachlauf) {
        s.empfangen = p.alive_empfangen - f.basis_empfangen;
        s.luecken   = p.verpasst - f.basis_verpasst;
    } else {
        s.empfangen = f.empfangen;
        s.luecken   = f.luecken;
    }
    return s;
}

/* ---- Empfaenger (docs/entwurf/stufe-2b.md, 5.2) ------------------------------------------ */

namespace {

/* schon_gezaehlt: der Rahmen, mit dem die Flut beginnt, ist schon in alive_empfangen. Die
 * letzte Bilanz bleibt stehen -- beim Neustart des Partners wird sie im selben Tick gemeldet. */
void partner_beginnen(Zustand &z, uint32_t jetzt_ms, bool ab_anfang, uint32_t schon_gezaehlt)
{
    FlutPartner   &e  = z.can.flut_partner;
    const Partner &p  = z.kreuz.partner;
    e.laeuft          = true;
    e.ab_anfang       = ab_anfang;
    e.start_ms        = jetzt_ms;
    e.basis_empfangen = p.alive_empfangen - schon_gezaehlt;
    e.basis_verpasst  = p.verpasst;
    e.basis_ueberlauf = z.can.rx_ueberlauf;
    e.basis_stau      = z.can.rx_stau;
    e.basis_verfehlt  = z.lauf.tick_verfehlt;
}

/* ohne: Rahmen, die schon zaehlten, aber nicht mehr zur Flut gehoeren -- der erste ohne Flag. */
void partner_abschliessen(Zustand &z, FlutEnde grund, uint32_t jetzt_ms, uint32_t ohne)
{
    FlutPartner &e = z.can.flut_partner;
    FlutBilanz   b = flut_partner_stand(z, jetzt_ms);
    b.empfangen -= ohne;
    b.ende   = grund;
    e.letzte = b;
    e.laeuft = false;
    ++e.nr;
}

} // namespace

PartnerEreignis flut_partner_heartbeat(Zustand &z, const SigHeartbeat &hb, uint32_t jetzt_ms, uint8_t &meldung)
{
    meldung = 0;
    if (betrieb_schleife(z.can.wechsel.modus)) {
        return kreuz_heartbeat(z.kreuz, hb, jetzt_ms); /* dort rechnet der Sender selbst ab */
    }
    const FlutPartner &e         = z.can.flut_partner;
    const Partner     &p         = z.kreuz.partner;
    const bool         lief      = e.laeuft;
    const uint32_t     neustarts = p.neustarts;
    if (!lief && hb.flut) {
        partner_beginnen(z, jetzt_ms, p.lage == PartnerLage::lebt, 0); /* Basis vor diesem Rahmen */
        meldung |= FLUT_MELDUNG_BEGINN;
    }
    const PartnerEreignis ereignis = kreuz_heartbeat(z.kreuz, hb, jetzt_ms);
    const bool            neustart = p.neustarts != neustarts;
    if (!lief && hb.flut && neustart) {
        z.can.flut_partner.ab_anfang = false;
    }
    if (lief && (!hb.flut || neustart)) {
        partner_abschliessen(z, neustart ? FlutEnde::neustart : FlutEnde::vollstaendig, jetzt_ms, 1);
        meldung |= FLUT_MELDUNG_ENDE;
        if (hb.flut) {
            partner_beginnen(z, jetzt_ms, false, 1);
            meldung |= FLUT_MELDUNG_BEGINN;
        }
    }
    if (meldung != 0) {
        ++z.aenderung_nr;
    }
    return ereignis;
}

bool flut_partner_abbrechen(Zustand &z, FlutEnde grund, uint32_t jetzt_ms)
{
    if (!z.can.flut_partner.laeuft) {
        return false;
    }
    partner_abschliessen(z, grund, jetzt_ms, 0);
    ++z.aenderung_nr;
    return true;
}

uint32_t flut_partner_saetze(const Zustand &z, uint8_t meldung, uint32_t jetzt_ms, LogSatz *saetze)
{
    const FlutPartner &e = z.can.flut_partner;
    const FlutBilanz  &b = e.letzte;
    uint32_t           n = 0;
    if ((meldung & FLUT_MELDUNG_ENDE) != 0) {
        saetze[n++] = satz(LogTyp::flut_partner1, jetzt_ms, b.empfangen, b.luecken, b.rx_ueberlauf, b.dauer_ms);
        saetze[n++] = satz(LogTyp::flut_partner2, jetzt_ms, b.rx_stau, b.verfehlt, e.nr,
                           static_cast<uint32_t>(b.ende) | (b.ab_anfang ? 0x100U : 0U));
    }
    if ((meldung & FLUT_MELDUNG_BEGINN) != 0) {
        saetze[n++] = satz(LogTyp::flut_partner_beginn, jetzt_ms, z.kreuz.partner.heartbeat.alive,
                           e.ab_anfang ? 1U : 0U, 0, 0);
    }
    return n;
}

FlutBilanz flut_partner_stand(const Zustand &z, uint32_t jetzt_ms)
{
    const FlutPartner &e = z.can.flut_partner;
    if (!e.laeuft) {
        return e.letzte;
    }
    const Partner &p = z.kreuz.partner;
    FlutBilanz     b;
    b.empfangen    = p.alive_empfangen - e.basis_empfangen;
    b.luecken      = p.verpasst - e.basis_verpasst;
    b.rx_ueberlauf = z.can.rx_ueberlauf - e.basis_ueberlauf;
    b.rx_stau      = z.can.rx_stau - e.basis_stau;
    b.verfehlt     = z.lauf.tick_verfehlt - e.basis_verfehlt;
    b.dauer_ms     = jetzt_ms - e.start_ms;
    b.ab_anfang    = e.ab_anfang;
    return b;
}

const char *flut_ende_name(FlutEnde ende)
{
    switch (ende) {
    case FlutEnde::vollstaendig: return "vollstaendig";
    case FlutEnde::abwesend:     return "abwesend";
    case FlutEnde::neustart:     return "neustart";
    case FlutEnde::moduswechsel: return "moduswechsel";
    }
    return "?";
}

const char *flut_ende_text(FlutEnde ende)
{
    switch (ende) {
    case FlutEnde::vollstaendig: return "vollstaendig";
    case FlutEnde::abwesend:     return "abgebrochen: Partner abwesend";
    case FlutEnde::neustart:     return "abgebrochen: Neustart des Partners";
    case FlutEnde::moduswechsel: return "abgebrochen: Moduswechsel";
    }
    return "?";
}
