#include <iostream>
using namespace std;

int main() {

  int a, b, c;

  cout << "Nilai A : ";
  cin >> a;
  cout << "Nilai B : ";
  cin >> b;
  cout << "Nilai C : ";
  cin >> c;

  cout << "===========" << endl;

  if ( a == b && b == c ) {
    cout << "Semua nilai sama\n";
  }

  else if ( a >= b && a >= c ) {
    cout << "Nilai A ";

    if ( a == b ) { cout << "dan nilai B terbesar, nilai C terkecil\n"; }

    else if ( a == c ) { cout << "dan nilai C terbesar, nilai B terkecil\n"; }

    else if ( b == c ) {
      cout << "terbesar, dan nilai B dan C sama terkecil\n";
    }
    
    else if ( b >= c ) {
      cout << "terbesar, nilai B terbesar kedua dan nilai C terkecil" << endl;
    }
    else { cout << "terbesar, nilai C terbesar kedua dan nilai B terkecil" << endl; }
  }

  else if ( b >= a && b >= c ) {
    cout << "Nilai B ";

    if ( b == c ) { cout << "dan nilai C terbesar, nilai A terkecil\n"; }

    else if ( a == c ) {
      cout << "terbesar, dan nilai A dan C sama terkecil\n";
    }

    else if ( a >= c ) {
      cout << "terbesar, nilai A terbesar kedua dan nilai C terkecil" << endl;
    }
    else { cout << "terbesar, nilai C terbesar kedua dan nilai A terkecil" << endl; }
  }

  else {
    cout << "Nilai C ";

    if ( b == a ) {
      cout << "terbesar, dan nilai A dan B sama terkecil\n";
    }

    else if ( a >= b ) {
      cout << "terbesar, nilai A terbesar kedua dan nilai B terkecil" << endl;
    }
    else { cout << "terbesar, nilai B terbesar kedua dan nilai A terkecil" << endl; }
  }

  return 0;
}