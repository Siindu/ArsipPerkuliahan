#include <iostream>
#include <array>
#include <algorithm>

int main()
{
    std::array < char, 10 > El;
    int N;
    int K;
    char e;

    std::cout << "Masukkan Banyak Data Dari Array: ";
    std:: cin >> N;

    for(int i = 0; i < N; i++){
        std::cout << "Masukkan Elemen Dari Array: ";
        std:: cin >> El[i];
    }
    std::cout << "Elemen Array: [ ";
    for(int i = 0; i < N; i++){
        std::cout << El[i] << " ";
    }
    std::cout << "]\n";

    std::cout << "Jumlah Rotasi: ";
    std:: cin >> K;

    std::reverse(El.begin(), El.end());

    std::reverse(El.begin(), El.begin() + K);

    std::reverse(El.begin() + K, El.end());

    std::cout << "Array Setelah Dirotasikan Kanan: [ ";
    for (int i = 0; i < N; i++) {
        std::cout << El[i] << " ";
    }
    std::cout << "]";

    return 0;
}