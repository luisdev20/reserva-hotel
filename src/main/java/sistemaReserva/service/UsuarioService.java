package sistemaReserva.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import sistemaReserva.dto.AuthResponseDTO;
import sistemaReserva.dto.LoginRequestDTO;
import sistemaReserva.dto.RegisterRequestDTO;
import sistemaReserva.dto.UsuarioResponseDTO;
import sistemaReserva.model.Usuario;
import sistemaReserva.repository.UsuarioRepository;
import sistemaReserva.security.JwtUtil;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

// Capa de servicio para la gestión de usuarios y autenticación
@Service
public class UsuarioService {

    @Autowired
    private UsuarioRepository usuarioRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Autowired
    private JwtUtil jwtUtil;

    // Registro de un nuevo usuario
    @Transactional
    public AuthResponseDTO registrar(RegisterRequestDTO dto) {
        if (dto == null || dto.getEmail() == null || dto.getPassword() == null || dto.getNombre() == null) {
            throw new IllegalArgumentException("Nombre, email y contraseña son obligatorios");
        }

        String email = dto.getEmail().trim().toLowerCase();
        String password = dto.getPassword();

        if (password.length() < 6 || password.length() > 72) {
            throw new IllegalArgumentException("La contraseña debe tener entre 6 y 72 caracteres");
        }

        if (usuarioRepository.existsByEmail(email)) {
            throw new IllegalArgumentException("El correo ya se encuentra registrado");
        }

        // El registro público siempre crea clientes. Los administradores
        // solo se crean desde la carga inicial o por un proceso interno.
        String rol = "CLIENTE";

        Usuario nuevoUsuario = new Usuario(
                dto.getNombre().trim(),
                normalizarTexto(dto.getApellido()),
                email,
                passwordEncoder.encode(password),
                normalizarTexto(dto.getTelefono()),
                rol
        );

        Usuario guardado = usuarioRepository.save(nuevoUsuario);
        String token = jwtUtil.generarToken(guardado.getEmail(), guardado.getRol());

        return new AuthResponseDTO(
                token,
                guardado.getId(),
                guardado.getEmail(),
                guardado.getNombre(),
                guardado.getApellido(),
                guardado.getRol(),
                "Usuario registrado exitosamente"
        );
    }

    // Inicio de sesión y verificación de credenciales
    @Transactional(readOnly = true)
    public AuthResponseDTO login(LoginRequestDTO dto) {
        String email = dto.getEmail().trim().toLowerCase();
        Optional<Usuario> optUsuario = usuarioRepository.findByEmail(email);

        if (optUsuario.isEmpty() || !passwordEncoder.matches(dto.getPassword(), optUsuario.get().getPassword())) {
            throw new IllegalArgumentException("Credenciales incorrectas (correo o contraseña)");
        }

        Usuario usuario = optUsuario.get();
        String token = jwtUtil.generarToken(usuario.getEmail(), usuario.getRol());

        return new AuthResponseDTO(
                token,
                usuario.getId(),
                usuario.getEmail(),
                usuario.getNombre(),
                usuario.getApellido(),
                usuario.getRol(),
                "Inicio de sesión exitoso"
        );
    }

    // Obtener perfil por email del usuario autenticado
    @Transactional(readOnly = true)
    public UsuarioResponseDTO obtenerPerfilPorEmail(String email) {
        Usuario u = usuarioRepository.findByEmail(email)
                .orElseThrow(() -> new IllegalArgumentException("Usuario no encontrado con email: " + email));

        return new UsuarioResponseDTO(u.getId(), u.getNombre(), u.getApellido(), u.getEmail(), u.getTelefono(), u.getRol());
    }

    // Listar todos los usuarios para el panel de administración
    @Transactional(readOnly = true)
    public List<UsuarioResponseDTO> listarTodos() {
        return usuarioRepository.findAll().stream()
                .map(u -> new UsuarioResponseDTO(u.getId(), u.getNombre(), u.getApellido(), u.getEmail(), u.getTelefono(), u.getRol()))
                .collect(Collectors.toList());
    }

    private String normalizarTexto(String texto) {
        if (texto == null) {
            return null;
        }
        String limpio = texto.trim();
        return limpio.isEmpty() ? null : limpio;
    }
}
