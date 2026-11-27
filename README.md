# Sistema de Reservas — Andes Suites

Aplicación web de gestión de reservas hoteleras con **Spring Boot** (API REST), **PostgreSQL** y **Angular** (SPA). Permite consultar suites, validar disponibilidad por fechas, registrar usuarios, reservar sin sobreventa, cancelar y administrar el catálogo con roles.

> **Manual de exposición (PDF):** [`manual/Manual_Exposicion_AndesSuites.pdf`](manual/Manual_Exposicion_AndesSuites.pdf) — 33 páginas con diagramas, capturas, tablas, fragmentos reales del código (archivo + línea), guion de 10 minutos y banco de preguntas.
>
> **Guía de estudio:** [`GUIA_EXPOSICION.md`](GUIA_EXPOSICION.md) — explicación por capas y 48 preguntas probables.

---

## 1. Requisitos

| Herramienta | Versión | Obligatorio |
|---|---|---|
| Java (JDK) | 17 | Sí |
| Maven | Incluido (`mvnw`) | Sí |
| Node.js | 20.19+ o 22.12+ | Sí |
| npm | 10+ | Sí |
| PostgreSQL | 16+ | Sí (o Docker) |
| Docker Desktop | Reciente | Opcional |
| pgAdmin | Cualquiera | Opcional |

> El proyecto **no necesita Docker obligatoriamente**. Docker es solo una forma cómoda de levantar PostgreSQL. También puedes instalar PostgreSQL nativo.

---

## 2. Instalación rápida (PostgreSQL con Docker)

### 2.1 Clonar el repositorio

```bash
git clone https://github.com/luisdev20/reserva-hotel.git
cd reserva-hotel
```

### 2.2 Levantar PostgreSQL y pgAdmin

Con Docker Desktop abierto:

```bash
docker compose up -d
docker compose ps
```

| Servicio | URL / puerto | Credenciales |
|---|---|---|
| PostgreSQL | `localhost:5432` | BD `andes_suites` · usuario `andes` · contraseña `andes123` |
| pgAdmin | `http://localhost:5050` | `admin@andessuites.com` / `admin123` |

En pgAdmin, al registrar el servidor:

- Si pgAdmin corre **en Docker**: host `postgres`, puerto `5432`.
- Si usas **pgAdmin Desktop**: host `localhost`, puerto `5432`.
- Base: `andes_suites` · usuario: `andes` · contraseña: `andes123`.

### 2.3 Ejecutar el backend

```bash
./mvnw spring-boot:run
```

Queda en `http://localhost:8080`. Hibernate crea/actualiza las tablas (`ddl-auto=update`) y `DataInitializer` carga categorías, suites, usuarios y una reserva de ejemplo.

Verifica:

```bash
curl http://localhost:8080/api/servicios
```

### 2.4 Ejecutar el frontend

En otra terminal:

```bash
cd frontend
npm install
npm start
```

Queda en `http://localhost:4200`.

### 2.5 Iniciar sesión

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@andessuites.com` | `admin123` |
| Cliente | `cliente@andessuites.com` | `cliente123` |

> Cuentas solo para desarrollo. No usarlas en producción.

---

## 3. Instalación con PostgreSQL nativo (sin Docker)

Si prefieres no usar Docker:

### 3.1 Instalar PostgreSQL

**macOS (Homebrew):**

```bash
brew install postgresql@16
brew services start postgresql@16
```

**Windows / Linux:** instala PostgreSQL 16 desde el instalador oficial o el gestor de paquetes de tu sistema. Asegúrate de que escuche en el puerto `5432`.

### 3.2 Crear usuario y base de datos

```bash
# macOS con Homebrew: el superusuario suele ser tu usuario del sistema
psql postgres

