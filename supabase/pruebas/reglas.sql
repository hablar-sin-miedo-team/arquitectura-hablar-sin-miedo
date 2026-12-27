-- Pruebas de las reglas que hace cumplir la base.
-- Cada caso intenta romper una regla y falla si la base lo deja pasar.
-- Todo ocurre dentro de una transacción que se deshace al final: no deja datos.
--   docker compose exec db psql -U hsm -d hsm -q -v ON_ERROR_STOP=1 -f /pruebas/reglas.sql

-- Solo se ven los avisos «ok: …» y, si algo falla, el error.
\o /dev/null

begin;

-- Comprueba que la sentencia falla con el error esperado.
create function pg_temp.debe_fallar(sentencia text, regla text)
returns void language plpgsql as $$
begin
  execute sentencia;
  raise exception 'NO SE CUMPLE: %', regla;
exception
  when check_violation or unique_violation or not_null_violation or foreign_key_violation then
    raise notice 'ok: %', regla;
end;
$$;

insert into invitados (id, token_hash) values
  ('00000000-0000-0000-0000-000000000001', 'hash-1'),
  ('00000000-0000-0000-0000-000000000002', 'hash-2');
insert into usuarios (id, correo, contrasena_hash) values
  ('00000000-0000-0000-0000-0000000000a1', 'ana@ejemplo.com', 'x');
insert into grabaciones (id, invitado_id, duracion_segundos) values
  ('00000000-0000-0000-0000-0000000000b1', '00000000-0000-0000-0000-000000000001', 120);

-- invitados
select pg_temp.debe_fallar($$insert into invitados (token_hash) values ('hash-1')$$,
  'el hash del token no se repite');
do $$ begin
  assert (select borrar_en - creado_en from invitados where token_hash = 'hash-1') = interval '24 hours',
    'NO SE CUMPLE: borrar_en es la creación más 24 horas (RN-04)';
  raise notice 'ok: borrar_en es la creación más 24 horas (RN-04)';
end $$;

-- usuarios
select pg_temp.debe_fallar($$insert into usuarios (correo, contrasena_hash) values ('ANA@ejemplo.com', 'x')$$,
  'el correo no se repite, sin distinguir mayúsculas (RN-05)');
select pg_temp.debe_fallar($$insert into usuarios (correo, contrasena_hash) values ('sin-arroba', 'x')$$,
  'el correo tiene arroba');

-- consentimientos
select pg_temp.debe_fallar($$insert into consentimientos (tipo, version_texto) values ('voz', '1.0')$$,
  'el consentimiento tiene dueño');
select pg_temp.debe_fallar($$insert into consentimientos (usuario_id, invitado_id, tipo, version_texto)
  values ('00000000-0000-0000-0000-0000000000a1', '00000000-0000-0000-0000-000000000001', 'voz', '1.0')$$,
  'el consentimiento no es de los dos a la vez');
select pg_temp.debe_fallar($$insert into consentimientos (invitado_id, tipo, version_texto)
  values ('00000000-0000-0000-0000-000000000001', 'microfono', '1.0')$$,
  'solo los tipos voz y camara');
insert into consentimientos (invitado_id, tipo, version_texto)
  values ('00000000-0000-0000-0000-000000000001', 'voz', '1.0');
select pg_temp.debe_fallar($$insert into consentimientos (invitado_id, tipo, version_texto)
  values ('00000000-0000-0000-0000-000000000001', 'voz', '1.0')$$,
  'aceptar dos veces la misma versión no crea otra fila');

-- grabaciones
select pg_temp.debe_fallar($$insert into grabaciones (invitado_id) values ('00000000-0000-0000-0000-000000000001')$$,
  'un invitado tiene una sola grabación (RN-02)');
select pg_temp.debe_fallar($$insert into grabaciones (estado) values ('subiendo')$$,
  'la grabación tiene dueño');
