#pragma once
#include <stdint.h>
int64_t d33_vorbis_open(void *data,int32_t length,void *meta);
int32_t d33_vorbis_read(int64_t handle,int32_t channels,void *out,int32_t shorts);
void d33_vorbis_close(int64_t handle);
