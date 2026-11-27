# Guía de estudio y exposición — Andes Suites

Esta guía explica el proyecto **con el código real** y está organizada por los temas que evalúa tu profesor: Spring Boot (CRUD), JPA, PostgreSQL, REST y Angular. Al final incluye un guion de demo y 48 preguntas probables con respuestas cortas.

---

## 0. Puesta en marcha (3 terminales)

```bash
# Terminal 1 — Base de datos
docker compose up -d

# Terminal 2 — Backend
./mvnw spring-boot:run

# Terminal 3 — Frontend
cd frontend
npm install
npm start
```

| Recurso | URL | Credenciales |
|---|---|---|
| Frontend | http://localhost:4200 | `admin@andessuites.com` / `admin123` |
| API REST | http://localhost:8080/api | — |
| pgAdmin | http://localhost:5050 | `admin@andessuites.com` / `admin123` |
| PostgreSQL | localhost:5432 | BD `andes_suites`, usuario `andes`, contraseña `andes123` |

En pgAdmin, al registrar el servidor usa host **`postgres`** (es el nombre del servicio dentro de la red Docker), puerto `5432`.

Pruebas:

```bash
./mvnw test          # 16 pruebas, usan H2 en memoria
```

Para reiniciar la base desde cero:

```bash
docker compose down -v
docker compose up -d
```

---

## 1. Arquitectura en 30 segundos

```
Angular 21 (SPA)
  Componentes + Reactive Forms + Signals
  AuthService / ReservaService (HttpClient)
  Interceptores: agregan JWT y traducen errores
        │  HTTP/JSON + Bearer token
        ▼
Spring Boot 4 (API REST)
  Controller  → recibe HTTP, valida con @Valid
  Service     → reglas de negocio + @Transactional
  Repository  → Spring Data JPA / JPQL
  Entity      → tablas de PostgreSQL
        │  JDBC
        ▼
PostgreSQL 16 (Docker)
  Tablas, PK, FK, UNIQUE, CHECK, índices
```

**Idea clave para decir en clase:** cada capa tiene una responsabilidad. El controlador no sabe SQL, el repositorio no sabe HTTP y el frontend no decide reglas críticas; solo las anticipa para mejorar la experiencia.

---

## 2. Flujo completo de una petición

### Login

1. `LoginComponent` construye un formulario reactivo y llama a `AuthService.login()`.
2. `AuthService` hace `POST /api/auth/login`.
3. `AuthController.login()` recibe un `LoginRequestDTO` con `@Valid`.
4. `UsuarioService.login()` busca por email con `findByEmail`, compara la contraseña con BCrypt y genera un JWT con `JwtUtil`.
5. El frontend guarda el token en `localStorage` y actualiza el signal `usuario`.
6. En cada petición posterior, `authInterceptor` agrega `Authorization: Bearer <token>`.

### Reserva

1. El catálogo pide las suites y, al abrir una, sus fechas ocupadas (`/api/servicios/{id}/ocupacion`).
2. El calendario bloquea días pasados y ocupados; el cliente elige entrada y salida.
3. El wizard simula el pago y llama a `POST /api/reservas`.
4. `ReservaController` valida el DTO y obtiene el email del `SecurityContext`.
5. `ReservaService.crearReserva()`:
   - valida fechas,
   - bloquea la fila de la suite con `findByIdParaReservar` (`SELECT ... FOR UPDATE`),
   - cuenta reservas solapadas,
   - calcula `noches × precio`,
   - guarda la reserva.
6. PostgreSQL aplica sus propias restricciones (`CHECK`, `FK`, `NOT NULL`).
7. La respuesta es un `ReservaResponseDTO` (nunca la entidad completa).
8. Angular muestra el código `AND-0001` y refresca “Mis reservas”.

---

## 3. Spring Boot y el CRUD

### 3.1 Anotaciones que debes saber

| Anotación | Qué hace | Dónde está en el proyecto |
|---|---|---|
| `@SpringBootApplication` | Activa autoconfiguración, componentes y configuración | `SistemaReservaApplication` |
| `@RestController` | Marca una clase como controlador REST; cada método devuelve JSON | `controller/*` |
| `@RequestMapping` | Prefijo de ruta del controlador | `/api/servicios`, `/api/reservas` |
| `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping` | Asocian métodos HTTP | Controladores |
| `@RequestBody` | Convierte el JSON de entrada en un DTO | `crear(@Valid @RequestBody ...)` |
| `@PathVariable` | Toma un valor de la URL (`/servicios/{id}`) | `obtenerPorId`, `cancelar` |
| `@RequestParam` | Toma un query param (`?precioMax=400`) | `ServicioController.buscar` |
| `@Valid` | Dispara Bean Validation sobre el DTO | Crear/actualizar |
| `@Service` | Marca la capa de lógica de negocio | `service/*` |
| `@Repository` | Marca la capa de acceso a datos | `repository/*` |
| `@Autowired` | Inyección de dependencias | Servicios y controladores |
| `@Transactional` | Agrupa operaciones en una transacción | Servicios |
| `@RestControllerAdvice` | Manejo global de excepciones | `GlobalExceptionHandler` |
| `@Configuration` + `@Bean` | Define configuración manual | `SecurityConfig` |

