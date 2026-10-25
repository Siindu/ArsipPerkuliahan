#include <iostream>
#include <limits>

int main()
{
    double temp[7];
    double jumlah = 0;
    double max = std::numeric_limits<double>::min();
    double min = std::numeric_limits<double>::max();

    std::cout << "Masukkan Temperatur Dari 7 Hari Terakhir:\n";
    for (int i = 0; i < 7; i++){
        std::cin >> temp[i];
        jumlah += temp[i];
        
        if (temp[i] > max){
            max = temp[i];
        }
        
        if (temp[i] < min){
            min = temp[i];
        }
    }

    double rata = jumlah / 7;

    std::cout << "Temperatur Tertunggi: " << max << std::endl;
    std::cout << "Temperatur Terendahc: " << min << std::endl;
    std::cout << "Rata-rata Temperatur: " << rata << std::endl;

    return 0;
}