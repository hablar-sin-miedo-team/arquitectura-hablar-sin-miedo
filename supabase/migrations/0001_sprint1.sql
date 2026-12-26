-- 0001 · Sprint 1 (HSM-32)
-- Tablas: invitados, usuarios, consentimientos, grabaciones y etapas_analisis.
-- Bucket: audios (solo en Supabase).
-- Modelo y reglas: páginas «Modelo de datos» y «Reglas de negocio» de Confluence.
-- Una migración aplicada no se edita: cualquier cambio va en la siguiente.

-- ---------------------------------------------------------------------------
-- Pone la fecha de actualizado_en en cada UPDATE.
-- ---------------------------------------------------------------------------
create function public.poner_actualizado_en()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.actualizado_en := now();
  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- invitados: quien usa la app sin cuenta. Vive 24 horas (RN-04).
-- ---------------------------------------------------------------------------
create table public.invitados (
  id          uuid primary key default gen_random_uuid(),
  token_hash  text not null unique,
  creado_en   timestamptz not null default now(),
  borrar_en   timestamptz not null default now() + interval '24 hours',
  constraint invitados_borrar_despues_de_crear check (borrar_en > creado_en)
);

-- La limpieza de HSM-43 busca los invitados vencidos.
create index invitados_borrar_en_idx on public.invitados (borrar_en);

comment on table public.invitados is
  'Quien usa la app sin cuenta. Se borra a las 24 horas con todo lo suyo (RN-04).';
comment on column public.invitados.token_hash is
  'Hash del token de la cookie invitado. El token nunca se guarda (ADR-0014).';

-- ---------------------------------------------------------------------------
-- usuarios: las cuentas. Vacía hasta el login (HSM-37).
-- ---------------------------------------------------------------------------
create table public.usuarios (
  id               uuid primary key default gen_random_uuid(),
  correo           text not null,
  contrasena_hash  text not null,
  creado_en        timestamptz not null default now(),
  constraint usuarios_correo_valido check (correo = btrim(correo) and correo like '_%@_%')
);

-- El correo no se repite, sin distinguir mayúsculas (RN-05).
create unique index usuarios_correo_unico on public.usuarios (lower(correo));

comment on table public.usuarios is
  'Cuentas. La contraseña y la sesión siguen el ADR-0014 (HSM-53, RN-07).';

-- ---------------------------------------------------------------------------
-- consentimientos: qué aceptó cada persona y qué versión del texto leyó (RN-08).
-- ---------------------------------------------------------------------------
create table public.consentimientos (
  id             uuid primary key default gen_random_uuid(),
  usuario_id     uuid references public.usuarios (id) on delete cascade,
  invitado_id    uuid references public.invitados (id) on delete cascade,
  tipo           text not null,
  version_texto  text not null,
  aceptado_en    timestamptz not null default now(),
  -- De un usuario o de un invitado, nunca de los dos.
  constraint consentimientos_un_dueno check (num_nonnulls(usuario_id, invitado_id) = 1),
  constraint consentimientos_tipo check (tipo in ('voz', 'camara')),
  constraint consentimientos_version_no_vacia check (version_texto <> ''),
  -- Aceptar dos veces la misma versión no crea otra fila.
  constraint consentimientos_unico_usuario unique (usuario_id, tipo, version_texto),
  constraint consentimientos_unico_invitado unique (invitado_id, tipo, version_texto)
);

comment on table public.consentimientos is
  'Aceptación del uso de la voz y la cámara. Sin consentimiento no se graba (RN-08).';

