#include <iostream>
using namespace std;

int main() {

  int pilihan;
  char lagi;
  double harga;

  do{
    cout << "||====================||\n";
    cout << "||   Kasir Sederhana  ||\n";
    cout << "||====================||\n";
    cout << "| 1. Kopi      Rp.6000 |\n";
    cout << "| 2. Susu     Rp.12000 |\n";
    cout << "| 3. Telur     Rp.2000 |\n";
    cout << "| 4. EsKrim   Rp.10000 |\n";
    cout << "||====================||\n";
    cout << "||  Selesai &  Bayar  ||\n";
    cout << "||====================||\n";
    cout << "Pilihan(1-4): "; 
    cin  >> pilihan;
    cout << "-----------------\n";

    switch (pilihan) {
      case 1:
        cout << "Membeli Kopi\n";
        harga += 6000;
        break;
      case 2:
        cout << "Membeli Susu\n";
        harga += 12000;
        break;
      case 3:
        cout << "Membeli Telur\n";
        harga += 2000;
        break;
      case 4:
        cout << "Membeli EsKrim\n";
        harga += 10000;
        break;
    }

    cout << "-----------------\n";
    cout << "Tambah Pesanan?\nYa = (y/Y)\nTidak = (t/T)\n";
    cout << "-----------------\n";
    cin  >> lagi;
    cout << endl;
  }
  while(lagi == 'y' || lagi == 'Y');
  cout << "Total belanja anda adalah " << harga << endl;
  cout << "Terimakasih Telah belanja!" << endl;

  return 0;
}