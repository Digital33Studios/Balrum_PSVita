#pragma once
#include <stdint.h>
void d33_delay_us(int32_t us);
void d33_perf_start(void);
void d33_perf_mark(const char *phase);
void d33_perf_tick(void);
void d33_perf_present(void);
void d33_perf_overrun(void);
uint32_t d33_perf_clock(void);
void d33_perf_work(uint32_t simulation,uint32_t rendering,uint32_t presentation);

uint32_t d33_perf_detail_begin(unsigned slot);
void d33_perf_detail_end(unsigned slot,uint32_t stamp);

const char *d33_perf_current_phase(void);
void d33_perf_event(const char *label,uint32_t start);
