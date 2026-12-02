#pragma once
#include <stdint.h>
int64_t d33_chan_open(void *path);
int32_t d33_chan_close(int64_t handle);
int32_t d33_chan_read(int64_t handle,void *dst,int32_t len);
int64_t d33_chan_position(int64_t handle);
int32_t d33_chan_seek(int64_t handle,int64_t pos);
int64_t d33_chan_size(int64_t handle);
