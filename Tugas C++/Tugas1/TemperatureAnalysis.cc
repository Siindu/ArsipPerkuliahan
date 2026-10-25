#include <iostream>

int main()
{
    std::string temp[] {"suhu1", "suhu2", "suhu3",
    "suhu4", "suhu5", "suhu6", "suhu7" };
    double suhu1;
    double suhu2;
    double suhu3;
    double suhu4;
    double suhu5;
    double suhu6;
    double suhu7;

    std::cout << " Masukkan Urutan Temperatur Dari 7 Hari terakhir: \n";
    std::cout << "Senin  : ";
    std:: cin >> suhu1;
    std::cout << "Selasa : ";
    std:: cin >> suhu2;
    std::cout << "Rabu   : ";
    std:: cin >> suhu3;
    std::cout << "Kamis  : ";
    std:: cin >> suhu4;
    std::cout << "Jumat  : ";
    std:: cin >> suhu5;
    std::cout << "Sabtu  : ";
    std:: cin >> suhu6;
    std::cout << "Minggu : ";
    std:: cin >> suhu7;

    

    for(double temp = 1; temp <= 7; temp++){
        std::cout<< temp;
   }
    return 0;
}