-- Terracota Suites · sistema de reservas
-- Importes SIEMPRE en céntimos (enteros) para que los cálculos sean exactos.

CREATE TABLE IF NOT EXISTS units (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  summary TEXT DEFAULT '',
  description TEXT DEFAULT '',
  max_guests INTEGER NOT NULL DEFAULT 4,
  base_guests INTEGER NOT NULL DEFAULT 2,          -- personas incluidas en el precio
  bedrooms INTEGER DEFAULT 1,
  beds INTEGER DEFAULT 1,
  bathrooms INTEGER DEFAULT 1,
  base_price INTEGER NOT NULL DEFAULT 10000,       -- precio noche base (céntimos)
  weekend_price INTEGER,                           -- precio noche fin de semana (opcional)
  weekend_nights TEXT NOT NULL DEFAULT '5,6',      -- noches que cuentan como finde (0=dom ... 5=vie, 6=sáb)
  min_nights INTEGER NOT NULL DEFAULT 2,
  max_nights INTEGER NOT NULL DEFAULT 30,
  cleaning_fee INTEGER NOT NULL DEFAULT 0,
  extra_guest_fee INTEGER NOT NULL DEFAULT 0,      -- por persona extra y noche
  weekly_discount REAL NOT NULL DEFAULT 0,         -- % a partir de 7 noches
  monthly_discount REAL NOT NULL DEFAULT 0,        -- % a partir de 28 noches
  stay_discounts TEXT NOT NULL DEFAULT '[]',       -- tramos [{nights, pct}] p. ej. 2+ noches 25 %
  last_minute_days INTEGER NOT NULL DEFAULT 0,
  last_minute_discount REAL NOT NULL DEFAULT 0,
  early_bird_days INTEGER NOT NULL DEFAULT 0,
  early_bird_discount REAL NOT NULL DEFAULT 0,
  min_advance_days INTEGER NOT NULL DEFAULT 0,     -- antelación mínima para reservar
  max_advance_days INTEGER NOT NULL DEFAULT 365,
  checkin_days TEXT NOT NULL DEFAULT '0,1,2,3,4,5,6', -- días de la semana en que se puede entrar
  deposit_amount INTEGER NOT NULL DEFAULT 0,       -- fianza (céntimos) que se retiene en la tarjeta
  deposit_when TEXT NOT NULL DEFAULT 'never',      -- never | always | rules
  deposit_min_nights INTEGER NOT NULL DEFAULT 0,   -- rules: estancias de X noches o más
  deposit_dates TEXT NOT NULL DEFAULT '[]',        -- rules: rangos [{from, to, label}] en los que aplica
  deposit_release_days INTEGER NOT NULL DEFAULT 2, -- días tras la salida para liberarla
  ical_token TEXT NOT NULL,
  active INTEGER NOT NULL DEFAULT 1,
  sort INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS seasons (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  start_date TEXT NOT NULL,      -- primera noche (YYYY-MM-DD)
  end_date TEXT NOT NULL,        -- última noche incluida
  price INTEGER NOT NULL,
  weekend_price INTEGER,
  min_nights INTEGER,
  priority INTEGER NOT NULL DEFAULT 0,
  color TEXT DEFAULT '#c2410c'
);

-- Precio / estancia mínima / cierre para un día concreto (gana a todo lo demás)
CREATE TABLE IF NOT EXISTS day_rules (
  unit_id INTEGER NOT NULL,
  date TEXT NOT NULL,
  price INTEGER,
  min_nights INTEGER,
  closed INTEGER NOT NULL DEFAULT 0,
  no_checkin INTEGER NOT NULL DEFAULT 0,
  note TEXT,
  PRIMARY KEY (unit_id, date)
);

CREATE TABLE IF NOT EXISTS promo_codes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,
  kind TEXT NOT NULL DEFAULT 'pct',   -- 'pct' o 'fixed'
  value INTEGER NOT NULL,             -- % (entero) o céntimos
  unit_id INTEGER,                    -- NULL = todas
  valid_from TEXT,                    -- fechas de estancia
  valid_to TEXT,
  min_nights INTEGER DEFAULT 0,
  max_uses INTEGER,                   -- NULL = ilimitado
  uses INTEGER NOT NULL DEFAULT 0,
  active INTEGER NOT NULL DEFAULT 1,
  note TEXT,
  exclusive INTEGER NOT NULL DEFAULT 0,  -- 1 = no se acumula con otros descuentos
  no_weekend INTEGER NOT NULL DEFAULT 0, -- 1 = no vale si la estancia incluye noche de viernes o sábado
  blackout TEXT,                         -- noches excluidas: "2026-12-04..2026-12-07, 2026-12-24"
  blackout_label TEXT,                   -- cómo se explica al huésped (p. ej. "puente de diciembre, Nochebuena y Reyes")
  gifts TEXT                             -- regalos incluidos, uno por línea ("Botella de vino", "Leña extra")
);

