#include <iostream>
using namespace std;

int main () {

  int baris, kolom, A[10][10], B[10][10], C[10][10];

  cout << "Jumlah Baris: ";
  cin  >> baris;
  cout << "Jumlah kolom: ";
  cin  >> kolom;

  cout << "Masukkan Element Matrix A:\n";
  for ( int i = 0; i < baris; i++ ) {
    for ( int j = 0; j < kolom; j++ ){
      cout << "A [" << i + 1 << "][" << j + 1 << "]: ";
      cin  >> A[i][j];
    }
  }

  cout << "Masukkan Element Matrix B:\n";
  for ( int i = 0; i < baris; i++ ) {
    for ( int j = 0; j < kolom; j++ ){
      cout << "B [" << i + 1 << "][" << j + 1 << "]: ";
      cin  >> B[i][j];
    }
  }

  for ( int i = 0; i < baris; i++ ) {
    for ( int j = 0; j < kolom; j++ ){
      C[i][j] = A[i][j] + A[i][j];
    }
  }

  cout << "Hasil Penjumlahan/Matrix C:\n";
  for ( int i = 0; i < baris; i++ ) {
    cout << "| ";
    for ( int j = 0; j < kolom; j++ ){
      cout << C[i][j] << " ";
    } cout << "|" << endl;
  }

  return 0;
}