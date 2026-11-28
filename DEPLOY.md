# Deploy — Vercel + Render + PostgreSQL

## Estado actual del deploy

| Recurso | URL / detalle |
|---|---|
| Frontend | https://andes-suites-reservas.vercel.app |
| Backend | https://andes-suites-api.onrender.com/api |
| PostgreSQL | Render `andes-suites-db` (plan free, expira 2026-12-28) |
| Login admin | `admin@andessuites.com` / `admin123` |
| Login cliente | `cliente@andessuites.com` / `cliente123` |

El frontend ya está público (sin Vercel Authentication) y el backend responde con datos reales.
El proyecto de Vercel se desplegó por CLI; para activar auto-deploy en cada push, conéctalo desde Vercel Dashboard → Project → Git.

Arquitectura recomendada para que tus compañeros prueben la app sin instalar nada:

```text
Navegador
   │
   ▼
Vercel (Angular)
   │  /api/*  →  rewrite
   ▼
Render (Spring Boot, Docker)
   │  JDBC
   ▼
PostgreSQL gestionado (Render o Neon)
```

- **Frontend:** Vercel publica la SPA Angular.
- **Backend:** Render ejecuta el contenedor definido en `Dockerfile`.
- **Base de datos:** Render PostgreSQL (incluida en `render.yaml`) o Neon como alternativa.
- El frontend llama a `/api`; Vercel reescribe esa ruta al backend. Así no hay CORS y no hay que hardcodear la URL en Angular.

---

## 1. Requisitos

- Repositorio en GitHub con estos archivos (ya incluidos):
  - `Dockerfile`
  - `start.sh`
  - `render.yaml`
  - `frontend/vercel.json`
  - `frontend/src/environments/environment.prod.ts`
- Cuenta en [Render](https://render.com).
- Cuenta en [Vercel](https://vercel.com).
- Opcional: cuenta en [Neon](https://neon.tech) si el plan free de PostgreSQL de Render no está disponible.

---

## 2. Backend + PostgreSQL en Render (Blueprint)

1. Entra a **Render Dashboard → New → Blueprint**.
2. Conecta tu cuenta de GitHub y selecciona el repositorio `reserva-hotel`.
3. Render leerá `render.yaml` y mostrará:
   - Un **Web Service** Docker: `andes-suites-api`.
   - Una **PostgreSQL**: `andes-suites-db`.
4. Pulsa **Apply / Deploy**.
5. Espera a que termine el build (puede tardar 5–10 min la primera vez).
6. Verifica:

```bash
curl https://andes-suites-api.onrender.com/api/servicios
```

Debe devolver el JSON con las 5 suites.

> Si Render te dice que el nombre `andes-suites-api` ya está ocupado, cambia el `name` del servicio en `render.yaml` (por ejemplo `andes-suites-api-tuapellido`), haz commit/push y vuelve a aplicar el Blueprint.
> Después actualiza el `destination` de `frontend/vercel.json` con la URL real y vuelve a desplegar Vercel.

### Variables que usa el backend

`render.yaml` toma automáticamente del PostgreSQL:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

`start.sh` construye la URL JDBC:

```text
jdbc:postgresql://DB_HOST:DB_PORT/DB_NAME
```

También genera un `JWT_SECRET` aleatorio. **Debe tener al menos 32 caracteres** (256 bits); el valor generado por Render lo cumple. Si lo defines manualmente, no uses una frase corta.

---

## 3. Alternativa: PostgreSQL en Neon

Si Render no ofrece PostgreSQL free en tu cuenta:

1. Crea un proyecto en [Neon](https://neon.tech).
2. Copia los datos de conexión:
   - Host
   - Puerto (normalmente `5432`)
   - Base de datos
   - Usuario
   - Contraseña
3. En Render, abre el Web Service → **Environment** y agrega:
   - `DB_HOST`
   - `DB_PORT`
   - `DB_NAME`
   - `DB_USER`
   - `DB_PASSWORD`
   - `DB_SSLMODE=require`
4. Elimina el bloque `databases` de `render.yaml` si no quieres que Render cree su propia base.
5. Redeploy.

`start.sh` agrega `?sslmode=require` a la URL JDBC cuando existe `DB_SSLMODE`.

---

## 4. Frontend en Vercel

1. Entra a [Vercel](https://vercel.com) → **Add New → Project**.
2. Importa el repositorio `reserva-hotel`.
3. En **Root Directory** selecciona **`frontend`** (no la raíz del repositorio).
4. Vercel usará `frontend/vercel.json`:
   - Instala: `npm ci`
   - Build: `npm run build`
   - Salida: `dist/frontend/browser`
5. Pulsa **Deploy**.
6. Abre la URL que te da Vercel, por ejemplo:

```text
https://reserva-hotel.vercel.app
```

7. Prueba el login:

| Rol | Correo | Contraseña |
|---|---|---|
| Admin | `admin@andessuites.com` | `admin123` |
| Cliente | `cliente@andessuites.com` | `cliente123` |

---

## 5. Si cambia la URL del backend

`frontend/vercel.json` tiene esta línea:

```json
"destination": "https://andes-suites-api.onrender.com/api/$1"
```

Si Render te asigna otra URL:

1. Edita `frontend/vercel.json`.
2. Cambia el dominio.
3. Haz commit y push.
4. En Vercel, **Redeploy**.

Angular usa `environment.prod.ts` con `apiUrl: '/api'`, por lo que no hay que recompilar con otra URL manualmente.

---

## 6. Probar el backend sin frontend

```bash
# Catálogo
curl https://andes-suites-api.onrender.com/api/servicios

# Login
curl -X POST https://andes-suites-api.onrender.com/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"cliente@andessuites.com","password":"cliente123"}'

# Reserva (reemplaza TOKEN)
curl -X POST https://andes-suites-api.onrender.com/api/reservas \
  -H "Authorization: Bearer TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"servicioId":1,"fechaEntrada":"2026-12-20","fechaSalida":"2026-12-22"}'
```

---

## 7. Limitaciones del plan gratuito

- **Render free:** el Web Service se duerme tras un periodo de inactividad. La primera petición puede tardar 30–60 segundos.
- **PostgreSQL free:** puede tener límite de tiempo o almacenamiento. Si Render no ofrece el plan free en tu cuenta, cambia el bloque `databases` por Neon (sección 3).
- Los datos de demo se crean con `DataInitializer` al arrancar si las tablas están vacías.
- Para producción real: cambia la contraseña de los usuarios demo, usa un JWT secret propio, activa backups y considera Flyway para migraciones.

---

## 8. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| Render falla al construir | Docker o Maven | Revisa logs; el `Dockerfile` usa Java 17 y `./mvnw`. |
| `502 Bad Gateway` | El servicio está dormido o arrancando | Espera 30–60 s y recarga. |
| `relation "..." does not exist` | No conectó a la base correcta | Revisa `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`. |
| Login devuelve 401 | La base no se pobló | Verifica que el backend haya arrancado y que `DataInitializer` corrió. |
| Vercel 404 al recargar una ruta | Falta el rewrite SPA | Revisa el rewrite `/(.*) → /index.html` en `frontend/vercel.json`. |
| El frontend no llama a la API | URL de Render incorrecta | Actualiza el `destination` de `frontend/vercel.json` y redeploy. |
| CORS | Estás llamando directo al backend | Usa `/api` con el rewrite de Vercel o configura el origen permitido. |

---

## 9. Deploy automático

- **Render:** con `autoDeploy: true`, cada push a `main` redeploya el backend.
- **Vercel:** cada push a `main` redeploya el frontend.
- La base de datos no se recrea en cada deploy; conserva los datos.
