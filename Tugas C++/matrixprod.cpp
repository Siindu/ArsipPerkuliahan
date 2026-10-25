#include <iostream>
using namespace std;

int main () {

  int barisA, barisB, kolomA, kolomB;
  string p;
  
  do {
    cout << "Jumlah Baris Matrix A: ";
    cin  >> barisA;
    cout << "Jumlah Kolom Matrix A: ";
    cin  >> kolomA;

    cout << "Jumlah Baris Matrix B: ";
    cin  >> barisB;
    cout << "Jumlah Kolom Matrix B: ";
    cin  >> kolomB;

    if ( kolomA != barisB ) {
      cout << "====================================\n";
      cout << "Perkalian tidak dapat dilakukan\napakah akan mengulang?(Ya/Tidak)";
      cin  >> p;
      cout << "====================================\n";

      if ( p == "Ya" || p == "ya") {
        cout << "Silahkan Input Kembali\n";
        cout << "--------------------------\n";
      }
      else { return 0; }
    }

  } while (kolomA != barisB);


  int A[10][10], B[10][10], C[10][10];

  cout << "Nilai-Nilai Matrix A\n";
  for ( int i = 0; i < barisA; i++ ) {
    for ( int j = 0; j < kolomA; j++ ) {
      cout << "A[" << i + 1 << "][" << j + 1 << "]: ";
      cin  >> A[i][j];
    }
  }

  cout << "Nilai-Nilai Matrix B\n";
  for ( int i = 0; i < barisB; i++ ) {
    for ( int j = 0; j < kolomB; j++ ) {
      cout << "B[" << i + 1 << "][" << j + 1 << "]: ";
      cin  >> B[i][j];
    }
  }

  for ( int i = 0; i < barisA; i++ ) {
    for ( int j = 0; j < kolomB; j++ ) {
      C[i][j] = 0;
    }
  }

  for ( int i = 0; i < barisA; i++ ) {
    for ( int j = 0; j < kolomB; j++ ) {
      for ( int k = 0; k < kolomA; k++ ) {
        C[i][j] += A[i][k] * B [k][j];
      }
    }
  }

  cout << "Hasil Perkalian/Matrix C:\n";
  for ( int i = 0; i < barisA; i++ ) {
    cout << "| ";
    for ( int j = 0; j < kolomB; j++ ) {
      cout << C[i][j] << " ";
    } cout << "|" << endl;
  }
  
  return 0;
}