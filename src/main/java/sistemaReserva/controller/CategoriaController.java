package sistemaReserva.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import sistemaReserva.dto.CategoriaDTO;
import sistemaReserva.repository.CategoriaRepository;

import java.util.List;

// Controlador para consulta de categorías de servicios
@RestController
@RequestMapping("/api/categorias")
@CrossOrigin(origins = "*")
public class CategoriaController {

    @Autowired
    private CategoriaRepository categoriaRepository;

    @GetMapping
    public ResponseEntity<List<CategoriaDTO>> listarTodas() {
        List<CategoriaDTO> categorias = categoriaRepository.findAll().stream()
                .map(c -> new CategoriaDTO(c.getId(), c.getNombre(), c.getDescripcion()))
                .toList();
        return ResponseEntity.ok(categorias);
    }
}
