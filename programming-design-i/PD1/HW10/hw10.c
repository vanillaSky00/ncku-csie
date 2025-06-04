#include<stdio.h>
#include<stdlib.h>

double power(double number, int pow)
{    
    double sum = 1.;
    for (int i=0; i<pow; i++)
        sum *= number;
    return sum;
}

double multiply(double n1, int n2)
{
    return n1*n2;
}

double divide(double n1, int n2)
{ 
    return n1/n2;
}

int main(int argc, char* argv[])
{
    int i, saveI[2]; 
    double x;
    char *endptr;
    for(i=1; i<argc; i++){
        if(i==1)
         x = strtod(argv[i], NULL);
        else if(i>1)
         saveI[i-2] = strtol(argv[i], NULL, 10);   
    }

    typedef double (*pf[])(double, int);
    pf F = {power, multiply, divide};
    
    printf("((x)^n)^m : %lf\n", F[0](F[0](x,saveI[0]), saveI[1]));
    printf("(x*n)^m : %lf\n", F[0](F[1](x,saveI[0]), saveI[1]));
    printf("(x/n)^m : %lf\n", F[0](F[2](x,saveI[0]), saveI[1]));
    
    return 0;
}