### 3.2 CRUD de servicios (ejemplo completo)

**Crear** — `POST /api/servicios`

```java
@PostMapping
public ResponseEntity<?> crear(@Valid @RequestBody ServicioDTO dto) {
    try {
        ServicioDTO creado = servicioService.crear(dto);
        return ResponseEntity.status(HttpStatus.CREATED).body(creado);
    } catch (IllegalArgumentException e) {
        return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
    }
}
```

**Leer** — `GET /api/servicios` y `GET /api/servicios/{id}`

```java
@GetMapping
public ResponseEntity<List<ServicioDTO>> listar(
        @RequestParam(required = false, defaultValue = "false") boolean soloDisponibles) {
    return ResponseEntity.ok(soloDisponibles
            ? servicioService.listarDisponibles()
            : servicioService.listarTodos());
}
```

**Actualizar** — `PUT /api/servicios/{id}`

```java
@PutMapping("/{id}")
public ResponseEntity<?> actualizar(@PathVariable Long id, @Valid @RequestBody ServicioDTO dto) {
    return ResponseEntity.ok(servicioService.actualizar(id, dto));
}
```

**Eliminar** — `DELETE /api/servicios/{id}`. Antes de borrar, el servicio verifica que no existan reservas asociadas; si existen, responde `409 Conflict`.

**¿Dónde está el CRUD de reservas?** No hay un CRUD completo a propósito: una reserva se crea, se lista y se cancela (no se edita ni se borra). Eso protege el historial. Esta es una buena respuesta si preguntan “¿por qué no hay PUT/DELETE de reservas?”.

### 3.3 Inyección de dependencias

Spring crea los objetos (`beans`) y los entrega donde se necesitan. En el proyecto se usa inyección por campo:

```java
@Autowired
private ReservaRepository reservaRepository;
```

La buena práctica moderna es inyección por constructor, pero el efecto es el mismo: el servicio no instancia el repositorio con `new`, lo recibe. Eso permite probar y cambiar implementaciones.

### 3.4 `@Transactional`

Se usa en operaciones que leen y escriben varias cosas:

```java
@Transactional
public ReservaResponseDTO crearReserva(String userEmail, ReservaDTO dto) { ... }
```

Si ocurre una excepción no controlada, Spring hace **rollback**. En `crearReserva` es indispensable porque el bloqueo pesimista y el `INSERT` deben vivir en la misma transacción. Las consultas usan `@Transactional(readOnly = true)` como optimización.

### 3.5 Validación y errores

- Los DTO usan Bean Validation: `@NotBlank`, `@Email`, `@Size`, `@Positive`, `@Future`, `@FutureOrPresent`, `@Min`, `@Max`.
- `@Valid` en el controlador dispara las validaciones.
- `GlobalExceptionHandler` convierte errores en un JSON uniforme:

```json
{ "error": "telefono: El teléfono debe tener exactamente 9 dígitos" }
```

- También maneja `DataIntegrityViolationException` (restricciones de PostgreSQL), `IllegalStateException` (conflictos de negocio) y `HttpMessageNotReadableException` (JSON o fechas mal formadas).

---

## 4. JPA e Hibernate

### 4.1 JPA vs Hibernate

- **JPA** es la especificación (las anotaciones y el contrato).
- **Hibernate** es la implementación que genera el SQL.
- **Spring Data JPA** es la capa que crea repositorios automáticamente.

En el `pom.xml`: `spring-boot-starter-data-jpa` trae Spring Data JPA + Hibernate.

### 4.2 Entidades y relaciones

| Entidad | Tabla | Relaciones |
|---|---|---|
| `Usuario` | `usuarios` | — |
| `Categoria` | `categorias` | — |
| `Servicio` | `servicios` | `ManyToOne` → `Categoria` |
| `Reserva` | `reservas` | `ManyToOne` → `Usuario` y `Servicio` |

```java
@Entity
@Table(name = "reservas")
@Check(constraints = "fecha_salida > fecha_entrada AND total >= 0 ...")
public class Reserva {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "usuario_id", nullable = false)
    private Usuario usuario;
}
```

