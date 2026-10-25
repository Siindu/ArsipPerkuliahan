#include <bits/stdc++.h>

int main() {
    std::vector<int> v = {5, 3, 2, 1, 6, 4};

    sort(v.begin(), v.end());

    for (int i : v)
        std::cout << i << " ";
    return 0;
}