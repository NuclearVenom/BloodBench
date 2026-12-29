// Thin ABI shared by all GUI clients. SDL 2.0 public C interface, Windows x86-64.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct {int x,y,w,h;} Rect;
typedef union {uint32_t type; uint64_t data[7];} Event;
extern int SDL_Init(uint32_t);
extern void *SDL_CreateWindow(const char*,int,int,int,int,uint32_t);
extern void *SDL_CreateRenderer(void*,int,uint32_t);
extern int SDL_SetRenderDrawColor(void*,uint8_t,uint8_t,uint8_t,uint8_t);
extern int SDL_RenderFillRect(void*,const Rect*);
extern void SDL_RenderPresent(void*);
extern int SDL_PushEvent(Event*);
extern int SDL_PollEvent(Event*);
extern void SDL_DestroyWindow(void*);
extern void SDL_DestroyRenderer(void*);
extern void SDL_Quit(void);
extern int SDL_RenderReadPixels(void*,const Rect*,uint32_t,void*,int);
static void *window,*renderer;
static uint32_t pixels[480*320];
static void check(int fail){if(fail){fprintf(stderr,"screen error\n");abort();}}
__declspec(dllexport) int64_t screen_ui(int64_t op,int64_t x,int64_t y,int64_t w,int64_t h,int64_t c){
    if(op==0){
        check(SDL_Init(32));
        window=SDL_CreateWindow("Bench",0,0,480,320,4);
        check(!window);
        renderer=SDL_CreateRenderer(window,-1,1);
        check(!renderer);
    } else if(op==1){
        Rect r={x,y,w,h};
        check(SDL_SetRenderDrawColor(renderer,c>>16,c>>8,c,255));
        check(SDL_RenderFillRect(renderer,&r));
    } else if(op==2){
        SDL_RenderPresent(renderer);
    } else if(op==3){
        Event e={0};e.type=0x8000;e.data[2]=x;
        check(SDL_PushEvent(&e)!=1);
        for(int j=0;j<2;j++)while(SDL_PollEvent(&e))if(e.type==0x8000)return e.data[2];
        check(1);
    } else if(op==4){
        check(SDL_RenderReadPixels(renderer,NULL,0x16362004,pixels,480*4));
        SDL_RenderPresent(renderer);
        if(getenv("CAPTURE")){
            FILE *f=fopen("capture.rgba","wb");check(!f);fwrite(pixels,4,480*320,f);fclose(f);
        }
        int64_t sum=0;
        for(int i=0;i<480*320;i++) sum+=(pixels[i]&0xffffff)*(int64_t)(i%31+1);
        SDL_DestroyRenderer(renderer);SDL_DestroyWindow(window);SDL_Quit();
        return sum;
    }
    return 0;
}