**¿Por qué `ManyToOne` y no `OneToMany`?** Porque el modelo se navega desde la reserva hacia el usuario y el servicio. No se necesita una colección de reservas dentro de `Usuario`; si se necesitara, se agregaría `OneToMany(mappedBy = "usuario")`. Evitamos relaciones bidireccionales innecesarias.

`GenerationType.IDENTITY` corresponde a `bigint generated by default as identity` en PostgreSQL.

### 4.3 `LAZY` vs `EAGER`

- `LAZY`: Hibernate carga la relación solo cuando se accede.
- `EAGER`: la carga siempre, aunque no se use.

En el proyecto las relaciones son `LAZY` y `spring.jpa.open-in-view=false`. Por eso los DTO se construyen **dentro** del método `@Transactional`; si se construyeran después, Hibernate lanzaría `LazyInitializationException`.

**Ventaja:** se evitan consultas innecesarias.
**Cuidado:** al listar muchas reservas se puede producir el problema **N+1** (una consulta por cada usuario/servicio). Mejora futura: `JOIN FETCH` o `@EntityGraph`.

### 4.4 Repositorios

`JpaRepository<T, ID>` ya ofrece `save`, `findAll`, `findById`, `deleteById`, `existsById`, `count`.

Consultas derivadas (Spring genera el SQL por el nombre):

```java
Optional<Usuario> findByEmail(String email);
boolean existsByEmail(String email);
List<Servicio> findByDisponibleTrue();
boolean existsByServicioId(Long servicioId);
```

Consultas JPQL (se escriben sobre entidades, no sobre tablas):

```java
@Query("""
    SELECT COUNT(r) FROM Reserva r
    WHERE r.servicio.id = :servicioId
      AND r.estado <> 'CANCELADA'
      AND r.fechaEntrada < :fechaSalida
      AND r.fechaSalida > :fechaEntrada
""")
long contarReservasSolapadas(...);
```

**Lógica del solapamiento:** dos rangos se cruzan si la entrada existente es anterior a la salida nueva **y** la salida existente es posterior a la entrada nueva. El check-out es exclusivo: si una reserva termina el día 10, otra puede empezar el 10.

### 4.5 Bloqueo pesimista (prevención de sobreventa real)

```java
@Lock(LockModeType.PESSIMISTIC_WRITE)
@Query("SELECT s FROM Servicio s WHERE s.id = :id")
Optional<Servicio> findByIdParaReservar(@Param("id") Long id);
```

En PostgreSQL genera `SELECT ... FOR UPDATE`. Si dos clientes intentan reservar la misma suite al mismo tiempo, la segunda transacción espera a que la primera termine y luego vuelve a contar solapamientos. Sin el bloqueo, ambas podrían leer “0 reservas” y ambas insertar.

### 4.6 Índices y restricciones

```java
@Table(indexes = {
    @Index(name = "idx_reserva_servicio_fechas",
           columnList = "servicio_id, fecha_entrada, fecha_salida")
})
@Check(constraints = "fecha_salida > fecha_entrada AND total >= 0")
```

- El índice acelera la consulta de solapamiento.
- `@Check` se convierte en una restricción real de PostgreSQL.
- `@UniqueConstraint` genera `uk_usuario_email`, `uk_categoria_nombre` y `uk_servicio_nombre`.
- `nullable = false` genera `NOT NULL`.
- `@JoinColumn` genera claves foráneas.

### 4.7 `ddl-auto`

`spring.jpa.hibernate.ddl-auto=update` crea y actualiza tablas automáticamente. Es cómodo para desarrollo y exposición. En producción se usa **Flyway/Liquibase** con `ddl-auto=validate` para tener migraciones versionadas y reproducibles.

---

## 5. PostgreSQL

### 5.1 ¿Qué hay en Docker?

`docker-compose.yml` define:

- `postgres`: imagen `postgres:16-alpine`, volumen persistente, healthcheck.
- `pgadmin`: interfaz web para ver tablas y ejecutar SQL.

PostgreSQL guarda los datos en el volumen `andes_suites_data`, por eso **no se pierden** al reiniciar. `DataInitializer` solo inserta si las tablas están vacías.

### 5.2 Conexión desde Spring Boot

`src/main/resources/application.properties`:

```properties
spring.datasource.url=${DB_URL:jdbc:postgresql://localhost:5432/andes_suites}
spring.datasource.username=${DB_USER:andes}
spring.datasource.password=${DB_PASSWORD:andes123}
spring.datasource.driver-class-name=org.postgresql.Driver
spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false
```

`${VARIABLE:valor}` permite sobreescribir con variables de entorno sin cambiar el código.

### 5.3 Esquema generado

