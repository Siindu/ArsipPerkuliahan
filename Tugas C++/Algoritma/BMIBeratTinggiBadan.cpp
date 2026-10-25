#include <iostream>
#include <cmath>

int main(){

    double BMI;
    double berat;
    double tinggi;

    std::cout << "Masukkan Berat Badan: ";
    std:: cin >> berat;

    std::cout << "Masukkan Tinggi Badan: ";
    std:: cin >> tinggi;

    if( tinggi >= 10 ){
        tinggi = tinggi / 100;
    }

    BMI = berat / pow( tinggi, 2 );

    if( BMI < 18.5){
        std::cout << "Berat Badan Kurang";
    }
    else if( BMI >= 18.5 && BMI < 25 ){
        std::cout << "Ideal";
    }
    else if( BMI >= 25 && BMI < 30 ){
        std::cout << "Kelebihan Berat Badan";
    }
    else if( BMI >= 30 ){
        std::cout << "Obesitas";
    }
    std::cout << "\nDengan Poin " << BMI;

    return 0;
}