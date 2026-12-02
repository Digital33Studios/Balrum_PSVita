#include "png_bridge.h"
#include <png.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct {const unsigned char *data;size_t length,pos;unsigned char *pixels;png_bytep *rows;} Reader;
static void read_cb(png_structp p,png_bytep dst,png_size_t n){
 Reader *r=png_get_io_ptr(p);
 if(n>r->length-r->pos)png_error(p,"short PNG");
 memcpy(dst,r->data+r->pos,n);r->pos+=n;
}
static void *parse(void *src,int32_t length,int32_t requested,int32_t *meta,int decode){
 if(!src||length<8||png_sig_cmp(src,0,8)||!(requested==0||requested==3||requested==4))return NULL;
 Reader *r=calloc(1,sizeof(*r));if(!r)return NULL;
 r->data=src;r->length=length;
 png_structp p=png_create_read_struct(PNG_LIBPNG_VER_STRING,NULL,NULL,NULL);
 if(!p){free(r);return NULL;}
 png_infop info=png_create_info_struct(p);
 if(!info){png_destroy_read_struct(&p,NULL,NULL);free(r);return NULL;}
 if(setjmp(png_jmpbuf(p))){free(r->pixels);free(r->rows);png_destroy_read_struct(&p,&info,NULL);free(r);return NULL;}
 png_set_read_fn(p,r,read_cb);png_read_info(p,info);
 png_uint_32 w=png_get_image_width(p,info),h=png_get_image_height(p,info);
 int type=png_get_color_type(p,info),depth=png_get_bit_depth(p,info);
 if(!w||!h||w>4096||h>4096||depth!=8||!(type==PNG_COLOR_TYPE_RGB||type==PNG_COLOR_TYPE_RGBA||type==PNG_COLOR_TYPE_PALETTE))png_error(p,"unsupported image profile");
 int channels=type==PNG_COLOR_TYPE_RGBA||png_get_valid(p,info,PNG_INFO_tRNS)?4:3;
 int output=requested?requested:channels;
 meta[0]=w;meta[1]=h;meta[2]=channels;meta[3]=output;
 if(!decode){png_destroy_read_struct(&p,&info,NULL);free(r);return (void*)1;}
 if(type==PNG_COLOR_TYPE_PALETTE)png_set_palette_to_rgb(p);
 if(png_get_valid(p,info,PNG_INFO_tRNS))png_set_tRNS_to_alpha(p);
 if(output==4&&channels==3)png_set_add_alpha(p,255,PNG_FILLER_AFTER);
 if(output==3&&channels==4)png_set_strip_alpha(p);
 png_set_interlace_handling(p);png_read_update_info(p,info);
 size_t stride=png_get_rowbytes(p,info);
 if(stride!=(size_t)w*output)png_error(p,"unexpected row stride");
 r->pixels=malloc(stride*h);r->rows=malloc(sizeof(png_bytep)*h);
 if(!r->pixels||!r->rows)png_error(p,"allocation");
 for(unsigned int y=0;y<h;y++)r->rows[y]=r->pixels+y*stride;
 png_read_image(p,r->rows);png_read_end(p,NULL);
 void *result=r->pixels;free(r->rows);png_destroy_read_struct(&p,&info,NULL);free(r);return result;
}
int32_t d33_png_info(void *src,int32_t length,void *meta){return parse(src,length,0,meta,0)!=NULL;}
void *d33_png_decode(void *src,int32_t length,int32_t requested,void *meta){return parse(src,length,requested,meta,1);}
void d33_png_free(void *p){free(p);}
int64_t d33_png_digest(void *p,int32_t n){uint64_t h=1469598103934665603ULL;unsigned char *b=p;for(int32_t i=0;i<n;i++)h=(h^b[i])*1099511628211ULL;return (int64_t)h;}