CREATE TABLE IF NOT EXISTS bookings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ref TEXT UNIQUE NOT NULL,
  unit_id INTEGER NOT NULL,
  checkin TEXT NOT NULL,
  checkout TEXT NOT NULL,
  nights INTEGER NOT NULL,
  guests INTEGER NOT NULL DEFAULT 1,
  name TEXT,
  email TEXT,
  phone TEXT,
  country TEXT,
  notes TEXT,
  total INTEGER NOT NULL DEFAULT 0,
  breakdown TEXT,
  promo_code TEXT,
  status TEXT NOT NULL DEFAULT 'pending', -- pending | confirmed | cancelled | expired
  source TEXT NOT NULL DEFAULT 'web',     -- web | manual | bloqueo
  stripe_session TEXT,
  stripe_payment TEXT,
  paid INTEGER NOT NULL DEFAULT 0,
  internal_note TEXT,
  billing TEXT,                           -- datos de factura opcionales {name, nif, address}
  invoice_no TEXT,                        -- nº de factura (se asigna al confirmar)
  invoice_date TEXT,
  mail_sent_at TEXT,                      -- último email de confirmación enviado al huésped
  recovery_sent_at TEXT,                  -- aviso de «reserva a medias» enviado (o motivo de omitirlo)
  poststay_sent_at TEXT,                  -- email de agradecimiento tras la estancia
  return_code TEXT,                       -- código para volver enviado tras la estancia
  deposit INTEGER NOT NULL DEFAULT 0,     -- fianza de esta reserva (céntimos)
  deposit_status TEXT,                    -- pending | held | captured | released
  deposit_pi TEXT,                        -- PaymentIntent de la retención
  deposit_held_at TEXT,
  deposit_captured INTEGER,
  deposit_keep INTEGER NOT NULL DEFAULT 0, -- 1 = no liberar automáticamente
  deposit_note TEXT,
  stripe_customer TEXT,
  stripe_pm TEXT,                         -- tarjeta guardada para la fianza
  pay_method TEXT,                        -- stripe | sumup (cómo se pagó en la web)
  sumup_checkout TEXT,                    -- id del pago en SumUp
  sumup_payment TEXT,                     -- código de la transacción de SumUp
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  expires_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_bookings_unit_dates ON bookings(unit_id, checkin, checkout);

CREATE TABLE IF NOT EXISTS ical_feeds (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  last_sync TEXT,
  last_status TEXT
);

CREATE TABLE IF NOT EXISTS external_blocks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  feed_id INTEGER NOT NULL,
  unit_id INTEGER NOT NULL,
  start_date TEXT NOT NULL,
  end_date TEXT NOT NULL,   -- exclusivo (día de salida)
  summary TEXT
);
CREATE INDEX IF NOT EXISTS idx_ext_unit ON external_blocks(unit_id, start_date, end_date);

CREATE TABLE IF NOT EXISTS photos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id INTEGER,          -- NULL = foto general del alojamiento
  mime TEXT NOT NULL,
  data BLOB NOT NULL,
  caption TEXT,
  sort INTEGER NOT NULL DEFAULT 0,
  category TEXT,            -- salon, cocina, dormitorio, bano, exterior
  src TEXT                  -- si tiene valor, la foto se sirve desde /public (p. ej. /img/fotos/x.jpg)
);

-- Extras que el huésped puede añadir al reservar (leña, salida tarde…)
CREATE TABLE IF NOT EXISTS extras (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id INTEGER,                          -- NULL = todos los alojamientos
  name TEXT NOT NULL,
  description TEXT DEFAULT '',
  price INTEGER NOT NULL DEFAULT 0,         -- céntimos
  per TEXT NOT NULL DEFAULT 'stay',         -- stay = por estancia · night = por noche
  max_qty INTEGER NOT NULL DEFAULT 1,       -- 1 = sí/no · >1 = el huésped elige cantidad
  checkout_days TEXT NOT NULL DEFAULT '',   -- solo si la salida cae en estos días (0=dom … 6=sáb); vacío = siempre
  needs_free_checkout INTEGER NOT NULL DEFAULT 0, -- solo si nadie entra el día de salida (p. ej. salida tarde)
  active INTEGER NOT NULL DEFAULT 1,
  sort INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  expires_at TEXT NOT NULL
);

-- Unidad inicial
INSERT OR IGNORE INTO units (id, slug, name, summary, max_guests, base_guests, base_price, weekend_price, min_nights, cleaning_fee, ical_token)
VALUES (1, 'terracota', 'Terracota Suites', 'Alojamiento con alberca en el corazón del Noroeste murciano', 4, 2, 9000, 11000, 2, 3000, lower(hex(randomblob(16))));

-- Estadísticas de visitas (sin cookies ni IPs; visitante = hash diario)
CREATE TABLE IF NOT EXISTS analytics (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL, day TEXT NOT NULL, visitor TEXT NOT NULL, session TEXT NOT NULL,
  type TEXT NOT NULL, detail TEXT, ref TEXT, country TEXT, device TEXT
);
CREATE INDEX IF NOT EXISTS idx_analytics_day ON analytics(day, type);

