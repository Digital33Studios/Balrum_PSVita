#pragma once
#include <stdint.h>
/* Keep physical button values separate from virtual keyboard actions. */
typedef struct { uint32_t previous, latched; int used; } D33Buttons;
static inline uint32_t d33_buttons_step(D33Buttons *s,uint32_t raw){
 static const uint32_t physical[]={0x4000,0x2000,0x8000,0x1000,0x10,0x20,0x40,0x80,0x100,0x200,0x8};
 const uint32_t chords=0xf3f8u; /* face, directions, shoulders, Start */
 raw &= chords|1u;
 uint32_t rising=raw&~s->previous;
 s->latched &= raw;
 if(rising&1u)s->used=(raw&chords)!=0;
 if(raw&1u){
  s->latched |= rising&chords;
  if(s->latched || (raw&chords))s->used=1;
 }
 uint32_t result=raw&~(s->latched|1u);
 for(unsigned i=0;i<sizeof(physical)/sizeof(physical[0]);++i)
  if(s->latched&physical[i])result|=1u<<(16+i);
 /* A solo Select tap is Tab. Chords never leak a Tab or a mouse click. */
 if(!(raw&1u)&&(s->previous&1u)&&!s->used)result|=1u;
 s->previous=raw;
 return result;
}
