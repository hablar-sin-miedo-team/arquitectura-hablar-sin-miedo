# ADR-0014: Invitado y cuenta

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Carpeta(s) afectadas:** 1-monolito

## Contexto
La app se usa sin registro con 1 grabación (F01) o con cuenta (F02). Al registrarse, la
grabación del invitado pasa a la cuenta (F04) y los datos de invitados se borran a las 24
horas (F06).

## Decisión
- **Invitado:** el backend crea un identificador aleatorio y lo entrega en una cookie
  `HttpOnly`, `Secure` y `SameSite=Lax`. En la base solo se guarda su hash
  (`invitados.token_hash`) y su caducidad de 24 horas (`borrar_en`).
- **Cuenta:** correo y contraseña; la contraseña se guarda cifrada con un algoritmo lento
  (por ejemplo Argon2).
- **Sesión:** token aleatorio; en la base, en una tabla `sesiones`, solo se guarda su hash
  junto con el usuario y la fecha de vencimiento, 30 días después de iniciar sesión. Cerrar
  la sesión borra la fila.
- Cada grabación pertenece a un invitado o a un usuario, nunca a los dos.
- El backend comprueba en cada petición que la grabación sea de quien la pide.

## Alternativas consideradas
- **Supabase Auth:** ahorra programar el registro y la recuperación de contraseña, pero ata
  la identidad al proveedor.
- **Token sin estado (JWT):** ahorra la tabla y la consulta, pero no se puede anular antes de
  que venza y obliga a guardar una clave de firma.

## Consecuencias
- Hay que programar y probar el manejo de contraseñas.
- HSM-37 necesita una migración que cree la tabla `sesiones`, y cada petición con cuenta hace
  una consulta para validar la sesión.
- Un invitado que borra los datos del navegador pierde su grabación.
- La recuperación de contraseña no está en la v1.
