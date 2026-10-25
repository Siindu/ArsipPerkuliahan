#include <iostream>

using namespace std;

int main() {
    int nilaiAngka;

    cout << "Masukkan nilai angka: ";
    cin >> nilaiAngka;

    char nilaiHuruf;

    if (nilaiAngka >= 80 && nilaiAngka <= 100) {
        nilaiHuruf = 'A';
    } else if (nilaiAngka >= 70 && nilaiAngka <= 79) {
        nilaiHuruf = 'B';
    } else if (nilaiAngka >= 60 && nilaiAngka <= 69) {
        nilaiHuruf = 'C';
    } else if (nilaiAngka >= 50 && nilaiAngka <= 59) {
        nilaiHuruf = 'D';
    } else if (nilaiAngka >= 0 && nilaiAngka <= 49) {
        nilaiHuruf = 'E';
    } else {
        cout << "Nilai tidak valid" << endl;
        return 1; // Keluar dari program dengan kode error
    }

    cout << "Nilai huruf: " << nilaiHuruf << endl;

return 0;
}