#include<stdlib.h>
#include"hw8-2.h"

void modify(int* pos, int val)
{	
	if(val == 0)
		*pos = 2; 
	else 
		*pos = val;
}

int query(int (*mp)[131][131][131], char a[4], char b[4])
{
	int pos_a = (*mp)[a[0]][a[1]][a[2]];
	int pos_b = (*mp)[b[0]][b[1]][b[2]];
	if(pos_a != 0 && pos_b != 0 )
		return (abs(pos_a + pos_b )%2 == 0) ? 0:1;
	else if(pos_a == 0 && pos_b ==0)
		return 0;
	else  
		return ((abs(pos_a + pos_b +1))%2 == 0) ? 0:1;	
}

