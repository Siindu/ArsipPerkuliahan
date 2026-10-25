#include <iostream>

int main()
{
    double temp[7];
    double jumlah = 0;
    double max = -1000;
    double min = 1000;
    double rata;

    std::cout << "Masukkan Temperatur Dari 7 Hari Terakhir\n";
    for ( int i = 0; i < 7; i++ ){
        std::cout << "Hari ke-" << i + 1 << " : ";
        std:: cin >> temp[i];
        jumlah += temp[i];
        
        if ( temp[i] > max ){
            max = temp[i];
        }
        if ( temp[i] < min ){
            min = temp[i];
        }
    }

    rata = jumlah / 7;

    std::cout << "Temperatur Tertinggi: " << max << std::endl;
    std::cout << "Temperatur Terendah : " << min << std::endl;
    std::cout << "Rata-Rata Temperatur: " << rata << std::endl;

    return 0;
}