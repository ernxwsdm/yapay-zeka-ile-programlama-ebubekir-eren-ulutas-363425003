public class BankaHesabi {
    private String hesapSahibi;
    private double bakiye;

    public BankaHesabi(String hesapSahibi, double baslangicBakiye) {
        this.hesapSahibi = hesapSahibi;
        this.bakiye = baslangicBakiye >= 0 ? baslangicBakiye : 0;
    }

    public void paraYatir(double miktar) {
        if (miktar > 0) {
            bakiye += miktar;
        }
    }

    public boolean paraCek(double miktar) {
        if (miktar > 0 && miktar <= bakiye) {
            bakiye -= miktar;
            return true;
        }
        return false;
    }

    public double getBakiye() {
        return bakiye;
    }

    public String getHesapSahibi() {
        return hesapSahibi;
    }
}