Puedes demostrarlo en vivo:

```bash
docker exec -it andes-suites-postgres psql -U andes -d andes_suites
```

```sql
\dt
\d reservas
\d usuarios
SELECT id, nombre, precio FROM servicios;
SELECT id, fecha_entrada, fecha_salida, total, estado FROM reservas;
```

En `\d reservas` se ven:

- `bigint generated by default as identity` (ID),
- `date` para fechas,
- `double precision` para el total,
- `character varying(20)` para el estado,
- índices `idx_reserva_servicio_fechas` y `idx_reserva_usuario`,
- `CHECK` de fechas/estado/total,
- claves foráneas `fk_reserva_servicio` y `fk_reserva_usuario`.

En `\d usuarios` y `\d servicios` se ven las restricciones `uk_usuario_email` y `uk_servicio_nombre`.

### 5.4 PostgreSQL vs H2 vs MySQL

| Aspecto | PostgreSQL | H2 | MySQL |
|---|---|---|---|
| Uso en el proyecto | Producción/desarrollo real | Solo pruebas | — |
| Restricciones `CHECK` | Sí, completas | Parciales | Según versión |
| Bloqueo `FOR UPDATE` | Sí | Simulado | Sí |
| Persistencia | Volumen Docker | Memoria | Disco |
| Tipos avanzados | JSONB, arrays, UUID, etc. | Limitados | Limitados |

**Respuesta corta:** “Usé PostgreSQL porque es el motor real, permite restricciones y bloqueos que H2 no representa con fidelidad; H2 queda solo para tests rápidos”.

### 5.5 Transacciones y ACID

- **Atomicidad:** reserva + bloqueo se confirman o se revierten juntos.
- **Consistencia:** `CHECK`, `FK`, `NOT NULL`, `UNIQUE`.
- **Aislamiento:** PostgreSQL usa `READ COMMITTED` por defecto; el bloqueo pesimista cubre la carrera crítica.
- **Durabilidad:** los datos quedan en el volumen.

### 5.6 Prueba didáctica de una restricción

```sql
-- Falla a propósito: la salida no puede ser anterior a la entrada
INSERT INTO reservas (estado, fecha_creacion, fecha_entrada, fecha_salida, total, servicio_id, usuario_id)
VALUES ('CONFIRMADA', now(), '2026-12-20', '2026-12-18', 100, 1, 1);
```

PostgreSQL responde con un error de `reservas_check`. Eso demuestra que la validación no depende solo de Angular ni de Java.

---

## 6. REST

### 6.1 Principios aplicados

- Recursos identificados por URL: `/api/servicios`, `/api/reservas`.
- Verbos HTTP con significado: GET lee, POST crea, PUT actualiza, DELETE elimina.
- JSON como formato de intercambio.
- Sin estado en el servidor: cada petición lleva su JWT.
- Códigos HTTP coherentes.
- DTOs para no exponer entidades ni contraseñas.

### 6.2 Endpoints

| Método | Ruta | Acceso | Respuesta |
|---|---|---|---|
| POST | `/api/auth/register` | Público | 201 + token |
| POST | `/api/auth/login` | Público | 200 + token |
| GET | `/api/auth/perfil` | Autenticado | 200 |
| GET | `/api/auth/usuarios` | Admin | 200 |
| GET | `/api/servicios` | Público | 200 |
| GET | `/api/servicios/{id}` | Público | 200 / 404 |
| GET | `/api/servicios/buscar` | Público | 200 / 400 |
| GET | `/api/servicios/{id}/ocupacion` | Público | 200 |
| POST | `/api/servicios` | Admin | 201 / 400 |
| PUT | `/api/servicios/{id}` | Admin | 200 / 400 |
| DELETE | `/api/servicios/{id}` | Admin | 200 / 404 / 409 |
| GET | `/api/categorias` | Público | 200 |
| POST | `/api/reservas` | Autenticado | 201 / 400 / 409 |
| GET | `/api/reservas/mis-reservas` | Autenticado | 200 |
| GET | `/api/reservas` | Admin | 200 |
| PUT | `/api/reservas/{id}/cancelar` | Dueño o Admin | 200 / 403 / 404 / 409 |

### 6.3 Códigos HTTP

| Código | Significado en el proyecto |
|---|---|
| 200 | Consulta o actualización correcta |
| 201 | Recurso creado (usuario, servicio, reserva) |
| 400 | Datos inválidos (Bean Validation, fechas, formato) |
| 401 | Falta token o expiró |
| 403 | Token válido pero sin permisos (cliente en zona admin) |
| 404 | Recurso inexistente |
| 409 | Conflicto: suite ocupada, reserva ya cancelada, servicio con reservas |

