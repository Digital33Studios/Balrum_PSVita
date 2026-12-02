#pragma once
/* The Java input bridge also has a 20-unit deadzone. Suppress larger
 * hardware center drift here, preserving the existing response outside. */
static inline int d33_cursor_filter_axis(int raw){
 int delta=raw-128;
 return delta>=-32 && delta<=32 ? 128 : raw;
}