-- ---------------------------------------------------------------------------
-- grabaciones: cada exposición grabada. El video nunca se guarda (RN-10).
-- documento_id (Sprint 2) y exposicion_id (Sprint 3) llegan en sus migraciones,
-- junto con sus tablas.
-- ---------------------------------------------------------------------------
create table public.grabaciones (
  id                 uuid primary key default gen_random_uuid(),
  usuario_id         uuid references public.usuarios (id) on delete cascade,
  -- Un invitado tiene una sola grabación (RN-02).
  invitado_id        uuid unique references public.invitados (id) on delete cascade,
  estado             text not null default 'subiendo',
  duracion_segundos  integer,
  ruta_audio         text unique,
  datos_cuerpo       jsonb,
  creado_en          timestamptz not null default now(),
  actualizado_en     timestamptz not null default now(),
  constraint grabaciones_un_dueno check (num_nonnulls(usuario_id, invitado_id) = 1),
  constraint grabaciones_estado check (estado in ('subiendo', 'procesando', 'listo', 'error')),
  -- Entre 1 y 300 segundos (RN-12).
  constraint grabaciones_duracion check (duracion_segundos between 1 and 300)
);

-- Historial de una cuenta, de la más nueva a la más vieja (HSM-39).
create index grabaciones_usuario_idx on public.grabaciones (usuario_id, creado_en desc);

create trigger grabaciones_actualizado_en
  before update on public.grabaciones
  for each row execute function public.poner_actualizado_en();

comment on table public.grabaciones is
  'Exposiciones grabadas: audio en el bucket audios y datos del cuerpo. Nunca video (RN-10).';
comment on column public.grabaciones.ruta_audio is
  'Ubicación en el bucket audios: grabaciones/{id}/audio.{ext}. Vacía si el audio se borró.';

-- ---------------------------------------------------------------------------
-- etapas_analisis: cada análisis de una grabación, con su propio estado (RN-25).
-- ---------------------------------------------------------------------------
create table public.etapas_analisis (
  id              uuid primary key default gen_random_uuid(),
  grabacion_id    uuid not null references public.grabaciones (id) on delete cascade,
  tipo            text not null,
  estado          text not null default 'pendiente',
  puntaje         smallint,
  resultado       jsonb,
  error           text,
  intentos        smallint not null default 0,
  actualizado_en  timestamptz not null default now(),
  -- Un análisis de cada tipo por grabación.
  constraint etapas_analisis_unica unique (grabacion_id, tipo),
  constraint etapas_analisis_tipo check (tipo in (
    'transcripcion', 'velocidad', 'muletillas', 'tono', 'cuerpo', 'coherencia', 'preguntas'
  )),
  constraint etapas_analisis_estado check (estado in ('pendiente', 'procesando', 'listo', 'error')),
  -- De 0 a 100 (RN-22). Transcripción y preguntas no puntúan.
  constraint etapas_analisis_puntaje check (puntaje between 0 and 100),
  constraint etapas_analisis_sin_puntaje check (
    tipo not in ('transcripcion', 'preguntas') or puntaje is null
  ),
  constraint etapas_analisis_intentos check (intentos >= 0)
);

create trigger etapas_analisis_actualizado_en
  before update on public.etapas_analisis
  for each row execute function public.poner_actualizado_en();

comment on table public.etapas_analisis is
  'Cada análisis de una grabación. Si uno falla, los demás siguen (RN-25).';

-- ---------------------------------------------------------------------------
-- Acceso: solo entra el backend.
-- Con RLS activado y sin políticas, la API pública de Supabase no ve ninguna fila.
-- El backend se conecta como dueño de las tablas y no le afecta.
-- ---------------------------------------------------------------------------
alter table public.invitados       enable row level security;
alter table public.usuarios        enable row level security;
alter table public.consentimientos enable row level security;
alter table public.grabaciones     enable row level security;
alter table public.etapas_analisis enable row level security;

-- ---------------------------------------------------------------------------
-- Bucket privado audios: hasta 25 MB y solo formatos que acepta Groq.
-- Solo existe en Supabase; en el PostgreSQL local (Docker) este bloque no hace nada.
-- ---------------------------------------------------------------------------
do $$
begin
  if to_regclass('storage.buckets') is not null then
    insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
    values (
      'audios', 'audios', false, 26214400,
      array['audio/webm', 'audio/ogg', 'audio/mpeg', 'audio/mp4', 'audio/x-m4a',
            'audio/wav', 'audio/x-wav', 'audio/flac']
    )
    on conflict (id) do nothing;
  end if;
end;
$$;
