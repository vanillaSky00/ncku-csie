#include<stdlib.h>
#include<stdio.h>
#include<time.h>
#include<string.h>

unsigned long long int begin,end;

/*unsigned long long int rdtsc()//32-bit
{
	unsigned long long int x;
	__asm__   volatile ("rdtsc" : "=A" (x));
	return x;
}*/

static __inline__ unsigned long long rdtsc(void)
{
    unsigned hi, lo;
    __asm__ __volatile__("rdtsc"
                         : "=a"(lo), "=d"(hi));
    return ((unsigned long long)lo) | (((unsigned long long)hi) << 32);
}

/*unsigned long long int rdtsc_64bits()//64-bit
{
   unsigned long long int x;
   unsigned a, d;

   __asm__ volatile("rdtsc" : "=a" (a), "=d" (d));

   return ((unsigned long long)a) | (((unsigned long long)d) << 32);;
}*/

/*int main(){

	begin = rdtsc();
	/---------------------------
	your function
	---------------------------/
	end = rdtsc();
	
	printf("Execute cycles %llu \n",(end-begin));
}
*/
