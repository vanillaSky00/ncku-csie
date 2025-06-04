#include<stdio.h>

double power(double nD, int pow)
{ 
		double sum = 1;
		for(int i=0; i<pow; i++)
			sum *= nD;
		return sum;
}

double multiply(double nD, int a)
{ return nD * a;}

double divide(double nD, int a)
{ return nD *a ;}

int main(void)
{
	typedef double (*pf[]) (double, int);
	
	pf F = {power, multiply, divide};

	printf("%lf",F[1](F[0](2.5,3),2));
	
  return 0;
}