### 6.4 JWT

1. Al hacer login, `JwtUtil.generarToken(email, rol)` firma un token HS256 con expiración de 24 h.
2. El token tiene `sub` (email) y claim `rol`.
3. El frontend lo guarda en `localStorage`.
4. `JwtAuthenticationFilter` lee `Authorization`, valida la firma y coloca la autenticación en el `SecurityContext`.
5. `SecurityConfig` autoriza por ruta y rol.
6. Si el token expira, la API responde `401` y el interceptor de Angular cierra sesión y redirige al login.

**Autenticación vs autorización:** autenticación = “quién eres” (login/JWT); autorización = “qué puedes hacer” (`hasRole('ADMIN')`, guards).

### 6.5 CORS y CSRF

- CORS se configura en `SecurityConfig` para permitir `localhost:4200`.
- CSRF está deshabilitado porque la API es stateless y usa JWT, no cookies de sesión.
- `SessionCreationPolicy.STATELESS` evita sesiones HTTP.

### 6.6 Ejemplo con curl

```bash
TOKEN=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"cliente@andessuites.com","password":"cliente123"}' \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')

curl -X POST http://localhost:8080/api/reservas \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"servicioId":1,"fechaEntrada":"2026-12-10","fechaSalida":"2026-12-12"}'
```

---

## 7. Angular

### 7.1 Standalone y configuración

No hay `NgModules`. Cada componente declara sus imports y se carga con `loadComponent`. `app.config.ts` registra router, HttpClient e interceptores:

```ts
provideHttpClient(withInterceptors([authInterceptor, errorInterceptor]))
```

### 7.2 Rutas, lazy loading y guards

- `app.routes.ts` usa `loadComponent: () => import(...)`.
- `authGuard`: exige sesión; guarda `returnUrl`.
- `adminGuard`: exige rol `ADMIN`.
- `guestGuard`: impide volver a login/registro si ya hay sesión.
- `**` redirige a la página 404.

**¿Por qué guards si el backend ya protege?** Los guards mejoran la experiencia (evitan mostrar pantallas vacías y redirigen), pero la seguridad real está en Spring Security. Nunca se confía solo en el frontend.

### 7.3 Signals

```ts
readonly usuario = signal<AuthResponse | null>(null);
readonly isAdmin = computed(() => this.usuario()?.rol === 'ADMIN');
```

`signal` guarda estado reactivo; `computed` deriva valores. Cuando cambia la sesión, la navbar y los guards reaccionan sin recargar.

### 7.4 Formularios reactivos y validaciones

- `FormBuilder` + `ReactiveFormsModule`.
- Validadores síncronos: `required`, `email`, `minLength`, `maxLength`, `pattern`.
- Validadores personalizados:
  - `passwordsIgualesValidator`: compara password y confirmación a nivel de grupo.
  - `rangoFechasValidator`: entrada no pasada y salida posterior.
- El HTML muestra errores con `@if` y `hasError(...)`.
- El botón se deshabilita durante el envío para evitar doble clic.

### 7.5 Servicios e interceptores

- `AuthService`: login, registro, sesión, `isAdmin`, `listarUsuarios`.
- `ReservaService`: catálogo, disponibilidad, CRUD de servicios y reservas.
- `authInterceptor`: agrega el token salvo en login/registro.
- `errorInterceptor`: traduce `HttpErrorResponse` a un `Error` con mensaje en español; en `401` cierra sesión.

### 7.6 Calendario y disponibilidad

`DateRangeCalendarComponent` recibe los rangos ocupados con `input()`, calcula los 42 días del mes y bloquea:

```ts
pasado: iso < this.hoyISO
ocupado: rango.fechaEntrada <= iso && iso < rango.fechaSalida
```

El check-out es exclusivo: el día de salida vuelve a estar libre. Al elegir un rango, valida que no incluya días ocupados antes de emitirlo.

### 7.7 Flujo de datos

```
Componente → Servicio Angular → HttpClient → Interceptor JWT
   → Controller → Service → Repository → PostgreSQL
   ← DTO JSON ← Controller ← Service ← Repository
Componente actualiza signals y la vista se re-renderiza
```

---

## 8. Matriz de validaciones

