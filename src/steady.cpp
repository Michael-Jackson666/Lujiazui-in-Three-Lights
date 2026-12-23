// Motion-compensated temporal filter for a single 24 fps Cycles camera take.
// The centre frame is always present. No frame interpolation or cut crossing.
#include <png.h>
#include <vector>
#include <array>
#include <numeric>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <filesystem>
namespace fs=std::filesystem;
using std::min;using std::max;using std::clamp;using std::vector;
constexpr int W=1920,H=1080,P=W*H,STEP=12,GX=(W+STEP-1)/STEP+1,GY=(H+STEP-1)/STEP+1;
using Bytes=vector<unsigned char>;
using Plane=vector<float>;
using XY=std::array<float,2>;
struct Frame {Bytes pix;Plane low,coarse;};
inline int px(int x,int y){return clamp(y,0,H-1)*W+clamp(x,0,W-1);}
void smooth(const Plane &p,Plane &q,int r){
    Plane tmp(P);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int j=y*W+x;
        tmp[j]=(p[px(x-r,y)]+p[px(x+r,y)]+p[j]*2)*.25f;
    }
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int j=y*W+x;
        q[j]=(tmp[px(x,y-r)]+tmp[px(x,y+r)]+tmp[j]*2)*.25f;
    }
}
Frame read(const std::string &file){
    png_image png{};png.version=PNG_IMAGE_VERSION;
    if(!png_image_begin_read_from_file(&png,file.c_str()))throw std::runtime_error(file);
    if(png.width!=W || png.height!=H) throw std::runtime_error("Expected a 1080p take");
    png.format=PNG_FORMAT_RGB;
    Frame s{Bytes(3*P),Plane(P),Plane(P)};
    if(!png_image_finish_read(&png,nullptr,s.pix.data(),0,nullptr))throw std::runtime_error(png.message);
    png_image_free(&png);
    Plane y(P);
    for(int i=0;i<P;i++)y[i]=.2126f*s.pix[3*i]+.7152f*s.pix[3*i+1]+.0722f*s.pix[3*i+2];
    smooth(y,s.low,1);smooth(s.low,s.coarse,2);
    return s;
}
void save(const std::string &file,const Bytes &buf){
    png_image png{};png.version=PNG_IMAGE_VERSION;png.width=W;png.height=H;png.format=PNG_FORMAT_RGB;
    png.flags=PNG_IMAGE_FLAG_FAST;
    auto tmp=file+".incomplete";
    if(!png_image_write_to_file(&png,tmp.c_str(),0,buf.data(),0,nullptr))throw std::runtime_error(png.message);
    fs::rename(tmp,file);
}
struct Bilinear {
    int j;float a,b;
    Bilinear(float x,float y){
        x=clamp(x,0.f,W-1.001f);y=clamp(y,0.f,H-1.001f);
        int u=int(x),v=int(y);a=x-u;b=y-v;j=v*W+u;
    }
    template<class T>inline float at(const T& p,int k=0,int ch=1)const{
        int i=j*ch+k,ii=i+W*ch;
        return (p[i]*(1-a)+p[i+ch]*a)*(1-b)+(p[ii]*(1-a)+p[ii+ch]*a)*b;
    }
};
XY solve(const Frame& A,const Frame& B,const Frame& C,int cx,int cy){
    float u=0,v=0;
    for(int it=0;it<5;it++){
        bool coarse=it<3;
        auto &a=coarse?A.coarse:A.low;
        auto &b=coarse?B.coarse:B.low;
        auto &c=coarse?C.coarse:C.low;
        float xx=2,yy=2,xy=0,dx=0,dy=0;
        int step=coarse?4:2;
        for(int ty=-3;ty<=3;ty++)for(int tx=-3;tx<=3;tx++){
            int x=clamp(cx+tx*step,1,W-2),y=clamp(cy+ty*step,1,H-2),j=y*W+x;
            float ix=.5f*(b[j+1]-b[j-1]),iy=.5f*(b[j+W]-b[j-W]);
            float r=(Bilinear(x-u,y-v).at(a)-Bilinear(x+u,y+v).at(c))*.5f;
            float wt=1.f/(1.f+.0017f*r*r);
            dx+=wt*ix*r;dy+=wt*iy*r;
            xx+=wt*ix*ix;yy+=wt*iy*iy;xy+=wt*ix*iy;
        }
        float det=xx*yy-xy*xy;
        u=clamp(u+clamp((dx*yy-dy*xy)/det,-2.5f,2.5f),-7.f,7.f);
        v=clamp(v+clamp((dy*xx-dx*xy)/det,-2.5f,2.5f),-7.f,7.f);
    }
    return {u,v};
}
Bytes filter(const Frame&A,const Frame&B,const Frame&C,float strength){
    vector<XY> uv(GX*GY);
    for(int j=0;j<GY;j++)for(int i=0;i<GX;i++)uv[j*GX+i]=solve(A,B,C,i*STEP,j*STEP);
    Bytes out(P*3);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int n=y*W+x,i=x/STEP,j=y/STEP,k=j*GX+i;
        float u=float(x-i*STEP)/STEP,v=float(y-j*STEP)/STEP;
        auto velocity=[&](int axis){
            return (1-v)*(uv[k][axis]*(1-u)+uv[k+1][axis]*u)+v*(uv[k+GX][axis]*(1-u)+uv[k+GX+1][axis]*u);
        };
        float dx=velocity(0),dy=velocity(1);
        Bilinear left(x-dx,y-dy),right(x+dx,y+dy);
        float dl=left.at(A.coarse)-B.coarse[n],dr=right.at(C.coarse)-B.coarse[n];
        float f=left.at(A.low)-B.low[n],g=right.at(C.low)-B.low[n];
        float w=strength/(1.f+(dl*dl+dr*dr)/112.f+(f*f+g*g)/345.f);
        for(int ch=0;ch<3;ch++){
            float center=B.pix[3*n+ch];
            float a=left.at(A.pix,ch,3)-center,b=right.at(C.pix,ch,3)-center;
            float conf=1.f/(1.f+(a*a+b*b)/4050.f);
            out[3*n+ch]=static_cast<unsigned char>(clamp(center+(a+b)*(w*conf)+.5f,0.f,255.f));
        }
    }
    return out;
}
int main(int argc,char **argv){
    if(argc!=7){fprintf(stderr,"steady INPUT_DIR OUTPUT_DIR PREFIX FIRST LAST WEIGHT\n");return 2;}
    try{
        fs::create_directories(argv[2]);int lo=std::stoi(argv[4]),hi=std::stoi(argv[5]);
        const float w=std::stof(argv[6]);if(w<=0||w>.3334f||hi<lo+2)return 2;
        auto file=[&](int folder,int frame){
            char id[32];snprintf(id,sizeof(id),"%04d.png",frame);
            return (fs::path(argv[folder])/(std::string(argv[3])+id)).string();
        };
        Frame before=read(file(1,lo)),current=read(file(1,lo+1));
        save(file(2,lo),before.pix);
        for(int i=lo+1;i<hi;i++){
            Frame next=read(file(1,i+1));
            if(!fs::exists(file(2,i)))save(file(2,i),filter(before,current,next,w));
            before=std::move(current);current=std::move(next);
        }
        save(file(2,hi),current.pix);
    }catch(const std::exception&e){fprintf(stderr,"%s\n",e.what());return 1;}
}
