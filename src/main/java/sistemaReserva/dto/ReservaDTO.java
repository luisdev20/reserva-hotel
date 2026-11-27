package sistemaReserva.dto;

import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.FutureOrPresent;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;
import java.time.LocalDate;

// DTO para solicitar la creación de una reserva
public class ReservaDTO {

    @NotNull(message = "El ID del servicio es obligatorio")
    @Positive(message = "El ID del servicio debe ser un número positivo")
    private Long servicioId;

    @NotNull(message = "La fecha de entrada es obligatoria")
    @FutureOrPresent(message = "La fecha de entrada no puede ser en el pasado")
    private LocalDate fechaEntrada;

    @NotNull(message = "La fecha de salida es obligatoria")
    @Future(message = "La fecha de salida debe ser posterior a hoy")
    private LocalDate fechaSalida;

    @Size(max = 500, message = "Las notas no pueden superar los 500 caracteres")
    private String notas;

    public ReservaDTO() {
    }

    public ReservaDTO(Long servicioId, LocalDate fechaEntrada, LocalDate fechaSalida, String notas) {
        this.servicioId = servicioId;
        this.fechaEntrada = fechaEntrada;
        this.fechaSalida = fechaSalida;
        this.notas = notas;
    }

    public Long getServicioId() {
        return servicioId;
    }

    public void setServicioId(Long servicioId) {
        this.servicioId = servicioId;
    }

    public LocalDate getFechaEntrada() {
        return fechaEntrada;
    }

    public void setFechaEntrada(LocalDate fechaEntrada) {
        this.fechaEntrada = fechaEntrada;
    }

    public LocalDate getFechaSalida() {
        return fechaSalida;
    }

    public void setFechaSalida(LocalDate fechaSalida) {
        this.fechaSalida = fechaSalida;
    }

    public String getNotas() {
        return notas;
    }

    public void setNotas(String notas) {
        this.notas = notas;
    }
}
