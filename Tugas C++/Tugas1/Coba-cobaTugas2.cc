#include <iostream>

int main()
{
    int a[5]{ 1, 2, 3, 4, 5 };

    int *b = new int[2];

    for(int i = 0; i < 2; i++){
        b[i] = a[ 5 - 2 + i ];
    }
    for(int i = 4; i >= 2; i--){
        a[i] = a[ i - 2 ];
    }
    for(int i = 0; i < 2; i++){
        a[i] = b[i];
    }

    for(int i = 0; i < 5; i++){
        std::cout << a[i] << " ";
    }

    return 0;
}