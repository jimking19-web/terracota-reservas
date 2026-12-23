// Registro de viajeros (parte de viajeros, RD 933/2021): enlace único por reserva para que los
// huéspedes rellenen sus datos antes de llegar. Vale para reservas de la web, Booking y Airbnb.
// Los datos personales viven solo en D1 (nunca en el repositorio) y solo se ven desde el panel.
import { todayMadrid, addDays, isDate } from './dates.js';
import { sendMail, mailEnabled } from './mail.js';

const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } });
const bad = (msg, status = 400) => json({ ok: false, error: msg }, status);
const body = async req => { try { return await req.json(); } catch { return {}; } };
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const sqlNow = () => new Date().toISOString().replace('T', ' ').slice(0, 19);

// Enlace difícil de adivinar: 24 bytes aleatorios en base64url (32 caracteres)
export function newRegistroToken() {
  const b = crypto.getRandomValues(new Uint8Array(24));
  return btoa(String.fromCharCode(...b)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
export const TOKEN_RE = /^[A-Za-z0-9_-]{32}$/;

// Países ISO 3166 (alfa-2 + alfa-3). El formulario guarda el alfa-3, que es el que pide SES.HOSPEDAJES.
const ISO = 'ADANDAEAREAFAFGAGATGAIAIAALALBAMARMAOAGOAQATAARARGASASMATAUTAUAUSAWABWAXALAAZAZEBABIHBBBRBBDBGDBEBELBFBFABGBGRBHBHRBIBDIBJBENBLBLMBMBMUBNBRNBOBOLBQBESBRBRABSBHSBTBTNBVBVTBWBWABYBLRBZBLZCACANCCCCKCDCODCFCAFCGCOGCHCHECICIVCKCOKCLCHLCMCMRCNCHNCOCOLCRCRICUCUBCVCPVCWCUWCXCXRCYCYPCZCZEDEDEUDJDJIDKDNKDMDMADODOMDZDZAECECUEEESTEGEGYEHESHERERIESESPETETHFIFINFJFJIFKFLKFMFSMFOFROFRFRAGAGABGBGBRGDGRDGEGEOGFGUFGGGGYGHGHAGIGIBGLGRLGMGMBGNGINGPGLPGQGNQGRGRCGSSGSGTGTMGUGUMGWGNBGYGUYHKHKGHMHMDHNHNDHRHRVHTHTIHUHUNIDIDNIEIRLILISRIMIMNININDIOIOTIQIRQIRIRNISISLITITAJEJEYJMJAMJOJORJPJPNKEKENKGKGZKHKHMKIKIRKMCOMKNKNAKPPRKKRKORKWKWTKYCYMKZKAZLALAOLBLBNLCLCALILIELKLKALRLBRLSLSOLTLTULULUXLVLVALYLBYMAMARMCMCOMDMDAMEMNEMFMAFMGMDGMHMHLMKMKDMLMLIMMMMRMNMNGMOMACMPMNPMQMTQMRMRTMSMSRMTMLTMUMUSMVMDVMWMWIMXMEXMYMYSMZMOZNANAMNCNCLNENERNFNFKNGNGANINICNLNLDNONORNPNPLNRNRUNUNIUNZNZLOMOMNPAPANPEPERPFPYFPGPNGPHPHLPKPAKPLPOLPMSPMPNPCNPRPRIPSPSEPTPRTPWPLWPYPRYQAQATREREUROROURSSRBRURUSRWRWASASAUSBSLBSCSYCSDSDNSESWESGSGPSHSHNSISVNSJSJMSKSVKSLSLESMSMRSNSENSOSOMSRSURSSSSDSTSTPSVSLVSXSXMSYSYRSZSWZTCTCATDTCDTFATFTGTGOTHTHATJTJKTKTKLTLTLSTMTKMTNTUNTOTONTRTURTTTTOTVTUVTWTWNTZTZAUAUKRUGUGAUMUMIUSUSAUYURYUZUZBVAVATVCVCTVEVENVGVGBVIVIRVNVNMVUVUTWFWLFWSWSMYEYEMYTMYTZAZAFZMZMBZWZWE';
export const COUNTRIES = Object.fromEntries(ISO.match(/.{5}/g).map(s => [s.slice(0, 2), s.slice(2)]));
const ISO3 = new Set(Object.values(COUNTRIES));
export const SEXOS = { H: 'Hombre', M: 'Mujer', O: 'Otro' };
export const DOCS = { NIF: 'DNI', NIE: 'NIE', PAS: 'Pasaporte' };
// Códigos de parentesco de SES.HOSPEDAJES
export const PARENTESCOS = { PM: 'Padre o madre', AB: 'Abuelo/a', HR: 'Hermano/a', TI: 'Tío/a', TU: 'Tutor/a legal', OT: 'Otro' };
export const PROVINCIAS = ['A Coruña', 'Álava', 'Albacete', 'Alicante', 'Almería', 'Asturias', 'Ávila', 'Badajoz', 'Baleares', 'Barcelona', 'Burgos', 'Cáceres', 'Cádiz', 'Cantabria', 'Castellón', 'Ceuta', 'Ciudad Real', 'Córdoba', 'Cuenca', 'Girona', 'Granada', 'Guadalajara', 'Gipuzkoa', 'Huelva', 'Huesca', 'Jaén', 'La Rioja', 'Las Palmas', 'León', 'Lleida', 'Lugo', 'Madrid', 'Málaga', 'Melilla', 'Murcia', 'Navarra', 'Ourense', 'Palencia', 'Pontevedra', 'Salamanca', 'Santa Cruz de Tenerife', 'Segovia', 'Sevilla', 'Soria', 'Tarragona', 'Teruel', 'Toledo', 'Valencia', 'Valladolid', 'Bizkaia', 'Zamora', 'Zaragoza'];

const LETRAS = 'TRWAGMYFPDXBNJZSQVHLCKE';
export function dniOk(v) {
  const m = /^(\d{8})([A-Z])$/.exec(v); return !!m && LETRAS[Number(m[1]) % 23] === m[2];
}
export function nieOk(v) {
  const m = /^([XYZ])(\d{7})([A-Z])$/.exec(v); if (!m) return false;
  return LETRAS[Number('XYZ'.indexOf(m[1]) + m[2]) % 23] === m[3];
}
export function edad(nac, ref) {
  const [y, m, d] = nac.split('-').map(Number), [ry, rm, rd] = ref.split('-').map(Number);
  return ry - y - (rm < m || (rm === m && rd < d) ? 1 : 0);
}
const clean = (v, max = 120) => String(v ?? '').replace(/\s+/g, ' ').trim().slice(0, max);
const upper = v => clean(v, 40).toUpperCase().replace(/[\s.-]/g, '');

// Comprueba y normaliza un viajero. Devuelve { v, errores: {campo: mensaje} }
export function checkViajero(raw, idx, checkin) {
  const e = {}, v = {};
  for (const k of ['nombre', 'apellido1', 'apellido2', 'direccion', 'localidad', 'provincia', 'telefono', 'email', 'cp']) v[k] = clean(raw[k], k === 'direccion' ? 200 : 120);
  v.sexo = SEXOS[raw.sexo] ? raw.sexo : '';
  v.nacimiento = isDate(raw.nacimiento) ? raw.nacimiento : '';
  v.nacionalidad = ISO3.has(raw.nacionalidad) ? raw.nacionalidad : '';
  v.pais = ISO3.has(raw.pais) ? raw.pais : '';
  v.doc_tipo = DOCS[raw.doc_tipo] ? raw.doc_tipo : '';
  v.doc_numero = upper(raw.doc_numero);
  v.soporte = upper(raw.soporte);
  v.parentesco = PARENTESCOS[raw.parentesco] ? raw.parentesco : '';
  if (!v.nombre) e.nombre = 'Falta el nombre';
  if (!v.apellido1) e.apellido1 = 'Falta el primer apellido';
  if (!v.sexo) e.sexo = 'Elige una opción';
  if (!v.nacimiento) e.nacimiento = 'Falta la fecha de nacimiento';
  else if (v.nacimiento > todayMadrid() || v.nacimiento < '1900-01-01') e.nacimiento = 'Fecha no válida';
  if (!v.nacionalidad) e.nacionalidad = 'Elige la nacionalidad';
  const age = v.nacimiento ? edad(v.nacimiento, checkin || todayMadrid()) : 99;
  v.menor = age < 18;
  // El documento es obligatorio a partir de 14 años
  if (age >= 14 || v.doc_tipo || v.doc_numero) {
    if (!v.doc_tipo) e.doc_tipo = 'Elige el tipo de documento';
    if (!v.doc_numero) e.doc_numero = 'Falta el número de documento';
    else if (v.doc_tipo === 'NIF' && !dniOk(v.doc_numero)) e.doc_numero = 'El DNI no es correcto (8 números y la letra)';
    else if (v.doc_tipo === 'NIE' && !nieOk(v.doc_numero)) e.doc_numero = 'El NIE no es correcto (X, Y o Z, 7 números y la letra)';
    else if (v.doc_tipo === 'PAS' && !/^[A-Z0-9]{5,20}$/.test(v.doc_numero)) e.doc_numero = 'Número de pasaporte no válido';
    if (v.doc_tipo === 'NIF' || v.doc_tipo === 'NIE') {
      if (!v.soporte) e.soporte = 'Falta el número de soporte';
      else if (!/^([A-Z]{3}\d{6}|E\d{8})$/.test(v.soporte)) e.soporte = v.doc_tipo === 'NIE' ? 'Formato: E y 8 números (p. ej. E12345678)' : 'Formato: 3 letras y 6 números (p. ej. ABC123456)';
    } else v.soporte = '';
  }
  if (!v.menor) {
    if (!v.direccion) e.direccion = 'Falta la dirección';
    if (!v.localidad) e.localidad = 'Falta la localidad';
    if (!v.pais) e.pais = 'Elige el país';
    else if (v.pais === 'ESP' && !PROVINCIAS.includes(v.provincia)) e.provincia = 'Elige la provincia';
  }
  if (v.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) e.email = 'Email no válido';
  if (v.telefono && v.telefono.replace(/\D/g, '').length < 6) e.telefono = 'Teléfono no válido';
  if (idx === 0) { // del titular necesitamos al menos una forma de contacto
    if (!v.telefono) e.telefono = 'Falta el teléfono';
    if (!v.email) e.email = 'Falta el email';
  }
  if (v.menor && !v.parentesco) e.parentesco = 'Indica el parentesco con el adulto';
  if (!v.menor) v.parentesco = '';
  return { v, errores: e };
}

const pub = r => ({ titular: r.titular, checkin: r.checkin, checkout: r.checkout, huespedes: r.huespedes, estado: r.estado, viajeros: JSON.parse(r.viajeros || '[]'), editable: r.checkout >= todayMadrid() });

// ---------- API pública: /api/registro/<token> ----------
export async function registroPublicApi(req, env, path, site) {
  const m = path.match(/^\/api\/registro\/([A-Za-z0-9_-]+)$/);
  if (!m) return null;
  const db = env.DB;
  if (m[1] === 'general') return registroGeneral(req, env, site);
  if (!TOKEN_RE.test(m[1])) return bad('Enlace no válido', 404);
  const r = await db.prepare('SELECT * FROM registros WHERE token = ?').bind(m[1]).first();
  if (!r) return bad('Este enlace no existe o ya no está activo. Pídenos uno nuevo.', 404);
  if (req.method === 'GET') return json({ ok: true, ...pub(r), alojamiento: site.site_name, paises: COUNTRIES, provincias: PROVINCIAS, parentescos: PARENTESCOS });
  if (req.method !== 'POST') return bad('Método no permitido', 405);
  if (r.checkout < todayMadrid()) return bad('Esta estancia ya ha terminado: el formulario está cerrado.', 410);
  const b = await body(req);
  const chk = checkLista(b, r.checkin);
  if (chk.res) return chk.res;
  return guardar(req, env, site, r, chk.out);
}

function checkLista(b, checkin) {
  const lista = Array.isArray(b.viajeros) ? b.viajeros.slice(0, 12) : [];
  if (!lista.length) return { res: bad('Añade al menos un viajero') };
  if (!b.acepto) return { res: bad('Tienes que aceptar el aviso de privacidad') };
  const out = [], errores = [];
  lista.forEach((x, i) => { const c = checkViajero(x || {}, i, checkin); out.push(c.v); errores.push(c.errores); });
  if (errores.some(e => Object.keys(e).length)) return { res: json({ ok: false, error: 'Revisa los campos marcados en rojo', errores }, 422) };
  if (out[0].menor) return { res: json({ ok: false, error: 'El primer viajero tiene que ser mayor de edad', errores: [{ nacimiento: 'El primer viajero tiene que ser un adulto' }] }, 422) };
  if (out.some(x => x.menor) && !out.some(x => !x.menor)) return { res: bad('Tiene que viajar al menos un adulto') };
  return { out };
}

// Formulario único (/registro): el huésped pone sus fechas y se guarda en la estancia que coincida,
// o en un registro nuevo. Al terminar recibe su enlace personal para corregir datos.
async function registroGeneral(req, env, site) {
  const db = env.DB;
  if (req.method === 'GET') return json({ ok: true, general: true, titular: '', checkin: '', checkout: '', huespedes: 1, estado: 'pendiente', viajeros: [], editable: true, alojamiento: site.site_name, paises: COUNTRIES, provincias: PROVINCIAS, parentescos: PARENTESCOS });
  if (req.method !== 'POST') return bad('Método no permitido', 405);
  const b = await body(req);
  if (b.web) return json({ ok: true }); // campo trampa para robots
  const today = todayMadrid();
  const e = {};
  if (!isDate(b.checkin)) e.checkin = 'Falta la fecha de llegada';
  else if (b.checkin < addDays(today, -7) || b.checkin > addDays(today, 400)) e.checkin = 'Fecha no válida';
  if (!isDate(b.checkout)) e.checkout = 'Falta la fecha de salida';
  else if (isDate(b.checkin) && (b.checkout <= b.checkin || b.checkout > addDays(b.checkin, 60))) e.checkout = 'La salida tiene que ser después de la llegada';
  const origen = ['booking', 'airbnb', 'directa', 'otro'].includes(b.origen) ? b.origen : '';
  if (!origen) e.origen = 'Elige una opción';
  if (Object.keys(e).length) return json({ ok: false, error: 'Revisa los campos marcados en rojo', estancia: e }, 422);
  const ip = req.headers.get('cf-connecting-ip') || '';
  const n = await db.prepare("SELECT count(*) AS n FROM registros WHERE ip = ? AND actualizado_at > datetime('now', '-1 hour')").bind(ip).first();
  if (ip && n.n >= 8) return bad('Demasiados envíos seguidos. Inténtalo dentro de un rato.', 429);
  const chk = checkLista(b, b.checkin);
  if (chk.res) return chk.res;
  // ¿Hay ya una estancia preparada para esas fechas y aún sin rellenar?
  let r = await db.prepare("SELECT * FROM registros WHERE checkin = ? AND checkout = ? AND estado = 'pendiente' ORDER BY id LIMIT 1").bind(b.checkin, b.checkout).first();
  if (!r) {
    const token = newRegistroToken();
    const t = chk.out[0];
    await db.prepare('INSERT INTO registros (token, unit_id, origen, titular, telefono, checkin, checkout, huespedes) VALUES (?, 1, ?, ?, ?, ?, ?, ?)')
      .bind(token, origen, clean(`${t.nombre} ${t.apellido1}`), t.telefono, b.checkin, b.checkout, chk.out.length).run();
    r = await db.prepare('SELECT * FROM registros WHERE token = ?').bind(token).first();
  } else if (!r.titular) await db.prepare('UPDATE registros SET titular = ? WHERE id = ?').bind(clean(`${chk.out[0].nombre} ${chk.out[0].apellido1}`), r.id).run();
  const res = await guardar(req, env, site, r, chk.out);
  const j = await res.json();
  return json({ ...j, token: r.token });
}

async function guardar(req, env, site, r, out) {
  const db = env.DB;
  const primera = r.estado !== 'completado';
  await db.prepare("UPDATE registros SET viajeros = ?, estado = 'completado', completado_at = COALESCE(completado_at, ?), actualizado_at = ?, ip = ? WHERE id = ?")
    .bind(JSON.stringify(out), sqlNow(), sqlNow(), req.headers.get('cf-connecting-ip') || '', r.id).run();
  // Aviso al anfitrión (sin datos personales en el email: solo nombre y número de viajeros)
  if (mailEnabled(env)) {
    const to = env.OWNER_EMAIL || site.email;
    if (to) await sendMail(env, { to, fromName: site.site_name, subject: `${primera ? 'Registro de viajeros completado' : 'Registro de viajeros modificado'} · ${r.titular || out[0].nombre} · ${r.checkin}`,
      html: `<p>${esc(out[0].nombre)} ${esc(out[0].apellido1)} ha ${primera ? 'rellenado' : 'modificado'} el registro de viajeros de la estancia del <b>${esc(r.checkin)}</b> al <b>${esc(r.checkout)}</b> (${out.length} ${out.length === 1 ? 'viajero' : 'viajeros'}).</p><p>Puedes ver los datos en el panel → Registro de viajeros.</p>` }).catch(e => console.log('aviso registro', e.message));
  }
  return json({ ok: true, viajeros: out.length });
}

// ---------- Panel: /api/admin/registros ----------
export async function registroAdminApi(req, env, url, path) {
  const db = env.DB;
  let m;
  const link = t => `${url.origin}/registro/${t}`;
  if (path === '/api/admin/registros' && req.method === 'GET') {
    const today = todayMadrid(), desde = addDays(today, -60);
    const [bks, ext, regs] = await Promise.all([
      db.prepare("SELECT id, ref, unit_id, checkin, checkout, nights, guests, name, phone, email, source FROM bookings WHERE status = 'confirmed' AND source != 'bloqueo' AND checkout >= ? ORDER BY checkin").bind(desde).all(),
      db.prepare('SELECT e.unit_id, e.start_date, e.end_date, e.summary, f.name AS feed_name FROM external_blocks e JOIN ical_feeds f ON f.id = e.feed_id WHERE e.end_date >= ? ORDER BY e.start_date').bind(desde).all(),
      db.prepare('SELECT id, token, booking_id, unit_id, origen, titular, telefono, checkin, checkout, huespedes, estado, viajeros, enviado_at, completado_at, created_at FROM registros ORDER BY checkin DESC LIMIT 300').all(),
    ]);
    const lista = regs.results.map(r => { const v = JSON.parse(r.viajeros || '[]'); delete r.viajeros; return { ...r, n: v.length, url: link(r.token) }; });
    return json({ ok: true, bookings: bks.results, external: ext.results, registros: lista });
  }
  if (path === '/api/admin/registros' && req.method === 'POST') {
    const b = await body(req);
    let row;
    if (b.booking_id) {
      const bk = await db.prepare('SELECT * FROM bookings WHERE id = ?').bind(Number(b.booking_id)).first();
      if (!bk) return bad('Reserva no encontrada', 404);
      const ya = await db.prepare('SELECT * FROM registros WHERE booking_id = ?').bind(bk.id).first();
      if (ya) return json({ ok: true, registro: { ...ya, viajeros: undefined, url: link(ya.token) } });
      row = { booking_id: bk.id, unit_id: bk.unit_id, origen: bk.source === 'oferta' || bk.source === 'manual' ? 'directa' : 'web', titular: bk.name || '', telefono: bk.phone || '', checkin: bk.checkin, checkout: bk.checkout, huespedes: bk.guests || 1 };
    } else {
      if (!isDate(b.checkin) || !isDate(b.checkout) || b.checkout <= b.checkin) return bad('Fechas no válidas');
      const origen = ['booking', 'airbnb', 'directa', 'otro'].includes(b.origen) ? b.origen : 'otro';
      const ya = await db.prepare('SELECT * FROM registros WHERE booking_id IS NULL AND unit_id = ? AND checkin = ? AND checkout = ?').bind(Number(b.unit_id) || 1, b.checkin, b.checkout).first();
      if (ya) return json({ ok: true, registro: { ...ya, viajeros: undefined, url: link(ya.token) } });
      row = { booking_id: null, unit_id: Number(b.unit_id) || 1, origen, titular: clean(b.titular), telefono: clean(b.telefono, 40), checkin: b.checkin, checkout: b.checkout, huespedes: Math.min(12, Math.max(1, parseInt(b.huespedes, 10) || 2)) };
    }
    const token = newRegistroToken();
    await db.prepare('INSERT INTO registros (token, booking_id, unit_id, origen, titular, telefono, checkin, checkout, huespedes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)')
      .bind(token, row.booking_id, row.unit_id, row.origen, row.titular, row.telefono, row.checkin, row.checkout, row.huespedes).run();
    const r = await db.prepare('SELECT * FROM registros WHERE token = ?').bind(token).first();
    return json({ ok: true, registro: { ...r, viajeros: undefined, url: link(token) } });
  }
  if ((m = path.match(/^\/api\/admin\/registros\/(\d+)$/))) {
    const r = await db.prepare('SELECT * FROM registros WHERE id = ?').bind(Number(m[1])).first();
    if (!r) return bad('Registro no encontrado', 404);
    if (req.method === 'GET') return json({ ok: true, registro: { ...r, viajeros: JSON.parse(r.viajeros || '[]'), url: link(r.token) }, paises: COUNTRIES, parentescos: PARENTESCOS });
    if (req.method === 'PATCH') {
      const b = await body(req);
      if (b.enviado) await db.prepare('UPDATE registros SET enviado_at = ? WHERE id = ?').bind(sqlNow(), r.id).run();
      if (b.titular != null || b.telefono != null) await db.prepare('UPDATE registros SET titular = ?, telefono = ? WHERE id = ?').bind(clean(b.titular ?? r.titular), clean(b.telefono ?? r.telefono, 40), r.id).run();
      if (b.nuevo_enlace) await db.prepare('UPDATE registros SET token = ? WHERE id = ?').bind(newRegistroToken(), r.id).run();
      return json({ ok: true });
    }
    if (req.method === 'DELETE') { await db.prepare('DELETE FROM registros WHERE id = ?').bind(r.id).run(); return json({ ok: true }); }
  }
  return null;
}
