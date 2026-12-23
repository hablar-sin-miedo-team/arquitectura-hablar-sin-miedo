# ADR-0014: Invitado y cuenta

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Carpeta(s) afectadas:** 1-monolito

## Contexto
La app se usa sin registro con 1 grabación (F01) o con cuenta (F02). Al registrarse, la
grabación del invitado pasa a la cuenta (F04) y los datos de invitados se borran a las 24
horas (F06).

## Decisión
- **Invitado:** el backend crea un identificador aleatorio y lo entrega en un token.
- **Cuenta:** correo y contraseña; la contraseña se guarda cifrada con un algoritmo lento
  (por ejemplo Argon2) y la sesión usa un token con fecha de vencimiento.
- Cada grabación pertenece a un invitado o a un usuario, nunca a los dos.
- El backend comprueba en cada petición que la grabación sea de quien la pide.

## Alternativas consideradas
- **Supabase Auth:** ahorra programar el registro y la recuperación de contraseña, pero ata
  la identidad al proveedor.
- **Sesiones guardadas en la base:** se pueden cerrar al instante, a cambio de una consulta más.

## Consecuencias
- Hay que programar y probar el manejo de contraseñas.
- Un invitado que borra los datos del navegador pierde su grabación.
- La recuperación de contraseña no está en la v1.
