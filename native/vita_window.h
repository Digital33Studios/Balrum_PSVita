#pragma once
#include <stdint.h>
int32_t d33_window_init(void);
int32_t d33_window_context(void);
void d33_window_present(int32_t vsync);
int32_t d33_window_poll(void *output);
int32_t d33_window_map_buttons(int32_t raw);
/* Called by the original text input loop. -1=no edit, -2=modal, >=0=new length. */
int32_t d33_window_text_edit(uint32_t token,uint16_t *text,int32_t length,int32_t capacity,void *const *glyphs,int32_t glyph_count);
