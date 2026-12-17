#include <cmath>
#include <algorithm>
using namespace std;
// End-of-year unused energy can be avoided by reducing previous charging; no terminal credit.
extern "C" void calc(const double *L,const double *F,const int *cuts,double *out,double P,int k,int life,double fade,double factor){
 const double eta=sqrt(.9);
 for(int y=0;y<25;y++){
  double g=.99*pow(.996,y)*factor,U=.9*257*k*(1-fade*(y%life)),W=125.*k;
  double s=0,d=0,di=0,gen=0,peak=0,ch=0;
  for(int t=cuts[y];t<cuts[y+1];t++){
   double pv=P*min(F[t]*g,1./1.2),a=pv-L[t];di+=min(pv,L[t]);gen+=pv;
   if(a>0){double c=min(min(a,W),max(0.,U-s)/eta);s+=eta*c;ch+=c;}
   else{double q=min(min(-a,W),s*eta);s=max(0.,s-q/eta);d+=q;}
   peak=max(s,peak);
  }
  out[y*6]=di;out[y*6+1]=d;out[y*6+2]=gen;out[y*6+3]=s;out[y*6+4]=ch;out[y*6+5]=peak;
 }
}
