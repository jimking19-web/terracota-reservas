// Página «Aviso legal y privacidad». Los datos del titular salen del panel (este repositorio es público).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function legalPage(s, { stripe, sumup }) {
  const pagos = [stripe && 'Stripe', sumup && 'SumUp'].filter(Boolean).join(' y ') || 'la pasarela de pago';
  const mail = `<a href="mailto:${esc(s.email)}">${esc(s.email)}</a>`;
  const dir = s.fiscal_address || [s.street, s.address].filter(Boolean).join(', ');
  return `<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aviso legal y privacidad · ${esc(s.site_name)}</title>
<meta name="description" content="Quién gestiona ${esc(s.site_name)}, qué datos pedimos al reservar, para qué los usamos y cómo ejercer tus derechos.">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Manrope:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css?v=20261223a"></head>
<body><main class="legal-page">
<p><a href="/">← Volver a ${esc(s.site_name)}</a></p>
<h1 class="display">Aviso legal y privacidad</h1>
<h2>Quién está detrás</h2>
<p>Titular y responsable de los datos: <b>${esc(s.legal_name)}</b>${s.legal_id ? `, NIF ${esc(s.legal_id)}` : ''}.<br>${dir ? `Dirección: ${esc(dir)}.<br>` : ''}Email: ${mail}${s.phone ? ` · Teléfono: ${esc(s.phone)}` : ''}${s.license ? `<br>Registro turístico: ${esc(s.license)}` : ''}</p>
<h2>Qué datos usamos y para qué</h2>
<ul>
<li><b>Reservas:</b> nombre, email, teléfono, país, fechas, comentarios y, si pides factura, datos fiscales. Los usamos para gestionar tu reserva y tu estancia (ejecución del contrato) y para facturar (obligación legal). Si dejas una reserva a medias, podemos enviarte un aviso para terminarla.</li>
<li><b>Registro de viajeros:</b> la ley nos obliga a pedir los datos de identidad de los huéspedes y comunicarlos al Ministerio del Interior.</li>
<li><b>Vales regalo:</b> nombre y email de quien compra y de quien recibe el vale, y la dedicatoria, para poder entregarlo.</li>
<li><b>Ofertas por email:</b> si marcas la casilla, con tu consentimiento. Si ya has sido huésped, podemos escribirte sobre estancias en este alojamiento. Cada email incluye un enlace para darte de baja.</li>
<li><b>Consultas:</b> lo que nos cuentes por WhatsApp, teléfono o email, para responderte.</li>
<li><b>Estadísticas de visitas:</b> son propias, no usan cookies y no guardan tu dirección IP. Calculamos con ella un código que cambia cada día, solo para contar visitas (interés legítimo).</li>
</ul>
<h2>Con quién se comparten</h2>
<p>No vendemos tus datos. Solo acceden a ellos los proveedores necesarios: Cloudflare (alojamiento de la web), ${esc(pagos)} (pago; no vemos ni guardamos el número completo de tu tarjeta) y el servicio de correo con el que te escribimos. También las administraciones cuando la ley lo exige. Algunos proveedores pueden tratar datos fuera de la Unión Europea con las garantías que prevé la normativa.</p>
<h2>Cuánto tiempo los guardamos</h2>
<p>Los de reservas y facturas, durante los plazos legales. Los del registro de viajeros, 3 años. Los de la lista de ofertas, hasta que te des de baja. Las estadísticas, unos 13 meses.</p>
<h2>Tus derechos</h2>
<p>Puedes pedir acceso, rectificación, supresión, oposición, limitación o portabilidad, y retirar tu consentimiento, escribiendo a ${mail}. Si crees que no te hemos atendido bien, puedes reclamar ante la <a href="https://www.aepd.es" rel="noopener">Agencia Española de Protección de Datos</a>.</p>
<h2>Cookies y servicios externos</h2>
<p>Esta web no usa cookies publicitarias ni de análisis. El mapa y las tipografías se cargan desde Google, que recibe tu dirección IP y, en el mapa, puede usar sus propias cookies. Al pagar pasas a la página segura de ${esc(pagos)}, que aplica su propia política.</p>
<p class="muted small">Última actualización: 23 de diciembre de 2026.</p>
</main></body></html>`;
}
