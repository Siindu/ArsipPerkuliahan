#include <iostream>
#include <string>
#include <sstream>
using namespace std;

void proses(double a, char op, double b) {
  switch (op) {
    case '+': cout << a + b; break;
    case '-': cout << a - b; break;
    case 'x':
    case 'X':
    case '*': cout << a * b; break;
    case ':':
    case '/': 
      if (b == 0) {
        cout << "Error!" << endl;
      }
      else {cout << a / b; break;}
    default: cout << "Operator tidak valid!" << endl;
  }
}


// int sum(int a, int b);

// int kali(int a, int b);

// int kurang(int a, int b);

// int bagi(int a, int b);

int main() {

  double a, b;
  char op, samadengan;
  string input;

  cout << "|===================================|\n";
  cout << "| Masukkan Operasi, Contoh: 5 + 4 = |\n";
  cout << "|===================================|\n";

  getline(cin, input);
  stringstream ss(input);

  ss >> a >> op >> b >> samadengan;

  if ( samadengan == '=' ) {
    proses(a, op, b);
  }
  else { cout << "Format Operasi tidak valid!"; }


  // double a, b;
  // int pilihan;

  // cout << "X = "; cin >> a;
  // cout << "Y = "; cin >> b;
  // cout << "Pilih metode:\n";
  // cout << "1.Penjumlahan\n2.Pengurangan\n3.Perkalian\n4.Pembagian\n";
  // cout << "Pilihan: ";
  // cin  >> pilihan;

  // switch (pilihan) {
  //   case 1:
  //     cout << a << " + " << b << " = " << sum(a, b);
  //     break;
  //   case 2:
  //     cout << a << " - " << b << " = " << kurang(a, b);
  //     break;
  //   case 3:
  //     cout << a << " x " << b << " = " << kali(a, b);
  //     break;
  //   case 4:
  //     cout << a << " : " << b << " = " << bagi(a, b);
  //     break;
  //   default: 
  //     cout << "Dibatalkan" << endl;
  //     break;
  // }

  return 0;
}

// int sum(int a, int b) {
//   return (a + b);
// }

// int kali(int a, int b) {
//   return (a * b);
// }

// int kurang(int a, int b) {
//   return (a - b);
// }

// int bagi(int a, int b) {
//   return (a / b);
// }