#pragma once
#include <stdint.h>
/* Raw physical bits and right-stick synthetic direction bits. Output preserves
 * existing GLFW mouse, movement and shortcut bit meanings. */
#define D33_L 0x100u
#define D33_R 0x200u
#define D33_UP 0x10u
#define D33_RIGHT 0x20u
#define D33_DOWN 0x40u
#define D33_LEFT 0x80u
#define D33_ST_UP (1u<<16)
#define D33_ST_RIGHT (1u<<17)
#define D33_ST_DOWN (1u<<18)
#define D33_ST_LEFT (1u<<19)
#define D33_ST_MASK (15u<<16)
#define D33_ZOOM_UP (1u<<28)
#define D33_ZOOM_DOWN (1u<<29)
#define D33_DIAG_NW 0x2u
#define D33_DIAG_NE 0x4u
#define D33_DIAG_SW 0x400u
#define D33_DIAG_SE 0x800u
#define D33_QLOAD (1u<<27)
#define D33_NEXT_BAR (1u<<25)
#define D33_HOLD_US 350000u
#define D33_REPEAT_US 120000u
typedef struct {
 uint32_t prev, chord, blocked, out;
 uint32_t down_time[2], repeat_time[2];
 uint8_t l_used,r_used,scrolling[2],pending[2];
} D33NewButtons;
/* Eight sectors for movement, one latched cardinal direction for L shortcuts.
 * Keep original 48/32 engage/release deadzone. Angular hysteresis prevents
 * chatter near cardinal/diagonal boundaries; no game movement logic changes. */
typedef struct { uint32_t direction; uint8_t last_l, wait_center; } D33Stick;
static inline uint32_t d33_stick_direction(uint32_t old,int x,int y){
 int dx=x-128,dy=y-128,ax=dx<0?-dx:dx,ay=dy<0?-dy:dy;
 int hi=ax>ay?ax:ay,lo=ax>ay?ay:ax;
 if(hi<=(old?32:48))return 0;
 uint32_t horizontal=dx>0?D33_ST_RIGHT:D33_ST_LEFT;
 uint32_t vertical=dy>0?D33_ST_DOWN:D33_ST_UP;
 uint32_t both=horizontal|vertical;
 int threshold=(old==both)?37:46;
 if(lo*100>=hi*threshold)return both;
 return ax>ay?horizontal:vertical;
}
static inline uint32_t d33_stick_sample(D33Stick *s,uint32_t buttons,int x,int y){
 int dx=x-128,dy=y-128,ax=dx<0?-dx:dx,ay=dy<0?-dy:dy;
 int l=!!(buttons&D33_L);
 uint32_t old=s->direction;
 /* A held stick must return to center before changing between walking
  * and shortcut mode. Keep existing raw bits so chord/block state cannot leak. */
 if(ax<=(old?32:48)&&ay<=(old?32:48)){
   s->direction=0;s->last_l=l;s->wait_center=0;return 0;
 }
 if(old && l!=s->last_l)s->wait_center=1;
 s->last_l=l;
 if(s->wait_center)return old;
 if(l){
   if(old)return old; /* one panel per excursion, even at diagonal angles */
   s->direction=ax>ay?(dx>0?D33_ST_RIGHT:D33_ST_LEFT):(dy>0?D33_ST_DOWN:D33_ST_UP);
 }else s->direction=d33_stick_direction(old,x,y);
 s->last_l=l;return s->direction;
}
static inline uint32_t d33_new_step(D33NewButtons *s,uint32_t raw,uint32_t now){
 const uint32_t mapped=0x4000u|0x8u|1u|0xf0u|D33_ST_MASK;
 const uint32_t inputs[]={D33_DOWN,D33_RIGHT,D33_LEFT,D33_UP,D33_ST_UP,D33_ST_RIGHT,D33_ST_DOWN,D33_ST_LEFT,0x4000u,8u,1u};
 const uint32_t outputs[]={1u<<16,1u<<17,1u<<18,1u<<19,1u<<20,1u<<21,1u<<22,1u<<23,1u<<24,1u<<26,D33_QLOAD};
 uint32_t rise=raw&~s->prev,fall=s->prev&~raw;
 uint32_t out=raw&(0x8000u|0x2000u|0x1000u|0x4000u|8u);
 s->chord&=raw;s->blocked&=raw;
 if(rise&D33_L){s->l_used=0;s->blocked|=raw&s->prev&mapped;}
 if(rise&D33_R)s->r_used=0;
 if((raw&(D33_L|D33_R))==(D33_L|D33_R)){s->l_used=s->r_used=1;}
 if(raw&D33_L){
   if(raw&mapped)s->l_used=1;
   s->chord|=rise&mapped&~s->blocked;
 }
 uint32_t suppress=s->chord|s->blocked|((raw&D33_L)?mapped:0);
 out&=~suppress;
 for(unsigned i=0;i<11;i++)if(s->chord&inputs[i])out|=outputs[i];
 if(!(suppress&D33_ST_UP)&&(raw&D33_ST_UP))out|=D33_UP;
 if(!(suppress&D33_ST_RIGHT)&&(raw&D33_ST_RIGHT))out|=D33_RIGHT;
 if(!(suppress&D33_ST_DOWN)&&(raw&D33_ST_DOWN))out|=D33_DOWN;
 if(!(suppress&D33_ST_LEFT)&&(raw&D33_ST_LEFT))out|=D33_LEFT;
 switch(out&0xf0u){
 case D33_UP|D33_LEFT: out=(out&~0xf0u)|D33_DIAG_NW;break;
 case D33_UP|D33_RIGHT:out=(out&~0xf0u)|D33_DIAG_NE;break;
 case D33_DOWN|D33_LEFT:out=(out&~0xf0u)|D33_DIAG_SW;break;
 case D33_DOWN|D33_RIGHT:out=(out&~0xf0u)|D33_DIAG_SE;break;
 }
 if((fall&D33_L)&&!s->l_used)out|=1u;
 if((fall&D33_R)&&!s->r_used)out|=D33_NEXT_BAR;
 const uint32_t dirs[]={D33_UP,D33_DOWN},zoom[]={D33_ZOOM_UP,D33_ZOOM_DOWN},wheel[]={D33_R,D33_L};
 for(unsigned i=0;i<2;i++){
   uint32_t b=dirs[i];
   if(rise&b){s->pending[i]=!(suppress&b);s->scrolling[i]=0;s->down_time[i]=now;}
   if(suppress&b){s->pending[i]=0;s->scrolling[i]=0;}
   if((raw&b)&&s->pending[i]){
     if(!s->scrolling[i]&&(uint32_t)(now-s->down_time[i])>=D33_HOLD_US){
       s->scrolling[i]=1;s->repeat_time[i]=now-D33_REPEAT_US;
     }
     if(s->scrolling[i]&&(uint32_t)(now-s->repeat_time[i])>=D33_REPEAT_US&&!(s->out&wheel[i])){
       out|=wheel[i];s->repeat_time[i]=now;
     }
   }
   if(fall&b){
     if(s->pending[i]&&!s->scrolling[i]&&(uint32_t)(now-s->down_time[i])<D33_HOLD_US)out|=zoom[i];
     s->pending[i]=s->scrolling[i]=0;
   }
 }
 s->prev=raw;s->out=out;return out;
}
