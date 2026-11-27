# Sistema de Reservas — Andes Suites

Aplicación web para la gestión de reservas hoteleras, desarrollada con **Spring Boot** (backend REST) y **Angular** (frontend SPA).

El sistema permite consultar suites y servicios, filtrar por precio, registrar usuarios, reservar con validación de fechas y disponibilidad, cancelar reservas y administrar el catálogo desde un panel con roles.

> **Documentación de estudio:** [`GUIA_EXPOSICION.md`](GUIA_EXPOSICION.md) explica el código por capas, PostgreSQL, JPA, REST y Angular, con un guion de demo y 48 preguntas probables.
>
> **Manual de exposición (PDF):** [`manual/Manual_Exposicion_AndesSuites.pdf`](manual/Manual_Exposicion_AndesSuites.pdf). Incluye diagramas, tablas, capturas, fragmentos reales del código con archivo y línea, reparto de la presentación en tres partes y banco de preguntas.
>
> Para regenerarlo después de cambiar el código: `python3 manual/build_manual.py` (requiere PyMuPDF, Pillow y Microsoft Edge; ver `manual/README.md`).

---

## Requisitos previos

| Herramienta | Versión mínima |
|---|---|
| Java (JDK) | 17 |
| Maven | Incluido (`mvnw`) |
| Node.js | 18+ |
| npm | 9+ |
| Angular CLI | 21+ |
| Docker Desktop | Recomendado (PostgreSQL + pgAdmin) |

> También puedes usar un PostgreSQL nativo. En ese caso crea la base `andes_suites` y ajusta `DB_URL`, `DB_USER` y `DB_PASSWORD` (ver sección Configuración).

---

## Estructura del proyecto

```
sistemaReserva/
├── src/                                  # Backend Spring Boot
│   └── main/java/sistemaReserva/
│       ├── controller/                   # Endpoints REST
│       ├── service/                      # Lógica de negocio
│       ├── repository/                   # Acceso a datos (JPA + JPQL)
│       ├── model/                        # Entidades JPA
│       ├── dto/                          # Objetos de transferencia
│       ├── security/                     # JWT, filtros y roles
│       ├── exception/                    # Manejo global de errores
│       └── config/                       # Datos iniciales
├── frontend/                             # Frontend Angular 21
│   └── src/
│       ├── app/
│       │   ├── core/                     # Modelos, servicios, guards, interceptores y validadores
│       │   ├── shared/                   # Navbar y notificaciones reutilizables
│       │   ├── features/                 # Catálogo, autenticación, reservas y admin
│       │   ├── app.routes.ts             # Rutas con lazy loading y guards
│       │   └── app.config.ts             # Providers globales
│       ├── environments/                 # URL centralizada de la API
│       └── styles.css                    # Sistema de diseño global
└── pom.xml
```

---

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/luisdev20/reserva-hotel.git
cd reserva-hotel
```

### 2. Levantar PostgreSQL y pgAdmin

Con Docker Desktop abierto, desde la raíz del proyecto:

```bash
docker compose up -d
```

Esto inicia dos contenedores:

| Servicio | URL / puerto | Credenciales |
|---|---|---|
| PostgreSQL | `localhost:5432` | BD `andes_suites`, usuario `andes`, contraseña `andes123` |
| pgAdmin | `http://localhost:5050` | `admin@andessuites.com` / `admin123` |

Para ver las tablas en pgAdmin: **Add New Server** → pestaña *Connection* → host `postgres` (nombre del servicio dentro de la red Docker), puerto `5432`, base `andes_suites`, usuario `andes`, contraseña `andes123`.

También puedes consultar por terminal:

```bash
docker exec -it andes-suites-postgres psql -U andes -d andes_suites
# dentro de psql: \dt   \d reservas   SELECT * FROM servicios;
```

> Los datos se conservan en el volumen `andes_suites_data`. Para reiniciar la base desde cero: `docker compose down -v && docker compose up -d`.

### 3. Ejecutar el backend (Spring Boot)

