#include <iostream>
using namespace std;

void myFunction(string fname) {
  cout << fname << " Refsnes\n";
}

void function(string country = "Norway") {
  cout << country << endl;
}

void kali() {
  int c = 12 * 2;
  cout << c << endl;
}

void tambah() {
  int c = 12 + 2;
  cout << c << endl;
}

void penjumlahan(int c, int d) {
  cout << c << " + " << d << " = " << (c + d);
}

int youFunction(int a, int b);

int main() {

  //Dasar
  // myFunction("Liam");
  // myFunction("Jenny");
  // myFunction("Anja");

  // function("Swedia");
  // function();
  // function("Indonesia");

  //Tes
  // kali();
  // tambah();

  //Penjumlahan
  // int a, b;
  // cout << "A = "; cin >> a;
  // cout << "B = "; cin >> b;
  // penjumlahan(a, b);

  int x, y;
  cout << "X = "; cin >> x;
  cout << "Y = "; cin >> y;
  cout << x  << " + " << y << " = " << youFunction(x, y);

  return 0;
}

int youFunction(int a, int b) {
  
  return (a + b);
}