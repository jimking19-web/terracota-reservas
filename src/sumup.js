// SumUp sin SDK: pago online con su página de pago (Hosted Checkout).
// Segundo método de pago, opcional, junto a Stripe. No guarda tarjeta, así que
// las reservas con fianza siguen pagándose solo con Stripe.

const API = 'https://api.sumup.com';

export async function sumupRequest(key, method, path, body) {
  const res = await fetch(API + path, {
    method,
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch { data = { message: text }; }
  if (!res.ok) {
    const d = Array.isArray(data) ? data[0] || {} : data;
    throw new Error(d.message || d.detail || d.error_message || d.title || `Error de SumUp (${res.status})`);
  }
  return data;
}

// Averigua el código de comercio de la clave (para no tener que pedirlo)
export async function sumupMerchant(key) {
  try {
    const m = await sumupRequest(key, 'GET', '/v0.1/memberships');
    const list = (m.items || m.data || (Array.isArray(m) ? m : [])).filter(x => (x.type || x.resource?.type) === 'merchant');
    if (list.length) return { code: list[0].resource_id || list[0].resource?.id, name: list[0].resource?.name || '' };
  } catch {}
  const me = await sumupRequest(key, 'GET', '/v0.1/me');
  const p = me.merchant_profile || {};
  return { code: p.merchant_code, name: p.company_name || p.business_name || '' };
}

export async function createSumupCheckout(env, { booking, unit, origin, siteName, expiresAt }) {
  return sumupRequest(env.SUMUP_API_KEY, 'POST', '/v0.1/checkouts', {
    checkout_reference: `${booking.ref}-${Date.now().toString(36)}`,
    amount: Number((booking.total / 100).toFixed(2)),
    currency: 'EUR',
    merchant_code: env.SUMUP_MERCHANT,
    description: `${unit.name} · ${booking.checkin} → ${booking.checkout} · ${booking.ref}`.slice(0, 250),
    return_url: `${origin}/api/sumup/webhook`,
    redirect_url: `${origin}/reserva?ref=${booking.ref}&pago=ok`,
    valid_until: new Date(expiresAt).toISOString(),
    hosted_checkout: { enabled: true },
  });
}

export const getSumupCheckout = (env, id) => sumupRequest(env.SUMUP_API_KEY, 'GET', `/v0.1/checkouts/${encodeURIComponent(id)}`);

// Identificador del pago para enlazarlo desde el panel
export function sumupPaymentId(c) {
  const t = (c.transactions || []).find(x => x.status === 'SUCCESSFUL') || (c.transactions || [])[0] || {};
  return t.transaction_code || t.id || c.id;
}
