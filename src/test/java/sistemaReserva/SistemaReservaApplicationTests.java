package sistemaReserva;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import sistemaReserva.controller.AuthController;
import sistemaReserva.controller.ServicioController;
import sistemaReserva.dto.*;
import sistemaReserva.model.Servicio;
import sistemaReserva.repository.ServicioRepository;
import sistemaReserva.service.ReservaService;
import sistemaReserva.service.ServicioService;

import java.time.LocalDate;
import java.util.Collections;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest
class SistemaReservaApplicationTests {

    @Autowired
    private AuthController authController;

    @Autowired
    private ServicioController servicioController;

    @Autowired
    private ServicioService servicioService;

    @Autowired
    private ReservaService reservaService;

    @Autowired
    private ServicioRepository servicioRepository;

    @Test
    void testLoginAdminExitoso() {
        LoginRequestDTO request = new LoginRequestDTO("admin@andessuites.com", "admin123");
        ResponseEntity<?> response = authController.login(request);

        assertEquals(HttpStatus.OK, response.getStatusCode());
        AuthResponseDTO body = (AuthResponseDTO) response.getBody();
        assertNotNull(body);
        assertNotNull(body.getToken());
        assertEquals("ADMIN", body.getRol());
    }

    @Test
    void testLoginCredencialesIncorrectas() {
        LoginRequestDTO request = new LoginRequestDTO("admin@andessuites.com", "claveErronea");
        ResponseEntity<?> response = authController.login(request);

        assertEquals(HttpStatus.UNAUTHORIZED, response.getStatusCode());
    }

    @Test
    void testRegistroNuevoUsuario() {
        RegisterRequestDTO nuevo = new RegisterRequestDTO(
                "Lucia",
                "Torres",
                "lucia.torres@example.com",
                "password123",
                "987111222",
                "CLIENTE"
        );

        ResponseEntity<?> response = authController.register(nuevo);
        assertEquals(HttpStatus.CREATED, response.getStatusCode());
        AuthResponseDTO body = (AuthResponseDTO) response.getBody();
        assertNotNull(body);
        assertEquals("lucia.torres@example.com", body.getEmail());
    }

    @Test
    void testRegistroPublicoNoPermiteCrearAdmin() {
        RegisterRequestDTO intento = new RegisterRequestDTO(
                "Intruso",
                "Prueba",
                "intruso@example.com",
                "password123",
                "999999999",
                "ADMIN"
        );

        ResponseEntity<?> response = authController.register(intento);
        assertEquals(HttpStatus.CREATED, response.getStatusCode());

        AuthResponseDTO body = (AuthResponseDTO) response.getBody();
        assertNotNull(body);
        assertEquals("CLIENTE", body.getRol());
    }

    @Test
    void testPerfilConToken() {
        // Simular autenticación en SecurityContext
        SecurityContextHolder.getContext().setAuthentication(
                new UsernamePasswordAuthenticationToken(
                        "cliente@andessuites.com",
                        null,
                        Collections.singletonList(new SimpleGrantedAuthority("ROLE_CLIENTE"))
                )
        );

        ResponseEntity<?> perfilResponse = authController.verPerfil();
        assertEquals(HttpStatus.OK, perfilResponse.getStatusCode());
        UsuarioResponseDTO usuario = (UsuarioResponseDTO) perfilResponse.getBody();
        assertNotNull(usuario);
        assertEquals("cliente@andessuites.com", usuario.getEmail());

        // Limpiar contexto
        SecurityContextHolder.clearContext();
    }

    @Test
    void testListarServicios() {
        ResponseEntity<List<ServicioDTO>> response = servicioController.listar(false);
        assertEquals(HttpStatus.OK, response.getStatusCode());
        List<ServicioDTO> servicios = response.getBody();
        assertNotNull(servicios);
        assertFalse(servicios.isEmpty(), "Deben existir servicios precargados en el sistema");
    }

    @Test
    void testConsultaJpqlServiciosPorPrecio() {
        List<ServicioDTO> resultado = servicioService.buscarDisponiblesPorPrecioMax(400.0);
        assertNotNull(resultado);
        for (ServicioDTO s : resultado) {
            assertTrue(s.getPrecio() <= 400.0);
            assertTrue(s.getDisponible());
        }
    }

    @Test
    void testNoPermiteReservaSolapada() {
        Servicio suiteAndina = servicioRepository.findAll().stream()
                .filter(s -> s.getNombre().contains("Andina"))
                .findFirst()
                .orElseThrow();

        // La reserva precargada ocupa desde hoy + 3 hasta hoy + 6.
        ReservaDTO solicitud = new ReservaDTO(
                suiteAndina.getId(),
                LocalDate.now().plusDays(4),
                LocalDate.now().plusDays(5),
                "Intento de sobreventa");

        assertThrows(IllegalStateException.class,
                () -> reservaService.crearReserva("cliente@andessuites.com", solicitud));
    }

