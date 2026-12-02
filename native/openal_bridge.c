#include "openal_bridge.h"
#include <AL/al.h>
#include <AL/alc.h>
#include <stdint.h>
#ifdef D33_RC_DIAG
static D33AudioDiag diag;
static ALuint tracked[512];
static void track(ALuint id){if(!id)return;for(int i=0;i<512;i++)if(!tracked[i]){tracked[i]=id;diag.generated++;return;}diag.overflow++;}
static void untrack(ALuint id){for(int i=0;i<512;i++)if(tracked[i]==id){tracked[i]=0;diag.deleted++;return;}}
void d33_audio_diag(D33AudioDiag *out){
 *out=diag;out->live=out->playing=out->paused=0;
 if(!alcGetCurrentContext())return;
 for(int i=0;i<512;i++)if(tracked[i]&&alIsSource(tracked[i])){
  ALint state=0;alGetSourcei(tracked[i],AL_SOURCE_STATE,&state);
  out->live++;out->playing+=(state==AL_PLAYING);out->paused+=(state==AL_PAUSED);
 }
}
#define DIAG_COUNT(x) (++diag.x)
#else
#define DIAG_COUNT(x) ((void)0)
#define track(id) ((void)0)
#define untrack(id) ((void)0)
#endif
void d33_alDeleteBuffers(int32_t a0){ALuint id=a0;alDeleteBuffers(1,&id);}
void d33_alDeleteSources(int32_t a0){ALuint id=a0;alDeleteSources(1,&id);untrack(id);}
int32_t d33_alGetError(void){int32_t e=alGetError();if(e!=AL_NO_ERROR)DIAG_COUNT(errors);return e;}
void d33_alSourcePause(int32_t a0){alSourcePause(a0);DIAG_COUNT(pauses);}
void d33_alSourcePlay(int32_t a0){alSourcePlay(a0);DIAG_COUNT(plays);}
void d33_alSourceStop(int32_t a0){alSourceStop(a0);DIAG_COUNT(stops);}
void d33_alSourcef(int32_t a0,int32_t a1,float a2){alSourcef(a0,a1,a2);}
void d33_alSourcei(int32_t a0,int32_t a1,int32_t a2){alSourcei(a0,a1,a2);}
int32_t d33_al_gen_buffers(void){ALuint b=0;alGenBuffers(1,&b);return b;}
int32_t d33_al_gen_sources(void){ALuint b=0;alGenSources(1,&b);track(b);return b;}
int32_t d33_al_get_source_i(int32_t source,int32_t param){ALint result=0;alGetSourcei(source,param,&result);return result;}
void *d33_al_get_string(int32_t p){return (void*)alGetString(p);}
void d33_al_buffer(int32_t id,int32_t format,void *data,int32_t count,int32_t freq){alBufferData(id,format,data,count,freq);DIAG_COUNT(uploads);}
void d33_al_listener(int32_t param,void *data){alListenerfv(param,data);}
void d33_al_source_fv(int32_t source,int32_t param,void *data){alSourcefv(source,param,data);}
void d33_al_queue(int32_t source,int32_t n,void *ids){alSourceQueueBuffers(source,n,ids);DIAG_COUNT(queues);}
void d33_al_unqueue(int32_t source,int32_t n,void *ids){alSourceUnqueueBuffers(source,n,ids);DIAG_COUNT(unqueues);}
static ALCdevice *dev(int64_t h){return (ALCdevice*)(uintptr_t)h;}
static ALCcontext *ctx(int64_t h){return (ALCcontext*)(uintptr_t)h;}
int64_t d33_alc_open(void *name){return (int64_t)(uintptr_t)alcOpenDevice(name);}
int32_t d33_alc_close(int64_t device){return alcCloseDevice(dev(device));}
int64_t d33_alc_context(int64_t device,void *attr){return (int64_t)(uintptr_t)alcCreateContext(dev(device),attr);}
void d33_alc_destroy(int64_t context){alcDestroyContext(ctx(context));}
int32_t d33_alc_current(int64_t context){return alcMakeContextCurrent(ctx(context));}
int32_t d33_alc_error(int64_t device){return alcGetError(dev(device));}
int32_t d33_alc_integer(int64_t device,int32_t param){ALCint result=0;alcGetIntegerv(dev(device),param,1,&result);return result;}
void *d33_alc_string(int64_t device,int32_t param){return (void*)alcGetString(dev(device),param);}
int32_t d33_alc_extension(int64_t device,void *name){return alcIsExtensionPresent(dev(device),name);}
