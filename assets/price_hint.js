// Estimates from observed checkout pages. Never send these totals to the gateway.
window.rdPriceHint = function (rub, method, lang='ru') {
  const rate = {sbp:14, crypto:4}[method];
  const format = value => value.toLocaleString(lang, {maximumFractionDigits:2})+' ₽';
  const base = format(rub);
  const final = {
    ru:'Точную сумму покажет платёжная система.',
    en:'Check the final amount on the payment page.',
    de:'Den Endbetrag siehst du auf der Zahlungsseite.'
  }[lang];
  if (!rate) return base+' · '+final;
  const total = format(Math.round(rub*(100+rate))/100);
  const label = {ru:'С комиссией',en:'With fee',de:'Mit Gebühr'}[lang];
  return label+' '+rate+'% ≈ '+total+'. '+final;
};
