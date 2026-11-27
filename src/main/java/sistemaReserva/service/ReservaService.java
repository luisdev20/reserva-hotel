package sistemaReserva.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import sistemaReserva.dto.ReservaDTO;
import sistemaReserva.dto.ReservaResponseDTO;
import sistemaReserva.model.Reserva;
import sistemaReserva.model.Servicio;
import sistemaReserva.model.Usuario;
import sistemaReserva.repository.ReservaRepository;
import sistemaReserva.repository.ServicioRepository;
import sistemaReserva.repository.UsuarioRepository;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.stream.Collectors;

// Capa de servicio para la gestión de Reservas
@Service
public class ReservaService {

    @Autowired
    private ReservaRepository reservaRepository;

    @Autowired
    private ServicioRepository servicioRepository;

    @Autowired
    private UsuarioRepository usuarioRepository;

    // Crear una nueva reserva para el usuario autenticado.
    // @Transactional mantiene el bloqueo pesimista y el INSERT en la misma transacción.
    @Transactional
    public ReservaResponseDTO crearReserva(String userEmail, ReservaDTO dto) {
        if (dto == null || dto.getServicioId() == null) {
            throw new IllegalArgumentException("Debes indicar el servicio que deseas reservar");
        }

        LocalDate fechaEntrada = dto.getFechaEntrada();
        LocalDate fechaSalida = dto.getFechaSalida();

        if (fechaEntrada == null || fechaSalida == null) {
            throw new IllegalArgumentException("Debes indicar la fecha de entrada y la fecha de salida");
        }

        // Regla de negocio: no se permiten reservas en el pasado.
        if (fechaEntrada.isBefore(LocalDate.now())) {
            throw new IllegalArgumentException("La fecha de entrada no puede ser anterior a hoy");
        }

        if (!fechaSalida.isAfter(fechaEntrada)) {
            throw new IllegalArgumentException("La fecha de salida debe ser posterior a la fecha de entrada");
        }

        Usuario usuario = usuarioRepository.findByEmail(userEmail)
                .orElseThrow(() -> new IllegalArgumentException("Usuario no encontrado con email: " + userEmail));

        // Bloquea la fila de la suite hasta terminar la transacción.
        // Evita que dos clientes pasen la validación de solapamiento al mismo tiempo.
        Servicio servicio = servicioRepository.findByIdParaReservar(dto.getServicioId())
                .orElseThrow(() -> new IllegalArgumentException("Servicio no encontrado con ID: " + dto.getServicioId()));

        if (!Boolean.TRUE.equals(servicio.getDisponible())) {
            throw new IllegalStateException("El servicio o suite seleccionado no se encuentra disponible actualmente");
        }

        // Regla de negocio: evita la sobreventa de una misma suite en fechas cruzadas.
        long reservasSolapadas = reservaRepository.contarReservasSolapadas(
                servicio.getId(), fechaEntrada, fechaSalida);
        if (reservasSolapadas > 0) {
            throw new IllegalStateException(
                    "La suite ya está reservada en el rango de fechas seleccionado. Elige otras fechas.");
        }

        long noches = ChronoUnit.DAYS.between(fechaEntrada, fechaSalida);
        if (noches < 1) {
            noches = 1;
        }

        double total = noches * servicio.getPrecio();

        String notas = dto.getNotas() == null ? null : dto.getNotas().trim();
        if (notas != null && notas.isEmpty()) {
            notas = null;
        }

        Reserva nuevaReserva = new Reserva(
                fechaEntrada,
                fechaSalida,
                total,
                "CONFIRMADA",
                notas,
                usuario,
                servicio
        );

        Reserva guardada = reservaRepository.save(nuevaReserva);
        return convertirADTO(guardada);
    }

    // Listar todas las reservas (para ADMIN)
    @Transactional(readOnly = true)
    public List<ReservaResponseDTO> listarTodas() {
        return reservaRepository.findAll().stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Listar las reservas del usuario autenticado utilizando consulta JPQL
    @Transactional(readOnly = true)
    public List<ReservaResponseDTO> listarMisReservas(String userEmail) {
        return reservaRepository.findByUsuarioEmail(userEmail).stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Cancelar una reserva
    @Transactional
    public ReservaResponseDTO cancelarReserva(Long reservaId, String userEmail, boolean esAdmin) {
        Reserva reserva = reservaRepository.findById(reservaId)
                .orElseThrow(() -> new IllegalArgumentException("Reserva no encontrada con ID: " + reservaId));

        // Verificar que pertenezca al usuario o que sea admin
        if (!esAdmin && !reserva.getUsuario().getEmail().equalsIgnoreCase(userEmail)) {
            throw new SecurityException("No tiene permisos para cancelar esta reserva");
        }

        // Evita cancelar dos veces la misma reserva.
        if ("CANCELADA".equalsIgnoreCase(reserva.getEstado())) {
            throw new IllegalStateException("La reserva ya se encuentra cancelada");
        }

        // Regla de negocio: solo se cancela antes del día de check-in.
        if (!LocalDate.now().isBefore(reserva.getFechaEntrada())) {
            throw new IllegalStateException(
                    "No se puede cancelar una reserva que ya inició o finalizó");
        }

        reserva.setEstado("CANCELADA");
        Reserva actualizada = reservaRepository.save(reserva);
        return convertirADTO(actualizada);
    }

    // Conversión de Entidad a DTO
    private ReservaResponseDTO convertirADTO(Reserva r) {
        String nombreCompleto = r.getUsuario().getNombre() + (r.getUsuario().getApellido() != null ? " " + r.getUsuario().getApellido() : "");
        return new ReservaResponseDTO(
                r.getId(),
                r.getServicio().getId(),
                r.getServicio().getNombre(),
                r.getServicio().getPrecio(),
                r.getUsuario().getId(),
                r.getUsuario().getEmail(),
                nombreCompleto,
                r.getFechaEntrada(),
                r.getFechaSalida(),
                r.getTotal(),
                r.getEstado(),
                r.getNotas(),
                r.getFechaCreacion()
        );
    }
}
