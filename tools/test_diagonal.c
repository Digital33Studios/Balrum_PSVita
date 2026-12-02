#include <assert.h>
#include <stdio.h>
#include "vita_buttons_v2.h"
#define CHECK(raw,t,want) assert(d33_new_step(&s,raw,t)==(want))
int main(void){
 D33NewButtons s={0};
 const uint32_t in[]={D33_DOWN,D33_RIGHT,D33_LEFT,D33_UP,D33_ST_UP,D33_ST_RIGHT,D33_ST_DOWN,D33_ST_LEFT,0x4000,8,1};
 const uint32_t out[]={1u<<16,1u<<17,1u<<18,1u<<19,1u<<20,1u<<21,1u<<22,1u<<23,1u<<24,1u<<26,1u<<27};
 for(int i=0;i<11;i++){
  s=(D33NewButtons){0}; CHECK(D33_L,0,0);CHECK(D33_L|in[i],1000,out[i]);CHECK(in[i],2000,out[i]);CHECK(0,3000,0);
  s=(D33NewButtons){0}; CHECK(D33_L|in[i],0,out[i]);CHECK(D33_L,1000,0);CHECK(0,2000,0);
 }
 s=(D33NewButtons){0};
 CHECK(D33_L,0,0);CHECK(0,10000,1);CHECK(0,20000,0);
 CHECK(D33_R,30000,0);CHECK(0,40000,D33_NEXT_BAR);CHECK(0,50000,0);
 CHECK(D33_L|D33_R,60000,0);CHECK(D33_L,70000,0);CHECK(0,80000,0);
 CHECK(D33_R,90000,0);CHECK(D33_R|D33_L,100000,0);CHECK(D33_R,110000,0);CHECK(0,120000,0);
 CHECK(D33_UP,200000,0);CHECK(0,300000,D33_ZOOM_UP);CHECK(0,310000,0);
 CHECK(D33_DOWN,400000,0);CHECK(0,500000,D33_ZOOM_DOWN);CHECK(0,510000,0);
 CHECK(D33_UP,600000,0);CHECK(D33_UP,949999,0);CHECK(D33_UP,950000,D33_R);CHECK(D33_UP,960000,0);CHECK(D33_UP,1070000,D33_R);CHECK(0,1080000,0);
 CHECK(D33_DOWN,1200000,0);CHECK(D33_DOWN,1550000,D33_L);CHECK(D33_DOWN,1560000,0);CHECK(0,1600000,0);
 CHECK(D33_ST_UP,1700000,D33_UP);CHECK(D33_ST_RIGHT,1710000,D33_RIGHT);CHECK(D33_ST_DOWN,1720000,D33_DOWN);CHECK(D33_ST_LEFT,1730000,D33_LEFT);CHECK(0,1740000,0);
 CHECK(0x4000,1750000,0x4000);CHECK(0,1760000,0);CHECK(0x2000,1770000,0x2000);CHECK(0,1780000,0);CHECK(0x8000,1790000,0x8000);CHECK(0,1800000,0);CHECK(0x1000,1810000,0x1000);CHECK(0,1820000,0);CHECK(8,1830000,8);CHECK(0,1840000,0);
 CHECK(D33_ST_UP,1900000,D33_UP);CHECK(D33_L|D33_ST_UP,1910000,0);CHECK(D33_ST_UP,1920000,0);CHECK(0,1930000,0);
 CHECK(D33_DOWN,2000000,0);CHECK(D33_L|D33_DOWN,2010000,0);CHECK(D33_DOWN,2020000,0);CHECK(0,2030000,0);
 assert(d33_stick_direction(0,128,128)==0);assert(d33_stick_direction(0,128,90)==0);
 assert(d33_stick_direction(0,128,20)==D33_ST_UP);assert(d33_stick_direction(D33_ST_UP,128,90)==D33_ST_UP);assert(d33_stick_direction(D33_ST_UP,128,101)==0);
 assert(d33_stick_direction(0,250,128)==D33_ST_RIGHT);assert(d33_stick_direction(0,128,250)==D33_ST_DOWN);assert(d33_stick_direction(0,0,128)==D33_ST_LEFT);
 puts("PASS: 11 modifier chords both release orders, shoulders, zoom taps, held scrolling, right stick deadzone, movement and click suppression.");

 D33Stick stick={0};
 const int coords[][2]={{128,0},{250,0},{250,128},{250,250},{128,250},{0,250},{0,128},{0,0}};
 const uint32_t rawdirs[]={D33_ST_UP,D33_ST_UP|D33_ST_RIGHT,D33_ST_RIGHT,D33_ST_RIGHT|D33_ST_DOWN,D33_ST_DOWN,D33_ST_DOWN|D33_ST_LEFT,D33_ST_LEFT,D33_ST_LEFT|D33_ST_UP};
 const uint32_t move[]={D33_UP,D33_DIAG_NE,D33_RIGHT,D33_DIAG_SE,D33_DOWN,D33_DIAG_SW,D33_LEFT,D33_DIAG_NW};
 for(int i=0;i<8;i++){
  stick=(D33Stick){0};s=(D33NewButtons){0};
  uint32_t m=d33_stick_sample(&stick,0,coords[i][0],coords[i][1]);
  assert(m==rawdirs[i]);CHECK(m,0,move[i]);CHECK(d33_stick_sample(&stick,0,128,128),1000,0);
 }
 /* L first: diagonal stick chooses a single panel, rolling does not open another. */
 stick=(D33Stick){0};s=(D33NewButtons){0};
 CHECK(D33_L|d33_stick_sample(&stick,D33_L,128,128),0,0);
 CHECK(D33_L|d33_stick_sample(&stick,D33_L,250,20),1000,1u<<21);
 CHECK(D33_L|d33_stick_sample(&stick,D33_L,128,0),2000,1u<<21);
 CHECK(d33_stick_sample(&stick,0,250,0),3000,1u<<21);
 CHECK(d33_stick_sample(&stick,0,128,128),4000,0);
 CHECK(d33_stick_sample(&stick,0,250,0),5000,D33_DIAG_NE);
 CHECK(d33_stick_sample(&stick,0,128,128),6000,0);
 /* L pressed during walking: block both old bits, no menu, no walking until neutral. */
 stick=(D33Stick){0};s=(D33NewButtons){0};
 CHECK(d33_stick_sample(&stick,0,250,0),0,D33_DIAG_NE);
 CHECK(D33_L|d33_stick_sample(&stick,D33_L,0,250),1000,0);
 CHECK(d33_stick_sample(&stick,0,0,250),2000,0);
 CHECK(d33_stick_sample(&stick,0,128,128),3000,0);
 CHECK(d33_stick_sample(&stick,0,0,250),4000,D33_DIAG_SW);
 assert(d33_stick_direction(0,228,88)==D33_ST_RIGHT);
 assert(d33_stick_direction(D33_ST_RIGHT|D33_ST_UP,228,88)==(D33_ST_RIGHT|D33_ST_UP));
 assert(d33_stick_direction(D33_ST_RIGHT|D33_ST_UP,228,92)==D33_ST_RIGHT);
 puts("PASS: eight movement sectors, angular hysteresis, L shortcut latch and modifier transitions");
 return 0;
}
