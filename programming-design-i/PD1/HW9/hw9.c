#include <stdio.h>

// Using pointer 
void floatPointer(float f) {
    unsigned int* ptr = (unsigned int*)&f;
    printf("Float: %f, Bit Pattern: 0x%08X\n", f, *ptr);
}

// Using union 
union FloatUnion {
    float floatValue;
    unsigned int bitPattern;
};

void floatUnion(float f) {
    union FloatUnion u;
    u.floatValue = f;
    printf("Float: %f, Bit Pattern: 0x%08X\n", f, u.bitPattern);
}

// Using bit field 
union FloatBitField {
    float floatValue;
    struct {
        unsigned int mantissa : 23;
        unsigned int exponent : 8;
        unsigned int sign : 1;
    } parts;
};

void floatBitField(float f) {
    union FloatBitField u;
    u.floatValue = f;
    printf("Float: %f, Bit Pattern: 0x%08X\n", f,
           (u.parts.sign << 31) | (u.parts.exponent << 23) | u.parts.mantissa);
}

int main() {
    float inputFloat;
    printf("Enter a float number: ");
    scanf("%f", &inputFloat);

    // Using pointer
    floatPointer(inputFloat);

    // Using union
    floatUnion(inputFloat);

    // Using bit field
    floatBitField(inputFloat);

    //------ Vice versa-------
    unsigned int inputBits;
    printf("\nEnter 32 bits for float pattern: ");
    scanf("%X", &inputBits);

    // Using pointer
    floatPointer(*(float*)&inputBits);

    // Using union
    union FloatUnion u;
    u.bitPattern = inputBits;
    printf("Float: %f, Bit Pattern: 0x%08X\n", u.floatValue, inputBits);

    // Using bit field
    union FloatBitField bf;
    bf.parts.sign = (inputBits >> 31) & 1;
    bf.parts.exponent = (inputBits >> 23) & 0xFF;
    bf.parts.mantissa = inputBits & 0x7FFFFF;
    printf("Float: %f, Bit Pattern: 0x%08X\n", bf.floatValue, inputBits);

    return 0;
}


