#pragma once
#include <stdint.h>
/* Keep original field capacity and glyph table restrictions. An unsupported
 * character rejects the complete edit rather than silently corrupting a name. */
static inline int32_t d33_text_replace(uint16_t *dst,int32_t cap,
 const uint16_t *src,int32_t length,void *const *glyphs,int32_t glyph_count){
 if(!dst||!src||!glyphs||cap<1||length<0||length>cap||glyph_count<1)return -1;
 for(int32_t i=0;i<length;i++){
  uint16_t c=src[i];
  if(c<32||c==127||c>=glyph_count||!glyphs[c]||(c>=0xd800&&c<=0xdfff))return -1;
 }
 for(int32_t i=0;i<cap;i++)dst[i]=i<length?src[i]:95;
 return length;
}
