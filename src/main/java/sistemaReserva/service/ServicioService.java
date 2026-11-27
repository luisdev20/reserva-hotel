package sistemaReserva.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import sistemaReserva.dto.RangoOcupadoDTO;
import sistemaReserva.dto.ServicioDTO;
import sistemaReserva.model.Categoria;
import sistemaReserva.model.Reserva;
import sistemaReserva.model.Servicio;
import sistemaReserva.repository.CategoriaRepository;
import sistemaReserva.repository.ReservaRepository;
import sistemaReserva.repository.ServicioRepository;

import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

// Capa de servicio para la gestión de Servicios y Suites
@Service
public class ServicioService {

    @Autowired
    private ServicioRepository servicioRepository;

    @Autowired
    private CategoriaRepository categoriaRepository;

    @Autowired
    private ReservaRepository reservaRepository;

    // Listar todos los servicios
    @Transactional(readOnly = true)
    public List<ServicioDTO> listarTodos() {
        return servicioRepository.findAll().stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Listar únicamente servicios disponibles
    @Transactional(readOnly = true)
    public List<ServicioDTO> listarDisponibles() {
        return servicioRepository.findByDisponibleTrue().stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Buscar servicio por ID
    @Transactional(readOnly = true)
    public ServicioDTO obtenerPorId(Long id) {
        Servicio s = servicioRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Servicio no encontrado con ID: " + id));
        return convertirADTO(s);
    }

    // Consulta personalizada con JPQL: filtrar por precio máximo
    @Transactional(readOnly = true)
    public List<ServicioDTO> buscarDisponiblesPorPrecioMax(Double precioMax) {
        return servicioRepository.buscarDisponiblesPorPrecioMaximo(precioMax).stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Consulta JPQL: buscar por término en nombre o descripción
    @Transactional(readOnly = true)
    public List<ServicioDTO> buscarPorTermino(String termino) {
        return servicioRepository.buscarPorTermino(termino).stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Servicios libres en un rango de fechas, opcionalmente con precio máximo.
    @Transactional(readOnly = true)
    public List<ServicioDTO> buscarDisponiblesEnRango(LocalDate fechaEntrada, LocalDate fechaSalida, Double precioMax) {
        if (fechaEntrada == null || fechaSalida == null) {
            throw new IllegalArgumentException("Debes indicar la fecha de entrada y la fecha de salida");
        }
        if (fechaEntrada.isBefore(LocalDate.now())) {
            throw new IllegalArgumentException("La fecha de entrada no puede ser anterior a hoy");
        }
        if (!fechaSalida.isAfter(fechaEntrada)) {
            throw new IllegalArgumentException("La fecha de salida debe ser posterior a la fecha de entrada");
        }

        List<Servicio> servicios = precioMax != null
                ? servicioRepository.buscarDisponiblesEnRangoYPrecio(fechaEntrada, fechaSalida, precioMax)
                : servicioRepository.buscarDisponiblesEnRango(fechaEntrada, fechaSalida);

        return servicios.stream()
                .map(this::convertirADTO)
                .collect(Collectors.toList());
    }

    // Rangos ya reservados de un servicio para bloquearlos en el calendario.
    @Transactional(readOnly = true)
    public List<RangoOcupadoDTO> listarFechasOcupadas(Long servicioId) {
        if (!servicioRepository.existsById(servicioId)) {
            throw new IllegalArgumentException("Servicio no encontrado con ID: " + servicioId);
        }

        return reservaRepository.findReservasActivasPorServicio(servicioId, LocalDate.now()).stream()
                .map(this::convertirARango)
                .collect(Collectors.toList());
    }

    // Crear un nuevo servicio
    @Transactional
    public ServicioDTO crear(ServicioDTO dto) {
        validarDatosServicio(dto);

        String nombre = dto.getNombre().trim();
        if (servicioRepository.existsByNombreIgnoreCase(nombre)) {
            throw new IllegalArgumentException("Ya existe un servicio con el nombre: " + nombre);
        }

        Categoria categoria = categoriaRepository.findById(dto.getCategoriaId())
                .orElseThrow(() -> new IllegalArgumentException("Categoría no encontrada con ID: " + dto.getCategoriaId()));

        Servicio servicio = new Servicio(
                nombre,
                normalizarTexto(dto.getDescripcion()),
                dto.getPrecio(),
                dto.getCapacidad() != null ? dto.getCapacidad() : 2,
                normalizarTexto(dto.getImagenUrl()),
                dto.getDisponible() != null ? dto.getDisponible() : true,
                categoria
        );

        Servicio guardado = servicioRepository.save(servicio);
        return convertirADTO(guardado);
    }

    // Actualizar un servicio existente
    @Transactional
    public ServicioDTO actualizar(Long id, ServicioDTO dto) {
        validarDatosServicio(dto);

        Servicio servicio = servicioRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Servicio no encontrado con ID: " + id));

        String nombre = dto.getNombre().trim();
        if (servicioRepository.existsByNombreIgnoreCaseAndIdNot(nombre, id)) {
            throw new IllegalArgumentException("Ya existe otro servicio con el nombre: " + nombre);
        }

        Categoria categoria = categoriaRepository.findById(dto.getCategoriaId())
                .orElseThrow(() -> new IllegalArgumentException("Categoría no encontrada con ID: " + dto.getCategoriaId()));

        servicio.setNombre(nombre);
        servicio.setDescripcion(normalizarTexto(dto.getDescripcion()));
        servicio.setPrecio(dto.getPrecio());
        servicio.setCapacidad(dto.getCapacidad() != null ? dto.getCapacidad() : servicio.getCapacidad());
        servicio.setImagenUrl(normalizarTexto(dto.getImagenUrl()));
        if (dto.getDisponible() != null) {
            servicio.setDisponible(dto.getDisponible());
        }
        servicio.setCategoria(categoria);

        Servicio actualizado = servicioRepository.save(servicio);
        return convertirADTO(actualizado);
    }

    // Eliminar un servicio por ID
    @Transactional
    public void eliminar(Long id) {
        if (!servicioRepository.existsById(id)) {
            throw new IllegalArgumentException("No se puede eliminar: servicio no encontrado con ID: " + id);
        }

        // Protege el historial: no se elimina una suite que ya tiene reservas.
        if (reservaRepository.existsByServicioId(id)) {
            throw new IllegalStateException(
                    "No se puede eliminar el servicio porque tiene reservas asociadas. " +
                    "Márcalo como no disponible en su lugar.");
        }

        servicioRepository.deleteById(id);
    }

    private RangoOcupadoDTO convertirARango(Reserva r) {
        return new RangoOcupadoDTO(r.getFechaEntrada(), r.getFechaSalida());
    }

    // Validación defensiva: el servicio también puede invocarse sin pasar por el controlador.
    private void validarDatosServicio(ServicioDTO dto) {
        if (dto == null) {
            throw new IllegalArgumentException("Los datos del servicio son obligatorios");
        }
        if (dto.getNombre() == null || dto.getNombre().isBlank()) {
            throw new IllegalArgumentException("El nombre del servicio es obligatorio");
        }
        if (dto.getPrecio() == null || dto.getPrecio() <= 0) {
            throw new IllegalArgumentException("El precio debe ser mayor a 0");
        }
        if (dto.getCategoriaId() == null) {
            throw new IllegalArgumentException("La categoría es obligatoria");
        }
        if (dto.getCapacidad() != null && dto.getCapacidad() < 1) {
            throw new IllegalArgumentException("La capacidad debe ser al menos 1");
        }
    }

    private String normalizarTexto(String texto) {
        if (texto == null) {
            return null;
        }
        String limpio = texto.trim();
        return limpio.isEmpty() ? null : limpio;
    }

    // Conversión de Entidad a DTO
    private ServicioDTO convertirADTO(Servicio s) {
        return new ServicioDTO(
                s.getId(),
                s.getNombre(),
                s.getDescripcion(),
                s.getPrecio(),
                s.getCapacidad(),
                s.getImagenUrl(),
                s.getDisponible(),
                s.getCategoria() != null ? s.getCategoria().getId() : null,
                s.getCategoria() != null ? s.getCategoria().getNombre() : null
        );
    }
}
