/* Bartek: ustaw endpoint po wdrożeniu PHP i teście rzeczywistego odbioru na LH.
   Brak ustawień oznacza przygotowanie e-maila, bez wysyłki i bez pomiaru Google.
   Nigdy nie wpisuj tutaj haseł, kluczy pocztowych ani danych osobowych klientów. */
window.PROSZOP_CONFIG = Object.freeze({
  formEndpoint: null, // np. '/api/zapytanie.php'; wyłącznie adres tego samego hosta
  analyticsId: '',    // G-... po konfiguracji usługi i polityki prywatności
  adsId: '',          // AW-... po konfiguracji zgód i konwersji
  adsPhoneLabel: '',
  adsLeadLabel: ''
});
