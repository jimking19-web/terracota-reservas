// Completa la portada en el servidor con los textos del panel y los datos para Google,
// para que se lean aunque no se ejecute JavaScript. app.js la vuelve a rellenar igual.
const lines = v => String(v || '').split('\n').map(x => x.trim()).filter(Boolean);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const faqs = s => lines(s.faq).map(l => l.split('|')).filter(([q, a]) => q && a).map(([q, ...a]) => [q.trim(), a.join('|').trim()]);

export function structuredData(s, unit, photos, origin) {
  const biz = {
    '@type': 'LodgingBusiness', '@id': `${origin}/#alojamiento`, name: s.site_name, description: s.intro, url: `${origin}/`,
    address: { '@type': 'PostalAddress', streetAddress: s.street || undefined, postalCode: '30180', addressLocality: 'Bullas', addressRegion: 'Región de Murcia', addressCountry: 'ES' },
    telephone: s.phone ? '+34' + s.phone.replace(/\D/g, '').replace(/^34(?=\d{9}$)/, '') : undefined, email: s.email || undefined,
    image: photos.slice(0, 5).map(p => `${origin}/foto/${p.id}`),
    checkinTime: s.checkin_time, checkoutTime: s.checkout_time,
    priceRange: unit?.base_price ? `Desde ${Math.round(unit.base_price / 100)} € por noche` : undefined,
    amenityFeature: lines(s.amenities).map(name => ({ '@type': 'LocationFeatureSpecification', name, value: true })),
    hasMap: s.google_maps_url || undefined,
    sameAs: s.instagram ? [`https://www.instagram.com/${s.instagram.replace('@', '')}/`] : undefined,
  };
  const f = faqs(s);
  const graph = [biz];
  if (f.length) graph.push({ '@type': 'FAQPage', '@id': `${origin}/#faq`, mainEntity: f.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) });
  return { '@context': 'https://schema.org', '@graph': graph };
}

export function renderHome(res, { s, unit, photos, origin }) {
  const hero = Number(s.hero_photo) || photos[0]?.id;
  const ld = JSON.stringify(structuredData(s, unit, photos, origin)).replace(/</g, '\\u003c');
  const f = faqs(s);
  const fill = (html) => ({ element(e) { e.setInnerContent(html, { html: true }); } });
  const out = new HTMLRewriter()
    .on('head', { element(e) {
      e.append((hero ? `<link rel="preload" as="image" href="/foto/${hero}" fetchpriority="high">` : '') + `<script type="application/ld+json">${ld}</script>`, { html: true });
    } })
    .on('[data-s]', { element(e) {
      const k = e.getAttribute('data-s');
      if (k !== 'site_name_short' && s[k] != null) e.setInnerContent(String(s[k]));
    } })
    .on('#description', fill(String(s.description || '').split(/\n\s*\n/).map(p => `<p>${esc(p)}</p>`).join('')))
    .on('#faqList', fill(f.map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')))
    .on('#rules', fill(lines(s.house_rules).map(r => `<li>${esc(r)}</li>`).join('')))
    .on('#faq', { element(e) { if (f.length) e.removeAttribute('hidden'); } })
    .transform(res);
  const h = new Headers(out.headers);
  h.delete('ETag'); h.delete('Last-Modified'); h.set('Cache-Control', 'public, max-age=0, must-revalidate');
  return new Response(out.body, { status: out.status, headers: h });
}