select pg_temp.debe_fallar($$insert into grabaciones (invitado_id, duracion_segundos)
  values ('00000000-0000-0000-0000-000000000002', 301)$$,
  'la grabación dura como mucho 300 segundos (RN-12)');
select pg_temp.debe_fallar($$insert into grabaciones (invitado_id, duracion_segundos)
  values ('00000000-0000-0000-0000-000000000002', 0)$$,
  'la grabación dura al menos 1 segundo (RN-12)');
select pg_temp.debe_fallar($$insert into grabaciones (invitado_id, estado)
  values ('00000000-0000-0000-0000-000000000002', 'terminada')$$,
  'estado: subiendo, procesando, listo o error');

-- etapas_analisis
insert into etapas_analisis (grabacion_id, tipo) values ('00000000-0000-0000-0000-0000000000b1', 'velocidad');
select pg_temp.debe_fallar($$insert into etapas_analisis (grabacion_id, tipo)
  values ('00000000-0000-0000-0000-0000000000b1', 'velocidad')$$,
  'un análisis de cada tipo por grabación');
select pg_temp.debe_fallar($$update etapas_analisis set puntaje = 101 where tipo = 'velocidad'$$,
  'el puntaje va de 0 a 100 (RN-22)');
select pg_temp.debe_fallar($$insert into etapas_analisis (grabacion_id, tipo, puntaje)
  values ('00000000-0000-0000-0000-0000000000b1', 'transcripcion', 50)$$,
  'la transcripción no puntúa');

-- De invitado a cuenta: la grabación cambia de dueño (RN-06).
update grabaciones set usuario_id = '00000000-0000-0000-0000-0000000000a1', invitado_id = null
 where invitado_id = '00000000-0000-0000-0000-000000000001';
do $$ begin
  assert (select usuario_id from grabaciones where id = '00000000-0000-0000-0000-0000000000b1')
    = '00000000-0000-0000-0000-0000000000a1', 'NO SE CUMPLE: la grabación pasa a la cuenta (RN-06)';
  raise notice 'ok: la grabación pasa a la cuenta (RN-06)';
end $$;

-- actualizado_en lo pone la base en cada UPDATE, aunque se intente escribir otro valor.
update grabaciones set actualizado_en = '2000-01-01' where id = '00000000-0000-0000-0000-0000000000b1';
do $$ begin
  assert (select actualizado_en from grabaciones where id = '00000000-0000-0000-0000-0000000000b1') = now(),
    'NO SE CUMPLE: actualizado_en se actualiza';
  raise notice 'ok: actualizado_en se actualiza';
end $$;

-- Borrado del invitado a las 24 horas: se lleva todo lo suyo (RN-04).
insert into grabaciones (id, invitado_id) values
  ('00000000-0000-0000-0000-0000000000b2', '00000000-0000-0000-0000-000000000002');
insert into etapas_analisis (grabacion_id, tipo) values ('00000000-0000-0000-0000-0000000000b2', 'tono');
insert into consentimientos (invitado_id, tipo, version_texto)
  values ('00000000-0000-0000-0000-000000000002', 'camara', '1.0');
delete from invitados where id = '00000000-0000-0000-0000-000000000002';
do $$ begin
  assert not exists (select 1 from grabaciones where id = '00000000-0000-0000-0000-0000000000b2')
     and not exists (select 1 from etapas_analisis where grabacion_id = '00000000-0000-0000-0000-0000000000b2')
     and not exists (select 1 from consentimientos where invitado_id = '00000000-0000-0000-0000-000000000002'),
    'NO SE CUMPLE: borrar el invitado borra su grabación, sus análisis y sus consentimientos (RN-04)';
  raise notice 'ok: borrar el invitado borra su grabación, sus análisis y sus consentimientos (RN-04)';
end $$;

-- RLS activado en todas las tablas.
do $$ begin
  assert (select bool_and(rowsecurity) from pg_tables where schemaname = 'public'),
    'NO SE CUMPLE: RLS activado en todas las tablas';
  raise notice 'ok: RLS activado en todas las tablas';
end $$;

rollback;