| Regla | Frontend | Backend | PostgreSQL |
|---|---|---|---|
| Email obligatorio y formato | `required`, `email` | `@NotBlank`, `@Email` | `NOT NULL`, `UNIQUE` |
| Email único | — | `existsByEmail` | `UNIQUE` |
| Contraseña 6–72 | `minLength`, `maxLength` | `@Size` | `varchar(100)` (hash) |
| Nombre solo letras 2–60 | `pattern`, `maxLength` | `@Pattern`, `@Size` | `varchar(60)`, `NOT NULL` |
| Teléfono 9 dígitos | `pattern`, `maxLength` | `@Pattern` | `varchar(15)` |
| Entrada no pasada | validador de fechas | `@FutureOrPresent` + servicio | `CHECK` |
| Salida > entrada | validador de fechas | servicio | `CHECK` |
| Sin sobreventa | calendario bloquea | consulta + lock pesimista | índice + transacción |
| Precio > 0 | `min(1)` | `@Positive` | `CHECK` |
| Capacidad 1–20 | `min`, `max` | `@Min`, `@Max` | `CHECK` |
| Notas ≤ 500 | `maxLength(250)` | `@Size(max=500)` | `varchar(500)` |
| Cancelar solo antes del check-in | botón/confirmación | regla en servicio | — |
| No borrar servicio con reservas | — | `existsByServicioId` | `FK` |

**Mensaje para el profesor:** “Valido en tres niveles: Angular para UX, Bean Validation/servicio para la API y PostgreSQL como última barrera de integridad. Nunca confío solo en el frontend”.

---

## 9. Guion de demo (10–12 minutos)

### Minuto 0–1: contexto
“Andes Suites es una SPA Angular con API REST en Spring Boot y PostgreSQL. Permite catálogo, disponibilidad por fechas, reservas, cancelación y panel admin con roles.”

### Minuto 1–3: arquitectura
Muestra el árbol de paquetes `controller/service/repository/model/dto`, explica el flujo y que los DTO evitan exponer entidades y contraseñas.

### Minuto 3–5: PostgreSQL
Abre pgAdmin o psql:
- `\dt` → 4 tablas.
- `\d reservas` → PK, FK, índices, `CHECK`.
- `SELECT * FROM servicios;`
- Muestra que el backend usa `ddl-auto=update` y que los datos persisten.

### Minuto 5–7: CRUD y JPA
En Postman o en el panel admin:
- Lista servicios (`GET`).
- Crea una suite (`POST`, rol ADMIN).
- Edita el precio (`PUT`).
- Intenta borrar una suite con reservas → `409`.
- Explica `JpaRepository`, consultas derivadas y JPQL.

### Minuto 7–9: reserva y sobreventa
- Como cliente, reserva una suite en fechas libres.
- Intenta reservar la misma suite en fechas cruzadas → `409` con mensaje.
- Explica el `SELECT ... FOR UPDATE` y la consulta de solapamiento.
- Cancela antes del check-in → estado `CANCELADA` y fechas liberadas.

### Minuto 9–11: Angular
- Muestra el formulario de registro y sus errores.
- Enseña `authInterceptor`, `adminGuard` y el calendario bloqueando días.
- Explica signals + reactive forms.

### Minuto 11–12: cierre
“La seguridad está en el backend; el frontend mejora la experiencia. La base de datos refuerza la integridad. Como mejoras: Flyway, BigDecimal para dinero, refresh tokens y pruebas de componentes.”

---

## 10. 48 preguntas probables (con respuesta corta)

### Spring Boot

1. **¿Qué es Spring Boot?** Un framework que simplifica Spring con autoconfiguración, servidor embebido y dependencias starter.
2. **¿Qué hace `@SpringBootApplication`?** Combina configuración, autoconfiguración y escaneo de componentes del paquete.
3. **¿Qué es la inyección de dependencias?** Spring crea y entrega los objetos; las clases no los instancian con `new`.
4. **¿Diferencia entre `@Component`, `@Service`, `@Repository` y `@RestController`?** Todos son beans; cada uno expresa una responsabilidad. `@RestController` además serializa a JSON.
5. **¿Dónde está la lógica de negocio?** En `service/*`; los controladores solo reciben HTTP y los repositorios solo acceden a datos.
6. **¿Qué hace `@Valid`?** Ejecuta Bean Validation sobre el DTO antes de entrar al método.
7. **¿Cómo manejas errores?** Con `GlobalExceptionHandler` y respuestas JSON `{ "error": "..." }`.
8. **¿Qué hace `@Transactional`?** Abre una transacción; si hay error, hace rollback. También mantiene el lock y la sesión JPA.
9. **¿Por qué usas DTOs?** Para no exponer entidades, evitar contraseñas y controlar el contrato JSON.
10. **¿Cómo se configura CORS?** En `SecurityConfig` con `CorsConfigurationSource` para permitir el origen de Angular.

### JPA

