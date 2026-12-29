# Base de datos

La base es una sola para todas las arquitecturas (`1-monolito/`, `2-modular/`…), por eso
vive en la raíz. El modelo y sus reglas están en las páginas **Modelo de datos** y
**Reglas de negocio** de Confluence.

```
supabase/
  migrations/   cambios de la base, en orden: 0001_sprint1.sql, 0002_…
  pruebas/      reglas.sql: comprueba que la base rechaza lo que debe
```

| Dónde | Para qué |
|-------|----------|
| Docker, en tu equipo | Desarrollar y probar. Cada persona tiene su propia base |
| Supabase **dev** | La base compartida de prueba |
| Supabase **prod** | La app publicada en Render. Datos reales |

## Levantar la base en local
Necesitas [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto.
Desde la raíz del repositorio:

```powershell
docker compose up -d db
```

`docker compose up`, sin `db`, levanta además el backend y el frontend (ver
[1-monolito/README.md](../1-monolito/README.md)).

La primera vez crea la base y aplica todas las migraciones. Queda en `localhost:5433`
(usuario, contraseña y base: `hsm`). En tu `.env`:

```
DATABASE_URL=postgresql://hsm:hsm@localhost:5433/hsm
```

| Para | Comando |
|------|---------|
| Ver si está lista | `docker compose ps` (debe decir `healthy`) |
| Entrar con psql | `docker compose exec db psql -U hsm -d hsm` |
| Ver las tablas | `docker compose exec db psql -U hsm -d hsm -c "\dt"` |
| Pasar las pruebas de reglas | `docker compose exec db psql -U hsm -d hsm -q -v ON_ERROR_STOP=1 -f /pruebas/reglas.sql` |
| Apagarla (conserva los datos) | `docker compose stop db` |
| Borrarla y crearla de nuevo | `docker compose down -v` y luego `docker compose up -d db` |

Los comandos son para PowerShell. En Git Bash, antepón `MSYS_NO_PATHCONV=1` a los que usan `/pruebas`, porque Git Bash cambia las rutas que empiezan por `/`.

Las migraciones se aplican solas **solo cuando la base se crea**. Si llega una migración
nueva con `git pull`, bórrala y créala de nuevo con `docker compose down -v` y
`docker compose up -d db` (se pierden los datos locales, que son de prueba).

En la base local no existe el Storage de Supabase: la parte del bucket de la migración no
hace nada.

## Reglas para las migraciones
1. **Una migración aplicada no se edita.** Si algo cambia, se crea la siguiente
   (`0002_…`). Editar una ya aplicada deja dev, prod y las bases locales distintas.
2. **Nombre:** número de 4 cifras, guion bajo y qué hace en minúsculas, por ejemplo
   `0002_informes_y_documentos.sql`. Se aplican por orden de nombre.
3. **Una migración por cambio de modelo**, con su ticket de Jira en la primera línea.
4. **Antes, la página Modelo de datos.** Primero se acuerda en Confluence; luego se escribe
   el SQL.
5. **Las reglas del negocio que puede cumplir la base, en la base:** `check`, `unique`,
   claves foráneas y `on delete cascade`. Cada una lleva un comentario con su regla (RN-xx).
6. **RLS activado en toda tabla nueva**, sin políticas: así la API pública de Supabase no ve
   nada y solo entra el backend.
7. **Cada regla nueva, con su caso en `pruebas/reglas.sql`.**
8. **Primero en dev, después en prod.** En prod, copia de seguridad antes (`pg_dump`): el
   plan gratuito no hace copias automáticas.

## Aplicar una migración en Supabase
Cuando el PR de la migración esté aprobado:

1. En el proyecto **dev**: *SQL Editor → New query*, pega el archivo y pulsa **Run**.
2. Revisa *Table Editor* y *Advisors → Security Advisor*.
3. Repite en **prod**.
4. Anota en la página Modelo de datos qué migraciones tiene cada proyecto.

Supabase guarda las migraciones aplicadas en `supabase_migrations.schema_migrations`.

## El CI
El workflow `base-de-datos.yml` levanta este mismo `docker compose` en cada PR que toque
`supabase/` o `docker-compose.yml`, aplica las migraciones desde cero y pasa
`pruebas/reglas.sql`. Si una migración tiene un error, el PR sale en rojo.
