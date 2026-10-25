#include <iostream>
#include <fstream>
#include <memory>

std::string usernme = "sindu@hellyeah.well";
std::string pass = "Sinduyo1";
int pin = 1234;

struct Autentikasi{
    bool username(const std::string unme);
    bool password(const std::string pw);
    bool syarat(const int masukkanPin);
};

struct ProgAuten{
    bool login();
    bool pin();
};

struct Halaman{
    void cekSaldo(double saldo);
    double setorTunai(double saldo);
    double tarikTunai(double saldo);
};

struct Bantuan{
    void bantuanPsw();
    void bantuanPin();
};

int main(){

    int pilihan;
    double saldo = 0;
    
    auto n = std::make_unique<ProgAuten>();
    auto o = std::make_unique<Halaman>();

    n->login();

    do{
        std::cout << "==---------------==\n";
        std::cout << "   Halaman Utama\n";
        std::cout << "==---------------==\n";
        std::cout << "1. Cek Saldo \n";
        std::cout << "2. Setor Tunai\n";
        std::cout << "3. Tarik Tunai\n";
        std::cout << "4. Selesai\n";
        std::cout << "==---------------==\n";
        std::cout << "Pilihan : ";
        std:: cin >> pilihan;
        std::cout << "==---------------==\n";
        
        switch(pilihan){
            case 1: o->cekSaldo(saldo);
                break;
            case 2: saldo += o->setorTunai(saldo);
                    o->cekSaldo(saldo);
                break;
            case 3: saldo -= o->tarikTunai(saldo);
                    o->cekSaldo(saldo);
                break;
            case 4: std::cout << "    Terimakasih\n Telah  Berkunjung\n";
                    std::cout << "==---------------==\n";
                break;
            default: std::cout << "Eror!\n";
                break;
        }
    }
    while(pilihan != 4);

    return 0;
}

bool Autentikasi::username(const std::string unme){
    return usernme == unme;
}

bool Autentikasi::password(const std::string pw){
    return pass == pw;
}

bool Autentikasi::syarat(const int masukkanPin){
    return pin == masukkanPin;
}

bool ProgAuten::login(){
    std::string unme;
    std::string pw;
    bool unmeBenar = false;
    bool pwBenar = false;
    int pilih;

    auto m = std::make_unique<Autentikasi>();
    auto p = std::make_unique<Bantuan>();

    do{
        std::cout << "Masukkan Username : ";
        std:: cin >> unme;
        std::cout << "Masukkan Password : ";
        std:: cin >> pw;

        if(m->username(unme) && m->password(pw)){
            unmeBenar = true;
            pwBenar = true;
        }
        else{
            std::cout << "==---------------==\n";
            std::cout << "Username Atau \nPasword Salah!\n";
            std::cout << "==---------------==\n";
            std::cout << "1. Lupa Password\n";
            std::cout << "2. Coba Lagi\n";
            std::cout << "3. Selesai\n";
            std::cout << "==---------------==\n";
            std::cout << "Pilihan : ";
            std:: cin >> pilih;

            if(pilih == 1){
                p->bantuanPsw();
            }
            else if(pilih == 2){
                std::cout << "==---------------==\n";
                std::cout << "Mencoba Lagi\n";
                std::cout << "==---------------==\n";
            }
            else if(pilih == 3){
                std::cout << "    Terimakasih\n Telah  Berkunjung\n";
                std::cout << "==---------------==\n";
                return 0;
            }
            else{
                std::cout << "Eror!";
            }
        }
    }
    while(!unmeBenar && !pwBenar);

    return unmeBenar && pwBenar;
}

bool ProgAuten::pin(){
    int masukkanPin;
    int pilih;
    bool pinBenar;

    auto m = std::make_unique<Autentikasi>();
    auto p = std::make_unique<Bantuan>();

    do{
        std::cout << "==---------------==\n";
        std::cout << "Masukkan Pin!\nPin : ";
        std:: cin >> masukkanPin;
        std::cout << "==---------------==\n";

        if(m->syarat(masukkanPin)){
            pinBenar = true;
        }
        else{
            std::cout << "    Pin  Salah!\n";
            std::cout << "==---------------==\n";
            std::cout << "1. Lupa Pin\n";
            std::cout << "2. Coba Lagi\n";
            std::cout << "3. Selesai\n";
            std::cout << "==---------------==\n";
            std::cout << "Pilihan : ";
            std:: cin >> pilih;

            if(pilih == 1){
                p->bantuanPin();
            }
            else if(pilih == 2){
                std::cout << "==---------------==\n";
                std::cout << "Mencoba Lagi\n";
                std::cout << "==---------------==\n";
            }
            else if(pilih == 3){
                std::cout << "    Terimakasih\n Telah  Berkunjung\n";
                std::cout << "==---------------==\n";
                return 0;
            }
            else{
                std::cout << "Eror!";
            }
        }
    }
    while(!pinBenar);

    return pinBenar;
}

void Halaman::cekSaldo(double saldo){
    std::cout << "Saldo Anda Rp." << saldo << "\n";
}

double Halaman::setorTunai(double saldo){
    double jumlah;

    auto n = std::make_unique<ProgAuten>();

    std::cout << "Jumlah Setoran :\nRp.";
    std:: cin >> jumlah;

    if(jumlah > 0){
        n->pin();
        std::cout << "Transaksi Sukses!\n";
        return jumlah;
    }
    else{
        std::cout << "Eror!\n";
        return 0;
    }
}

double Halaman::tarikTunai(double saldo){
    double jumlah;

    auto n = std::make_unique<ProgAuten>();

    std::cout << "Jumlah Penarikan :\nRp.";
    std:: cin >> jumlah;

    if(jumlah > saldo){
        std::cout << "Transaksi Gagal!\nSaldo Tidak Cukup\n";
        return 0;
    }
    else if(jumlah < 0){
        std::cout << "Eror!";
        return 0;
    }
    else{
        n->pin();
        std::cout << "Transaksi Sukses!\n";
        return jumlah;
    }
}

void Bantuan::bantuanPsw(){
    std::ofstream kirimPsw;
    kirimPsw.open("lupaPassword.txt");
    kirimPsw << pass;
    kirimPsw.close();
}

void Bantuan::bantuanPin(){
    std::ofstream kirimPin;
    kirimPin.open("lupaPin.txt");
    kirimPin << pin;
    kirimPin.close();
}