```bash
./mvnw spring-boot:run
```

El servidor arranca en `http://localhost:8080`.

> Hibernate crea/actualiza las tablas automáticamente (`ddl-auto=update`) y `DataInitializer` carga las categorías, suites, usuarios y una reserva de ejemplo. Si la base ya tiene datos, no los duplica.

### 4. Ejecutar el frontend (Angular)

En una segunda terminal:

```bash
cd frontend
npm install
npm start
```

La aplicación queda disponible en `http://localhost:4200`.

### 5. Ejecutar las pruebas

```bash
# Backend (16 pruebas de integración; usan H2 en memoria y no requieren PostgreSQL)
./mvnw test

# Frontend (pruebas de la aplicación Angular)
cd frontend
npx ng test --watch=false
```

---

## Configuración

El backend se configura en `src/main/resources/application.properties`.

| Propiedad | Descripción |
|---|---|
| `server.port` | Puerto del backend (default: `8080`) |
| `spring.datasource.url` | URL JDBC de PostgreSQL; se puede sobreescribir con `DB_URL` |
| `spring.datasource.username` | Usuario de la BD; variable `DB_USER` |
| `spring.datasource.password` | Contraseña de la BD; variable `DB_PASSWORD` |
| `spring.jpa.hibernate.ddl-auto` | `update` crea/actualiza tablas automáticamente |
| `app.jwt.secret` | Clave secreta para firmar tokens JWT |
| `app.jwt.expiration-ms` | Duración del token en milisegundos |

Ejemplo con variables de entorno:

```bash
DB_URL=jdbc:postgresql://localhost:5432/andes_suites \
DB_USER=andes \
DB_PASSWORD=andes123 \
./mvnw spring-boot:run
```

El frontend centraliza la URL del backend en `frontend/src/environments/environment.ts`:

```ts
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8080/api'
};
```

> **No compartas** el valor real de `app.jwt.secret` en repositorios públicos. En producción, usa variables de entorno.

### ¿Por qué las pruebas usan H2?

`src/test/resources/application.properties` configura H2 en memoria solo para `mvnw test`. Así las 16 pruebas corren en cualquier equipo sin exigir un PostgreSQL activo. La aplicación real siempre usa PostgreSQL mediante `src/main/resources/application.properties`.

---

