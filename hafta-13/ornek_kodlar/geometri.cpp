#include <cmath>
#include <stdexcept>

class Dikdortgen {
private:
    double genislik;
    double yukseklik;

public:
    Dikdortgen(double g, double y) : genislik(g), yukseklik(y) {
        if (g <= 0 || y <= 0) {
            throw std::invalid_argument("Kenar uzunlukları pozitif olmalıdır.");
        }
    }

    double alan() const {
        return genislik * yukseklik;
    }

    double cevre() const {
        return 2 * (genislik + yukseklik);
    }
};
