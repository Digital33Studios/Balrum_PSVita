#pragma once
#include <stdint.h>
int32_t d33_png_info(void *src,int32_t length,void *meta);
void *d33_png_decode(void *src,int32_t length,int32_t requested,void *meta);
void d33_png_free(void *pixels);
int64_t d33_png_digest(void *pixels,int32_t length);