-- Seguimiento de clientes: lista de interesados (con consentimiento) y huéspedes, envíos y avisos automáticos
CREATE TABLE IF NOT EXISTS subscribers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  name TEXT,
  source TEXT NOT NULL,          -- web | reserva | huésped
  consent TEXT,                  -- texto aceptado y fecha (NULL para huéspedes: art. 21.2 LSSI)
  token TEXT NOT NULL,           -- para el enlace de baja
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  unsubscribed_at TEXT,
  welcome_code TEXT              -- código de bienvenida enviado al apuntarse
);
CREATE TABLE IF NOT EXISTS campaigns (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  subject TEXT, message TEXT, sent INTEGER, failed INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
-- Migración en la base ya en marcha (solo una vez):
-- ALTER TABLE bookings ADD COLUMN recovery_sent_at TEXT;
-- ALTER TABLE bookings ADD COLUMN poststay_sent_at TEXT;
-- ALTER TABLE bookings ADD COLUMN return_code TEXT;
-- ALTER TABLE subscribers ADD COLUMN welcome_code TEXT;
-- ALTER TABLE bookings ADD COLUMN pay_method TEXT;      (dic 2026, SumUp; ya aplicado)
-- ALTER TABLE bookings ADD COLUMN sumup_checkout TEXT;
-- ALTER TABLE bookings ADD COLUMN sumup_payment TEXT;
-- ALTER TABLE bookings ADD COLUMN gift TEXT;             (dic 2026, «es un regalo»: JSON {para, de, dedicatoria, fecha}; ya aplicado)

-- ALTER TABLE promo_codes ADD COLUMN gifts TEXT;      (dic 2026, códigos con regalo)

-- Vales regalo (por noches, sin fecha)
CREATE TABLE IF NOT EXISTS vouchers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,          -- REGALO-XXXXXX
  nights INTEGER NOT NULL,
  amount INTEGER NOT NULL,            -- pagado, en céntimos
  buyer_name TEXT, buyer_email TEXT,
  recipient_name TEXT, recipient_email TEXT, message TEXT,
  send_to TEXT NOT NULL DEFAULT 'buyer',   -- buyer | recipient
  status TEXT NOT NULL DEFAULT 'pending',  -- pending | active | used | cancelled
  stripe_session TEXT, stripe_payment TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  paid_at TEXT, expires_at TEXT,       -- válido para estancias hasta esta fecha
  booking_id INTEGER, used_at TEXT, note TEXT
);

-- Agentes con IA (tareas programadas de Claude): reputación e Instagram
CREATE TABLE IF NOT EXISTS reputacion (id INTEGER PRIMARY KEY AUTOINCREMENT, plataforma TEXT NOT NULL, autor TEXT NOT NULL, fecha TEXT, nota REAL, texto TEXT, respondida INTEGER DEFAULT 0, borrador TEXT, visto_el TEXT DEFAULT (date('now')), UNIQUE(plataforma, autor, fecha));
CREATE TABLE IF NOT EXISTS ig_cola (usuario TEXT PRIMARY KEY, origen TEXT, anadida TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS ig_seguidas (usuario TEXT PRIMARY KEY, origen TEXT, fecha TEXT DEFAULT (datetime('now')), me_sigue INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS ig_comentarios (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT DEFAULT (datetime('now')), usuario TEXT, post_url TEXT UNIQUE, texto TEXT);
CREATE TABLE IF NOT EXISTS ig_posts (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT DEFAULT (datetime('now')), tema TEXT, foto_id INTEGER, texto TEXT, estado TEXT DEFAULT 'preparada');

-- Intentos fallidos de entrar en el panel (límite contra quien prueba contraseñas). El programa la crea solo si falta.
CREATE TABLE IF NOT EXISTS login_fallos (k TEXT PRIMARY KEY, n INTEGER NOT NULL, exp INTEGER NOT NULL);

-- Registro de viajeros (parte de viajeros): un enlace por estancia; viajeros = JSON con los datos de cada persona
CREATE TABLE IF NOT EXISTS registros (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token TEXT UNIQUE NOT NULL,
  booking_id INTEGER,                 -- reserva de la web/manual (NULL para Booking/Airbnb)
  unit_id INTEGER NOT NULL DEFAULT 1,
  origen TEXT NOT NULL DEFAULT 'web', -- web | directa | booking | airbnb | otro
  titular TEXT,
  telefono TEXT,
  checkin TEXT NOT NULL,
  checkout TEXT NOT NULL,
  huespedes INTEGER NOT NULL DEFAULT 2,
  estado TEXT NOT NULL DEFAULT 'pendiente', -- pendiente | completado
  viajeros TEXT,
  ip TEXT,
  enviado_at TEXT,
  completado_at TEXT,
  actualizado_at TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_registros_booking ON registros(booking_id);
CREATE INDEX IF NOT EXISTS idx_registros_fechas ON registros(unit_id, checkin, checkout);