## Credenciales de prueba (solo desarrollo)

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@andessuites.com` | `admin123` |
| Cliente | `cliente@andessuites.com` | `cliente123` |

> Estas cuentas se crean automáticamente al iniciar el backend. **No usar en producción.**

---

## Rutas del frontend

| Ruta | Componente | Acceso |
|---|---|---|
| `/` | Catálogo de suites | Público |
| `/nosotros` | Historia de la fundadora y del hotel | Público |
| `/login` | Inicio de sesión | Solo visitantes |
| `/registro` | Registro de cliente | Solo visitantes |
| `/mis-reservas` | Reservas del cliente | Sesión activa |
| `/admin` | Panel administrativo | Solo `ADMIN` |
| `**` | Página no encontrada | Público |

Las rutas usan **lazy loading**, títulos por página y guards (`authGuard`, `adminGuard`, `guestGuard`).

---

## Endpoints principales

| Método | Ruta | Descripción | Acceso |
|---|---|---|---|
| `POST` | `/api/auth/register` | Registrar usuario | Público |
| `POST` | `/api/auth/login` | Iniciar sesión | Público |
| `GET` | `/api/auth/perfil` | Perfil del usuario autenticado | Sesión |
| `GET` | `/api/auth/usuarios` | Listar usuarios | Admin |
| `GET` | `/api/servicios` | Listar suites/servicios | Público |
| `GET` | `/api/servicios/buscar?precioMax={n}` | Filtrar por precio (JPQL) | Público |
| `GET` | `/api/servicios/buscar?fechaEntrada={f}&fechaSalida={f}&precioMax={n}` | Suites libres en un rango de fechas | Público |
| `GET` | `/api/servicios/{id}/ocupacion` | Rangos ocupados para el calendario | Público |
| `GET` | `/api/servicios/{id}` | Detalle de un servicio | Público |
| `POST` | `/api/servicios` | Crear servicio | Admin |
| `PUT` | `/api/servicios/{id}` | Actualizar servicio | Admin |
| `DELETE` | `/api/servicios/{id}` | Eliminar servicio | Admin |
| `GET` | `/api/categorias` | Listar categorías | Público |
| `POST` | `/api/reservas` | Crear reserva | Sesión |
| `GET` | `/api/reservas/mis-reservas` | Reservas propias | Sesión |
| `GET` | `/api/reservas` | Todas las reservas | Admin |
| `PUT` | `/api/reservas/{id}/cancelar` | Cancelar reserva | Dueño o admin |

### Reglas de negocio de las reservas

- La fecha de entrada no puede ser anterior a hoy.
- La fecha de salida debe ser posterior a la entrada.
- No se permite reservar una suite que se cruce con otra reserva activa (control de sobreventa).
- Una reserva cancelada libera el rango de fechas.
- No se puede cancelar dos veces la misma reserva.
- Solo se puede cancelar antes del día de check-in.
- El total se calcula en el backend: `noches × precio de la suite`.
- Un servicio con reservas asociadas no se puede eliminar; se debe marcar como no disponible.
- No se permiten dos servicios con el mismo nombre.
- El registro público siempre crea usuarios con rol `CLIENTE`.
- La validación de solapamiento usa un bloqueo pesimista (`SELECT ... FOR UPDATE`) para evitar sobreventa con peticiones simultáneas.

Además de Bean Validation, PostgreSQL aplica restricciones propias: `UNIQUE` en email y categoría, `NOT NULL`, claves foráneas y `CHECK` para fechas, precios, capacidad y estados.

Los errores se devuelven como JSON uniforme:

```json
{ "error": "La suite ya está reservada en el rango de fechas seleccionado. Elige otras fechas." }
```

Las respuestas de seguridad también son JSON: `401` para sesión ausente o expirada y `403` para permisos insuficientes.

### Flujo de reserva en el frontend

1. El catálogo permite filtrar por rango de fechas y precio máximo.
2. Al abrir una suite, el calendario consulta `/api/servicios/{id}/ocupacion` y bloquea los días ya reservados.
3. El cliente elige entrada y salida; el panel izquierdo muestra noches, subtotal y total.
4. Se simula una pasarela de pago (no se guardan datos de tarjeta).
5. Recién al confirmar el pago simulado se crea la reserva en el backend, que vuelve a validar el solapamiento.
6. La pantalla final muestra el código de reserva y el acceso a “Mis reservas”.

---

## Tecnologías utilizadas

**Backend**
- Spring Boot 4
- Spring Security + JWT
- Spring Data JPA / Hibernate
- Bean Validation
- PostgreSQL 16
- Hibernate / Spring Data JPA
- Docker Compose (PostgreSQL + pgAdmin)

**Frontend**
- Angular 21 con componentes standalone
- TypeScript
- Reactive Forms
- Signals
- HttpClient + interceptores funcionales
- CSS personalizado responsive

---

## Ver la base de datos (pgAdmin / psql)

**pgAdmin:** `http://localhost:5050` → usuario `admin@andessuites.com`, contraseña `admin123`. Al registrar el servidor usa host `postgres` (si pgAdmin corre en Docker) o `localhost` (si usas pgAdmin Desktop).

**psql:**

```bash
docker exec -it andes-suites-postgres psql -U andes -d andes_suites
```

Consultas útiles para la exposición:

```sql
\dt                                              -- tablas
\d reservas                                      -- columnas, índices y constraints
SELECT id, nombre, precio FROM servicios;
SELECT id, fecha_entrada, fecha_salida, total, estado FROM reservas;
SELECT u.email, COUNT(r.id) FROM usuarios u LEFT JOIN reservas r ON r.usuario_id = u.id GROUP BY u.email;
```
