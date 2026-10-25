#include <iostream>
using namespace std;

int main () {

  int A;

  for ( A = 1; A <= 10; A++ ) {
    cout << "Angka " << A << endl;
  }

  for ( int i = 1; i < 10; i++ ) {
    for ( int j = 1; j <= 5; j++ ) {
      cout << "i = " << i << " | j = " << j << endl;
    }
  }

  return 0;
}