# Windows/Linux con el usuario postgres
psql -U postgres
```

Dentro de psql:

```sql
CREATE USER andes WITH PASSWORD 'andes123';
CREATE DATABASE andes_suites OWNER andes;
\q
```

Prueba la conexión:

```bash
psql -U andes -d andes_suites -c "SELECT version();"
```

### 3.3 Configurar la conexión

El archivo `src/main/resources/application.properties` ya trae estos valores por defecto:

```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/andes_suites
spring.datasource.username=andes
spring.datasource.password=andes123
spring.datasource.driver-class-name=org.postgresql.Driver
```

Puedes sobreescribirlos sin editar el archivo:

```bash
DB_URL=jdbc:postgresql://localhost:5432/andes_suites \
DB_USER=andes \
DB_PASSWORD=andes123 \
./mvnw spring-boot:run
```

Luego continúa con los pasos **2.3**, **2.4** y **2.5**.

---

## 4. Pruebas

```bash
# Backend: 16 pruebas de integración.
# Usan H2 en memoria; no requieren PostgreSQL.
./mvnw test

# Frontend: pruebas de la SPA Angular.
cd frontend
npx ng test --watch=false
```

> H2 se usa **solo en tests** (`src/test/resources/application.properties`). La aplicación real siempre usa PostgreSQL.

---

## 5. Ver la base de datos y reiniciarla

### pgAdmin

Abre `http://localhost:5050` y conecta el servidor con los datos de la sección 2.2.

### psql

```bash
psql -U andes -d andes_suites
```

Consultas útiles:

```sql
\dt                                      -- tablas
\d reservas                              -- columnas, FK, CHECK, índices
SELECT id, nombre, precio FROM servicios;
SELECT id, fecha_entrada, fecha_salida, total, estado FROM reservas;
SELECT u.email, COUNT(r.id)
FROM usuarios u LEFT JOIN reservas r ON r.usuario_id = u.id
GROUP BY u.email;
```

### Reiniciar la base desde cero

**Con Docker:**

```bash
docker compose down -v
docker compose up -d
```

**Con PostgreSQL nativo:**

```bash
dropdb -U andes andes_suites
createdb -U andes -O andes andes_suites
```

Luego reinicia el backend: `DataInitializer` vuelve a poblar los datos.

---

## 6. Configuración

Archivo: `src/main/resources/application.properties`.

| Propiedad | Descripción |
|---|---|
| `server.port` | Puerto del backend (`8080`). |
| `spring.datasource.url` | URL JDBC de PostgreSQL; variable `DB_URL`. |
| `spring.datasource.username` | Usuario; variable `DB_USER`. |
| `spring.datasource.password` | Contraseña; variable `DB_PASSWORD`. |
| `spring.jpa.hibernate.ddl-auto` | `update` crea/actualiza tablas. |
| `spring.jpa.open-in-view` | `false`; los DTO se arman dentro de la transacción. |
| `app.jwt.secret` | Clave para firmar JWT. En producción usa variable de entorno. |
| `app.jwt.expiration-ms` | Duración del token (24 h). |

Frontend: `frontend/src/environments/environment.ts`

```ts
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8080/api'
};
```

---

## 7. Estructura del proyecto

```text
sistemaReserva/
├── pom.xml
├── docker-compose.yml              # PostgreSQL + pgAdmin (opcional)
├── src/main/java/sistemaReserva/
│   ├── controller/                 # Endpoints REST
│   ├── service/                    # Lógica de negocio y @Transactional
│   ├── repository/                 # Spring Data JPA + JPQL
│   ├── model/                      # Entidades JPA
│   ├── dto/                        # Contratos JSON
│   ├── security/                   # JWT, filtro y roles
│   ├── exception/                  # Errores uniformes
│   └── config/                     # DataInitializer
├── src/main/resources/application.properties
├── src/test/                       # 16 pruebas; H2 en memoria
├── frontend/src/app/
│   ├── core/                       # Guards, interceptores, modelos, servicios
│   ├── features/                   # Catálogo, auth, reservas, admin, nosotros
│   ├── shared/                     # Navbar y toasts
│   ├── app.routes.ts
│   └── app.config.ts
└── manual/                         # Manual PDF y fuentes
```

---

