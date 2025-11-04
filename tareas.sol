// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

contract Tareas {

    enum Estado { Pendiente, EnCurso, Completada }

    struct Tarea {
        uint id;
        string titulo;
        uint8 prioridad; // 1 a 5
        Estado estado;
        uint timestamp;
    }

    uint private sigTarea = 1;

    // lista de tareas
    mapping(address => Tarea[]) private tareas;

    // Eventos
    event AgregarTarea(address indexed usuario, uint indexed id, string titulo, uint8 priority, Estado estado, uint timestamp);
    event ModificarTarea(address indexed usuario, uint indexed id, string nuevoTitulo, uint8 nuevaPrioridad);
    event CambiarEstado(address indexed usuario, uint indexed id, Estado nuevoEstado);
    event EliminarTarea(address indexed usuario, uint indexed id);

    // Agregar nueva tarea
    function agregarTarea(string calldata titulo, uint8 prioridad) external {
        require(prioridad >= 1 && prioridad <= 5, "La prioridad debe ser de 1 a 5");

        Tarea memory nuevaTarea = Tarea({
            id: sigTarea,
            titulo: titulo,
            prioridad: prioridad,
            estado: Estado.Pendiente,
            timestamp: block.timestamp
        });

        tareas[msg.sender].push(nuevaTarea);

        emit AgregarTarea(msg.sender, sigTarea, titulo, prioridad, Estado.Pendiente, block.timestamp);
        sigTarea++;
    }

    // Actualizar tarea
    function actualizarTarea(uint id, string calldata nuevoTitulo, uint8 nuevaPrioridad) external {
        require(nuevaPrioridad >= 1 && nuevaPrioridad <= 5, "La prioridad debe ser de 1 a 5");
        Tarea[] storage usuarioTareas = tareas[msg.sender];

        for (uint i = 0; i < usuarioTareas.length; i++) {
            if (usuarioTareas[i].id == id) {
                usuarioTareas[i].titulo = nuevoTitulo;
                usuarioTareas[i].prioridad = nuevaPrioridad;

                emit ModificarTarea(msg.sender, id, nuevoTitulo, nuevaPrioridad);
                return;
            }
        }
        revert("Tarea no encontrada");
    }

    // Cambiar estado de la tarea
    function cambiarEstado(uint id, Estado nuevoEstado) external {
        Tarea[] storage usuarioTareas = tareas[msg.sender];

        for (uint i = 0; i < usuarioTareas.length; i++) {
            if (usuarioTareas[i].id == id) {
                usuarioTareas[i].estado = nuevoEstado;

                emit CambiarEstado(msg.sender, id, nuevoEstado);
                return;
            }
        }
        revert("Tarea no encontrada");
    }

    // Eliminar tarea
    function eliminarTarea(uint id) external {
        Tarea[] storage usuarioTareas = tareas[msg.sender];

        for (uint i = 0; i < usuarioTareas.length; i++) {
            if (usuarioTareas[i].id == id) {
                usuarioTareas[i] = usuarioTareas[usuarioTareas.length - 1];
                usuarioTareas.pop();

                emit EliminarTarea(msg.sender, id);
                return;
            }
        }
        revert("Tarea no encontrada");
    }

    // Listar tareas con filtro y paginación
    function listaDeTareas(
        uint offset,
        uint limit,
        uint8 filtro_prioridad,
        Estado filtro_estado,
        bool filtro_por_prioridad,
        bool filtro_por_estado
    ) external view returns (Tarea[] memory) {
        Tarea[] storage usuarioTareas = tareas[msg.sender];

        // Contar cuántas tareas cumplen los filtros
        uint count = 0;
        for (uint i = 0; i < usuarioTareas.length; i++) {
            if ((filtro_por_prioridad && usuarioTareas[i].prioridad != filtro_prioridad) || 
                (filtro_por_estado && usuarioTareas[i].estado != filtro_estado)) {
                continue;
            }
            count++;
        }

        // Definir tamaño del array de salida
        uint resultSize = count;
        if (offset >= count) return new Tarea[](0) ;
        if (count - offset > limit) resultSize = limit;

        Tarea[] memory result = new Tarea[](resultSize);
        uint j = 0;
        uint skipped = 0;
        for (uint i = 0; i < usuarioTareas.length && j < resultSize; i++) {
            if ((filtro_por_prioridad && usuarioTareas[i].prioridad != filtro_prioridad) || 
                (filtro_por_estado && usuarioTareas[i].estado != filtro_estado)) {
                continue;
            }

            if (skipped < offset) {
                skipped++;
                continue;
            }

            result[j] = usuarioTareas[i];
            j++;
        }

        return result;
    }
}