    @Test
    void testNoPermiteEliminarServicioConReservas() {
        Servicio suiteAndina = servicioRepository.findAll().stream()
                .filter(s -> s.getNombre().contains("Andina"))
                .findFirst()
                .orElseThrow();

        assertThrows(IllegalStateException.class, () -> servicioService.eliminar(suiteAndina.getId()));
    }

    @Test
    void testNoPermiteReservaEnElPasado() {
        Servicio suite = servicioRepository.findAll().stream().findFirst().orElseThrow();

        ReservaDTO solicitud = new ReservaDTO(
                suite.getId(),
                LocalDate.now().minusDays(2),
                LocalDate.now().plusDays(1),
                "Fecha pasada");

        assertThrows(IllegalArgumentException.class,
                () -> reservaService.crearReserva("cliente@andessuites.com", solicitud));
    }

    @Test
    void testFiltroDisponibilidadExcluyeSuiteOcupada() {
        Servicio suiteAndina = servicioRepository.findAll().stream()
                .filter(s -> s.getNombre().contains("Andina"))
                .findFirst()
                .orElseThrow();

        // La reserva precargada ocupa desde hoy + 3 hasta hoy + 6.
        List<ServicioDTO> disponibles = servicioService.buscarDisponiblesEnRango(
                LocalDate.now().plusDays(4),
                LocalDate.now().plusDays(5),
                null);

        assertFalse(disponibles.stream().anyMatch(s -> s.getId().equals(suiteAndina.getId())),
                "La suite Andina no debe aparecer porque ya está ocupada en ese rango");
        assertTrue(disponibles.stream().anyMatch(s -> s.getNombre().contains("Cordillera")),
                "La suite Cordillera debe seguir disponible");
    }

    @Test
    void testNoPermiteCancelarReservaQueYaInicio() {
        Servicio suiteCordillera = servicioRepository.findAll().stream()
                .filter(s -> s.getNombre().contains("Cordillera"))
                .findFirst()
                .orElseThrow();

        // Entrada hoy: la reserva ya inició, por lo tanto no se puede cancelar.
        ReservaDTO solicitud = new ReservaDTO(
                suiteCordillera.getId(),
                LocalDate.now(),
                LocalDate.now().plusDays(1),
                "Reserva del día");

        ReservaResponseDTO creada = reservaService.crearReserva("cliente@andessuites.com", solicitud);

        assertThrows(IllegalStateException.class,
                () -> reservaService.cancelarReserva(creada.getId(), "cliente@andessuites.com", false));
    }

    @Test
    void testNoPermiteCancelarReservaDeOtroUsuario() {
        ReservaResponseDTO reserva = reservaService.listarMisReservas("cliente@andessuites.com").get(0);

        assertThrows(SecurityException.class,
                () -> reservaService.cancelarReserva(reserva.getId(), "otro@example.com", false));
    }

    @Test
    void testNoPermiteCrearServicioConNombreDuplicado() {
        ServicioDTO existente = servicioService.listarTodos().get(0);

        ServicioDTO duplicado = new ServicioDTO();
        duplicado.setNombre(existente.getNombre().toUpperCase());
        duplicado.setDescripcion("Intento de duplicado");
        duplicado.setPrecio(100.0);
        duplicado.setCapacidad(2);
        duplicado.setCategoriaId(existente.getCategoriaId());

        assertThrows(IllegalArgumentException.class, () -> servicioService.crear(duplicado));
    }

    @Test
    void testNoPermiteFechaSalidaAnteriorAEntrada() {
        Servicio suite = servicioRepository.findAll().stream().findFirst().orElseThrow();

        ReservaDTO solicitud = new ReservaDTO(
                suite.getId(),
                LocalDate.now().plusDays(5),
                LocalDate.now().plusDays(3),
                "Fechas invertidas");

        assertThrows(IllegalArgumentException.class,
                () -> reservaService.crearReserva("cliente@andessuites.com", solicitud));
    }

    @Test
    void testOcupacionDevuelveRangosReservados() {
        Servicio suiteAndina = servicioRepository.findAll().stream()
                .filter(s -> s.getNombre().contains("Andina"))
                .findFirst()
                .orElseThrow();

        List<RangoOcupadoDTO> rangos = servicioService.listarFechasOcupadas(suiteAndina.getId());

        assertFalse(rangos.isEmpty(), "La suite Andina debe tener al menos un rango ocupado");
        assertTrue(rangos.stream().anyMatch(r ->
                r.getFechaEntrada().equals(LocalDate.now().plusDays(3)) &&
                r.getFechaSalida().equals(LocalDate.now().plusDays(6))));
    }
}
