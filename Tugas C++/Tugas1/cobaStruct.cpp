#include <iostream>
#include <memory>

struct Halaman {
    int data;
    std::unique_ptr<Halaman> next;

    Halaman(int val) : data(val), next(nullptr) {
        std::cout << "Halaman dibuat: " << data << std::endl;
    }

    ~Halaman() {
        std::cout << "Halaman dihancurkan: " << data << std::endl;
    }

    void cetak() {
        std::cout << "Ini adalah halaman dengan data: " << data << std::endl;
    }
};

int main() {
    // Membuat unique_ptr yang menunjuk ke objek Halaman pertama
    auto head = std::make_unique<Halaman>(1);

    // Menambahkan node kedua
    head->next = std::make_unique<Halaman>(2);

    // Akses data melalui unique_ptr
    head->cetak();
    head->next->cetak();

    // Memori akan dibebaskan secara otomatis ketika unique_ptr keluar dari ruang lingkup
    return 0;
}
