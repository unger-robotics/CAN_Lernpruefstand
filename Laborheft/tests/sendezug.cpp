#include "diag/sendezug.h"
#include <cassert>
#include <cstdio>
int main() {
 for (int k=1; k<=2; k++) {
  for (int j=0; j<3; j++) {
   bool fd = j!=0;
   auto f = sendezug_frame(sendezug_id(k),fd,j==1?64:8);
   for (unsigned n=0;n<f.laenge;++n) assert(f.daten[n]==0x55);
   auto b = sendezug_bits(fd,f.id,f.daten,f.laenge);
   auto t = sendezug_dauer_ns(b,1000,200);
   printf("Knoten %d, ID %x, FD %d, %u B, N=%u D=%u -> %u ns\n",k,f.id,fd,f.laenge,b.nominal,b.daten,t);
   assert(t==(j==0?111000u:j==1?139000u:48400u));
  }
 }
 auto a = sendezug_trennen({29,550},139000,{29,97},48400);
 assert(a.gueltig && a.t_daten_ps==200000 && a.t_nom_ps==1000000);
}