11. **¿JPA vs Hibernate?** JPA es la especificación; Hibernate la implementa; Spring Data JPA simplifica los repositorios.
12. **¿Cómo mapeaste las relaciones?** `Reserva` tiene `ManyToOne` a `Usuario` y `Servicio`; `Servicio` tiene `ManyToOne` a `Categoria`.
13. **¿Por qué `ManyToOne`?** Porque una reserva pertenece a un usuario y a un servicio; no necesitamos colecciones bidireccionales.
14. **¿Qué hace `@JoinColumn`?** Define la columna de clave foránea (`usuario_id`, `servicio_id`).
15. **¿`LAZY` vs `EAGER`?** `LAZY` carga al acceder; `EAGER` carga siempre. Usamos `LAZY` para eficiencia.
16. **¿Qué es `open-in-view`?** Una sesión JPA abierta durante la vista web; la desactivamos y armamos los DTO dentro del servicio.
17. **¿Qué es un repositorio Spring Data?** Una interfaz que Spring implementa; hereda CRUD de `JpaRepository`.
18. **¿Consulta derivada vs JPQL?** La derivada se genera por el nombre (`findByEmail`); JPQL se escribe explícitamente sobre entidades.
19. **¿Cómo evitas la sobreventa?** Transacción + bloqueo pesimista sobre la suite + consulta de solapamiento.
20. **¿Qué es el problema N+1?** Una consulta por cada relación al listar; se corrige con `JOIN FETCH` o `@EntityGraph`.
21. **¿Qué hace `ddl-auto=update`?** Crea/actualiza tablas según las entidades. En producción se usa Flyway/Liquibase.
22. **¿Qué hace `@GeneratedValue(IDENTITY)`?** Delega el ID a la columna identity de PostgreSQL.

### PostgreSQL

23. **¿Por qué PostgreSQL?** Motor relacional robusto, con restricciones, transacciones ACID, índices y tipos avanzados.
24. **¿Cómo se conecta Spring Boot?** Con `spring.datasource.url`, usuario, contraseña y el driver `org.postgresql`.
25. **¿Qué restricciones tiene la BD?** `PK`, `FK`, `UNIQUE` (email/categoría), `NOT NULL`, `CHECK` (fechas, precio, capacidad, estado).
26. **¿Qué tipos usaste?** `bigint`, `varchar`, `date`, `timestamp`, `double precision`, `boolean`.
27. **¿Qué es un índice y para qué lo usaste?** Una estructura que acelera búsquedas; indexamos `servicio_id + fechas` para el solapamiento.
28. **¿Qué es una transacción?** Un conjunto de operaciones atómicas: todo o nada.
29. **¿Qué es ACID?** Atomicidad, consistencia, aislamiento y durabilidad.
30. **¿Por qué H2 en las pruebas?** Para que `mvnw test` funcione sin PostgreSQL; la app real usa PostgreSQL.
31. **¿Cómo ves las tablas?** pgAdmin en `localhost:5050` o `psql` dentro del contenedor.
32. **¿Qué pasa si reinicias?** Los datos persisten en el volumen; `DataInitializer` no duplica.

### REST y seguridad

33. **¿Qué es REST?** Un estilo arquitectónico basado en recursos, verbos HTTP y representaciones JSON.
34. **¿Qué significa 201, 400, 401, 403, 404 y 409?** Creado, datos inválidos, no autenticado, sin permisos, no encontrado, conflicto.
35. **¿Cómo funciona JWT?** El servidor firma un token con email/rol; el cliente lo envía en `Authorization`; el filtro lo valida.
36. **¿Dónde guardas el token?** En `localStorage`. En producción se recomienda cookie `httpOnly` + refresh token.
37. **¿Autenticación vs autorización?** Quién eres vs qué puedes hacer.
38. **¿Por qué la API es stateless?** No guarda sesión; cada petición se autentica con el token.
39. **¿Por qué deshabilitas CSRF?** Porque no usamos cookies de sesión; el JWT va en cabecera.
40. **¿Qué pasa si expira el token?** La API responde 401; el interceptor borra la sesión y redirige al login.

### Angular (si alcanza el tiempo)

41. **¿Por qué componentes standalone?** Menos boilerplate que los NgModules y mejor tree-shaking.
42. **¿Signals vs variables?** Los signals notifican cambios y actualizan la vista automáticamente.
43. **¿Reactive forms vs template-driven?** Reactive forms definen validaciones en TypeScript, son más testeables y escalables.
44. **¿Qué hace el interceptor?** Agrega el JWT y transforma errores HTTP de forma centralizada.
45. **¿Qué hace un guard?** Decide si se puede activar una ruta; aquí valida sesión y rol.
46. **¿Qué es lazy loading?** Cargar el código de una ruta solo cuando se navega a ella.
47. **¿Cómo se valida en ambos lados?** Angular valida para UX; el backend revalida con Bean Validation y reglas de servicio; PostgreSQL refuerza con constraints.
48. **¿Cómo se calcula el total?** En el backend: `ChronoUnit.DAYS.between(entrada, salida) × precio`. El frontend solo lo muestra.

