#pragma once
#include <stdint.h>
#ifdef D33_RC_DIAG
typedef struct {uint32_t generated,deleted,plays,pauses,stops,uploads,queues,unqueues,errors,live,playing,paused,overflow;} D33AudioDiag;
void d33_audio_diag(D33AudioDiag *out);
#endif
void d33_alDeleteBuffers(int32_t a0);
void d33_alDeleteSources(int32_t a0);
int32_t d33_alGetError(void);
void d33_alSourcePause(int32_t a0);
void d33_alSourcePlay(int32_t a0);
void d33_alSourceStop(int32_t a0);
void d33_alSourcef(int32_t a0,int32_t a1,float a2);
void d33_alSourcei(int32_t a0,int32_t a1,int32_t a2);
int32_t d33_al_gen_buffers(void);
int32_t d33_al_gen_sources(void);
int32_t d33_al_get_source_i(int32_t source,int32_t param);
void *d33_al_get_string(int32_t param);
void d33_al_buffer(int32_t id,int32_t format,void *data,int32_t count,int32_t freq);
void d33_al_listener(int32_t param,void *data);
void d33_al_source_fv(int32_t source,int32_t param,void *data);
void d33_al_queue(int32_t source,int32_t n,void *ids);
void d33_al_unqueue(int32_t source,int32_t n,void *ids);
int64_t d33_alc_open(void *name);
int32_t d33_alc_close(int64_t device);
int64_t d33_alc_context(int64_t device,void *attr);
void d33_alc_destroy(int64_t context);
int32_t d33_alc_current(int64_t context);
int32_t d33_alc_error(int64_t device);
int32_t d33_alc_integer(int64_t device,int32_t param);
void *d33_alc_string(int64_t device,int32_t param);
int32_t d33_alc_extension(int64_t device,void *name);
