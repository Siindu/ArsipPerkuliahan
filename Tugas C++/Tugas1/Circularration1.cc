#include <iostream>
#include <array>

int main()
{
    std::array < char, 100 > El;
    int N;
    int K;

    std::cout << "Masukkan Banyak Elemen Dari Array : ";
    std:: cin >> N;

    std::cout << "Masukkan Elemen Dari Array\n";
    for( int i = 0; i < N; i++ ){
        std::cout << "Elemen ke-" << i + 1 << " : ";
        std:: cin >> El[i];
    }
    std::cout << "Elemen Array : [ ";
    for( int i = 0; i < N; i++ ){
        std::cout << El[i] << " ";
    }
    std::cout << "]\n";

    std::cout << "Jumlah Rotasi : ";
    std:: cin >> K;

    if( K > N ){ K = K % N; }

    int *la = new int[K];

    for( int i = 0; i < K; i++ ){
        la[i] = El[ N - K + i];
    }
    for( int i = N - 1; i >= K; i-- ){
        El[i] = El[i - K];
    }
    for( int i = 0; i < K; i++ ){
        El[i] = la[i];
    }
    
    std::cout << "Array Setelah Dirotasikan Ke Kanan : [ ";
    for( int i = 0; i < N; i++ ){
        std::cout << El[i] << " ";
    }
    std::cout << "]";

    return 0;
}