## 8. Endpoints principales

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| `POST` | `/api/auth/register` | Público | Registra cliente y devuelve JWT. |
| `POST` | `/api/auth/login` | Público | Inicia sesión y devuelve JWT. |
| `GET` | `/api/auth/perfil` | Autenticado | Perfil del usuario. |
| `GET` | `/api/auth/usuarios` | Admin | Lista usuarios. |
| `GET` | `/api/servicios` | Público | Catálogo. |
| `GET` | `/api/servicios/{id}` | Público | Detalle. |
| `GET` | `/api/servicios/buscar` | Público | Filtro por precio, texto o fechas. |
| `GET` | `/api/servicios/{id}/ocupacion` | Público | Rangos ocupados. |
| `POST` | `/api/servicios` | Admin | Crea suite/servicio. |
| `PUT` | `/api/servicios/{id}` | Admin | Actualiza. |
| `DELETE` | `/api/servicios/{id}` | Admin | Elimina si no tiene reservas. |
| `GET` | `/api/categorias` | Público | Categorías. |
| `POST` | `/api/reservas` | Autenticado | Crea reserva. |
| `GET` | `/api/reservas/mis-reservas` | Autenticado | Reservas propias. |
| `GET` | `/api/reservas` | Admin | Todas las reservas. |
| `PUT` | `/api/reservas/{id}/cancelar` | Dueño o Admin | Cancela antes del check-in. |

Errores uniformes:

```json
{ "error": "La suite ya está reservada en el rango de fechas seleccionado. Elige otras fechas." }
```

---

## 9. Reglas de negocio

- La fecha de entrada no puede ser anterior a hoy.
- La fecha de salida debe ser posterior a la entrada.
- Una suite no puede tener dos reservas activas que se crucen.
- El check-out es exclusivo: el día de salida la suite vuelve a estar libre.
- El total se calcula en el backend: `noches × precio`.
- Una reserva cancelada libera las fechas y conserva el historial.
- Solo se cancela antes del check-in, una vez y por el dueño o un admin.
- No se puede borrar un servicio con reservas: se marca como no disponible.
- Un usuario no puede registrarse como `ADMIN` desde el formulario público.
- La validación de solapamiento usa transacción + bloqueo pesimista (`SELECT ... FOR UPDATE`).

---

## 10. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `Connection refused :5432` | PostgreSQL no está corriendo. | Inicia PostgreSQL (`brew services start postgresql@16`, servicio de Windows, o `docker compose up -d` si usas Docker). |
| `password authentication failed` | Usuario/contraseña distintos. | Revisa `DB_USER` / `DB_PASSWORD` o crea el usuario `andes`. |
| `database "andes_suites" does not exist` | Falta crear la base. | `createdb -U andes -O andes andes_suites` o usa Docker. |
| `Port 8080 already in use` | Backend ya corriendo. | `lsof -ti:8080 \| xargs kill` |
| `Port 4200 already in use` | Angular ya corriendo. | `npm start -- --port 4300` |
| `401` en el frontend | Token expirado o ausente. | Vuelve a iniciar sesión. |
| `403` en admin | Usuario sin rol `ADMIN`. | Usa `admin@andessuites.com`. |
| `409` al reservar | La suite ya está ocupada. | Elige otras fechas; es el comportamiento correcto. |
| pgAdmin no ve tablas | Host/base incorrectos. | Host `localhost`, puerto `5432`, BD `andes_suites`. |
| Datos de pruebas anteriores | BD con datos viejos. | Reinicia la base y arranca el backend para repoblar. |

---

## 11. Tecnologías

**Backend:** Spring Boot 4, Spring MVC, Spring Security + JWT, Spring Data JPA/Hibernate, Bean Validation, PostgreSQL 16, Maven.

**Frontend:** Angular 21 standalone, TypeScript, Reactive Forms, Signals, HttpClient e interceptores funcionales, guards, CSS responsive.

**Pruebas:** JUnit + Spring Boot Test (H2 en memoria para tests).

---

## 12. Exposición en 10 minutos

| Parte | Quién | Tiempo | Peso | Tema |
|---|---|---|---|---|
| 1 | Cruz | 3 min | 3/10 | PostgreSQL, modelo, entidades JPA y repositorios. |
| 2 | Sebastián | 3 min (2 lógica + 1 código) | 3/10 | Lógica de negocio + REST/CRUD/DTO; Angular como apoyo. |
| 3 | Luis | 4 min | 4/10 | ReservaService, solapamiento, lock, transacción y cierre. |

**Total:** 2 min de lógica de negocio (Sebastián, al inicio) + 8 min de código (Cruz 3 + Sebastián 1 + Luis 4) = 10 min.

El manual PDF incluye el guion minuto a minuto, las frases de transición, el plan B y 48 preguntas probables.
