#include <iostream>
using namespace std;

int main() {
  int nilaiUjian, nilaiTugas;
  cout << "Masukkan nilai ujian (0-100): ";
  cin >> nilaiUjian;

  cout << "Masukkan nilai tugas (0-100): ";
  cin >> nilaiTugas;

  int bonus = nilaiTugas * 0.1;
  int total = nilaiUjian + bonus;

  cout << "\nBonus tugas    : " << bonus;
  cout << "\nTotal nilai    : " << total << endl;

  if ((total >= 70 && nilaiUjian >= 60) || nilaiTugas >= 90) {
      cout << "\nStatus: LULUS" << endl;
  } else {
      cout << "\nStatus: TIDAK LULUS" << endl;
  }

  return 0;
}

#include <iostream>
using namespace std;

int main() {
  int nilai;

  cout << "Masukkan nilai (0 - 100): ";
  cin >> nilai;

  if (nilai < 0 || nilai > 100) {
      cout << "Input tidak valid!" << endl;
  } 
  else {
      if (nilai >= 85) cout << "Nilai Peringkat: A";
      else if (nilai >= 70) cout << "Nilai Peringkat: B";
      else if (nilai >= 55) cout << "Nilai Peringkat: C";
      else if (nilai >= 40) cout << "Nilai Peringkat: D";
      else cout << "Nilai Peringkat: E";
  }

  return 0;
}

#include <iostream>
using namespace std;

int main() {
  int angka;
  int total = 0;

  while (true) {
    cout << "Masukkan bilangan (-99 untuk berhenti): ";
    cin >> angka;

    if (angka == -99) break;

    total += angka;
  }

  cout << "Total seluruh bilangan: " << total << endl;
  return 0;
}

#include <iostream>
using namespace std;

int main() {
  int A[3][3], B[3][3], C[3][3];

  cout << "Input matrik A:\n";
  for(int i=0;i<3;i++){
    for(int j=0;j<3;j++){
      cin >> A[i][j];
    }
  }

  cout << "Input matrik B:\n";
  for(int i=0;i<3;i++){
    for(int j=0;j<3;j++){
      cin >> B[i][j];
    }
  }

  for(int i=0;i<3;i++){
    for(int j=0;j<3;j++){
      C[i][j] = A[i][j] + B[i][j];
    }
  }

  cout << "\nHasil Penjumlahan Matriks:\n";
  for(int i=0;i<3;i++){
    for(int j=0;j<3;j++){
      cout << C[i][j] << " ";
    }
    cout << endl;
  }

  return 0;
}

