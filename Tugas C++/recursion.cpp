#include <iostream>
using namespace std;

int sum(int k) {
  if (k > 0) {
    return k * sum(k - 1);
  } else {
    return 0;
  }
}

int main() {

  int result = sum(7);
  cout << result << endl;

  cout << sum(3) << endl;

  return 0;
}