---

## 11. Fragmentos que conviene poder explicar sin leer

### Entidad con restricciones
```java
@Entity
@Table(name = "reservas")
@Check(constraints = "fecha_salida > fecha_entrada AND total >= 0")
public class Reserva {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "servicio_id", nullable = false)
    private Servicio servicio;
}
```

### Consulta de solapamiento
```java
@Query("""
    SELECT COUNT(r) FROM Reserva r
    WHERE r.servicio.id = :servicioId
      AND r.estado <> 'CANCELADA'
      AND r.fechaEntrada < :fechaSalida
      AND r.fechaSalida > :fechaEntrada
""")
long contarReservasSolapadas(Long servicioId, LocalDate fechaEntrada, LocalDate fechaSalida);
```

### Servicio transaccional
```java
@Transactional
public ReservaResponseDTO crearReserva(String email, ReservaDTO dto) {
    Servicio servicio = servicioRepository.findByIdParaReservar(dto.getServicioId())
            .orElseThrow(() -> new IllegalArgumentException("Servicio no encontrado"));
    long ocupadas = reservaRepository.contarReservasSolapadas(
            servicio.getId(), dto.getFechaEntrada(), dto.getFechaSalida());
    if (ocupadas > 0) throw new IllegalStateException("Suite ocupada");
    // calcular total y guardar
}
```

### Controlador REST
```java
@PostMapping
public ResponseEntity<?> crear(@Valid @RequestBody ReservaDTO dto) {
    String email = SecurityContextHolder.getContext().getAuthentication().getName();
    return ResponseEntity.status(HttpStatus.CREATED)
            .body(reservaService.crearReserva(email, dto));
}
```

### Servicio Angular
```ts
crearReserva(reserva: CrearReservaRequest): Observable<Reserva> {
  return this.http.post<Reserva>(`${this.apiUrl}/reservas`, reserva);
}
```

---

## 12. Checklist para el martes

- [ ] Docker Desktop abierto y `docker compose ps` muestra `postgres` y `pgadmin` en `healthy/up`.
- [ ] Backend arranca sin errores y el log muestra `Started SistemaReservaApplication`.
- [ ] `http://localhost:8080/api/servicios` devuelve JSON.
- [ ] Frontend abre en `localhost:4200` y el login admin funciona.
- [ ] pgAdmin conectado y con las 4 tablas visibles.
- [ ] `./mvnw test` → 16 pruebas OK.
- [ ] Tienes a mano dos fechas libres para la demo de reserva.
- [ ] Sabes explicar: capas, DTO, JPA, JPQL, lock pesimista, JWT, guards, signals.
- [ ] Plan B si falla internet: todo es local; Docker y npm ya deben estar descargados.
- [ ] Plan B si falla pgAdmin: usa `docker exec -it andes-suites-postgres psql -U andes -d andes_suites`.

---

## 13. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Connection refused` a 5432 | PostgreSQL no está corriendo | `docker compose up -d` |
| `password authentication failed` | Variables de entorno distintas | Revisa `DB_USER` / `DB_PASSWORD` |
| `Port 5432 already in use` | Otro PostgreSQL local | Detén el servicio local o cambia el puerto |
| `Port 8080 already in use` | Backend ya corriendo | Cierra el proceso o cambia `server.port` |
| 401 en el frontend | Token expirado o ausente | Vuelve a iniciar sesión |
| 403 en admin | Usuario sin rol ADMIN | Usa `admin@andessuites.com` |
| `LazyInitializationException` | Se accedió a una relación fuera de la transacción | Arma el DTO dentro del servicio `@Transactional` |
| Las tablas no aparecen | `ddl-auto` distinto o BD equivocada | Revisa `application.properties` y `docker compose logs postgres` |

---

## 14. Mejoras que puedes mencionar (sin implementarlas)

- Flyway/Liquibase en lugar de `ddl-auto=update`.
- Registrar el número de huéspedes por reserva y validarlo contra `Servicio.capacidad` (hoy la capacidad es informativa).
- `BigDecimal` para precios y totales (evita errores de redondeo de `Double`).
- `JOIN FETCH`/`@EntityGraph` para evitar N+1.
- Paginación con `Pageable`.
- Refresh tokens y cookies `httpOnly`.
- Pruebas unitarias de servicios y componentes.
- Variables de entorno para el secreto JWT.
- Pasarela de pago real y correos de confirmación.

Mencionar mejoras con criterio suma: demuestra que entiendes las limitaciones del proyecto académico.
