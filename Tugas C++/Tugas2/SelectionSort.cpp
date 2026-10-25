#include <bits/stdc++.h>

void selectionSort(std::vector<int> &arr) {
    int n = arr.size();

    for (int i = 0; i < n - 1; ++i) {

        // Assume the current position holds
        // the minimum element
        int min_idx = i;

        // Iterate through the unsorted portion
        // to find the actual minimum
        for (int j = i + 1; j < n; ++j) {
            if (arr[j] < arr[min_idx]) {

                // Update min_idx if a smaller
                // element is found
                min_idx = j; 
            }
        }

        // Move minimum element to its
        // correct position
        std::swap(arr[i], arr[min_idx]);
    }
}

void printArray(std::vector<int> &arr) {
    for (int &val : arr) {
        std::cout << val << " ";
    }
    std::cout << '\n';
}

int main() {
    std::vector<int> arr = {64, 25, 12, 22, 11, 32};

    std::cout << "Original array: ";
    printArray(arr); 

    selectionSort(arr);

    std::cout << "Sorted array: ";
    printArray(arr);

    return 0;
}