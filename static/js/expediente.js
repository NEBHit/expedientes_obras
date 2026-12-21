    //=========================================================
    //Estado Expediente
    //=========================================================
    //Estado de Expediente = "DERECHOS DE CONSTRUCCIÓN A PAGAR"
    ESTADO_DER_CONTRUCCION_APAGAR = "6"
    //Estado de Expediente = "DERECHOS DE CONSTRUCCIÓN PAGOS"
    ESTADO_DER_CONTRUCCION_PAGOS = "7"
    //Estado DE Expediente = "A INSPECCIONAR"
    ESTADO_A_INSPECCIONAR = "4"

    //Tipos de Obras bloqueadas si no tiene Nro de expediente generado
    const TIPOS_BLOQUEADOS_SIN_EXP = [7, 8];

    //Tipos de Obras que generan NroPermiso
    const TIPOS_OBRAS_GENERANPERMISO = [1, 3, 6];

   // const TIPOS_OBRAS_GENERAN_EXP = [7, 8];

    function obtenerSufijo(id) {
        if (id.includes("Historico")) return "Historico";
        if (id.includes("Edit")) return "Edit";
        return "";
    }

    //=================================================================================================================
    //Funcion que detecta si un mismo CUIT se ingresa dos veces en la tabla de propietarios
    //=================================================================================================================
    function existeCuilCuitPropietario(sufijo, cuilCuit, indiceExcluido = null) {
        const tabla = document.getElementById("tablaPropietarios" + sufijo);

        if (!tabla) {
            return false;
        }

        const filas = tabla.querySelectorAll("tr");

        for (const fila of filas) {

            const hidden = fila.querySelector(
                `input[id^="prop${sufijo}"]`
            );

            if (!hidden) {
                continue;
            }

            const idHidden = hidden.id;

            // Obtener el índice de la fila, por ejemplo:
            // propEdit1 -> 1
            // propEdit2 -> 2
            const indice = Number(
                idHidden.replace(`prop${sufijo}`, "")
            );

            // Si estamos modificando, ignoramos al propio propietario
            if (indiceExcluido !== null && indice === indiceExcluido) {
                continue;
            }

            const datos = hidden.value.split("/");

            const cuilExistente = datos[0];

            if (cuilExistente === cuilCuit) {
                return true;
            }
        }

        return false;
    }

    
    const REGEX_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

    //=================================================================================================================
    // Funcion que valida que al menos en la lista se haya marcado un propietario como que figura para contacto ppal
    // y que todos los propietarios tengan un email con formato válido
    //=================================================================================================================
    function validarContactoPrincipal(sufijo) {
        const tabla = document.getElementById("tablaPropietarios" + sufijo);

        if (!tabla) {
            return false;
        }

        const filas = tabla.querySelectorAll("tr");
        let tieneContactoPrincipal = false;

        for (const fila of filas) {
            const hidden = fila.querySelector(
                `input[id^="prop${sufijo}"]`
            );

            if (!hidden) {
                continue;
            }

            const datos = hidden.value.split("/");
            const apellido = datos[1] || "";
            const nombre = datos[2] || "";
            const email = (datos[10] || "").trim().toLowerCase();

            if (!email || !REGEX_EMAIL.test(email)) {
                alert(`El Email del Propietario ${apellido}, ${nombre} no tiene un formato válido (ej: nombre@gmail.com). Edítelo antes de continuar.`);
                return false;
            }

            // datos[3] = figuraPpal
            if (datos[3] === "1") {
                tieneContactoPrincipal = true;
            }
        }

        if (!tieneContactoPrincipal) {
            alert("Debe existir al menos un propietario marcado como Contacto Principal.");
            return false;
        }

        return true;
    }

    //=================================================================================================================
    // Funcion que valida que al menos en la lista se haya marcado un profesional como contacto ppal
    //=================================================================================================================
     function existeProfesional(sufijo, idProfesional) {

        const tabla = document.getElementById("tablaProfesionales" + sufijo);

        if (!tabla) {
            return false;
        }

        const filas = tabla.querySelectorAll("tr");

        for (const fila of filas) {

            const hidden = fila.querySelector(
                `input[id^="prof${sufijo}"]`
            );

            if (!hidden) {
                continue;
            }

            const datos = hidden.value.split("/");

            // datos[0] = idProfesional
            if (datos[0] === idProfesional) {
                return true;
            }
        }

        return false;
    }

    //=======================================================================================================================================
    // Funcion que valida que no haya preofesionales repetidos y que al menos uno figure como principal. Se un el modal update de expedientes
    //=======================================================================================================================================
    function validarProfesionales(sufijo) {

        const tabla = document.getElementById(
            "tablaProfesionales" + sufijo
        );

        if (!tabla) {
            return false;
        }

        const filas = tabla.querySelectorAll("tr");

        let cantidadProfesionales = 0;
        let tieneContactoPrincipal = false;

        for (const fila of filas) {

            const hidden = fila.querySelector(
                `input[id^="prof${sufijo}"]`
            );

            if (!hidden) {
                continue;
            }

            cantidadProfesionales++;

            const datos = hidden.value.split("/");

            // datos[1] = contactoPpal
            if (datos[1] === "1") {
                tieneContactoPrincipal = true;
            }
        }

        // Primero verificamos que exista al menos uno
        if (cantidadProfesionales === 0) {
            alert("Debe existir al menos un profesional asignado al expediente.");
            return false;
        }

        // Luego verificamos que al menos uno sea principal
        if (!tieneContactoPrincipal) {
            alert("Debe existir al menos un profesional marcado como Contacto Principal.");
            return false;
        }

        return true;
    }
    //=================================================================================================================
    //Funciones para manejo de adjuntos dinámico según estado y validacion de obligatoriedad solo para estado permitido
    //================================================================================================================= 
    function controlarAdjuntoPorEstado(sufijo) {
        const estado = document.getElementById(`idEstadoExpediente${sufijo}`).value;
        const rowAdjunto = document.getElementById(`rowAdjunto${sufijo}`);
        const inputFile = document.getElementById(`boletaPagoPdf${sufijo}`);

        const rowInspeccion = document.getElementById(`rowInspeccion${sufijo}`);
        const selectInspector = document.getElementById(`idInspector${sufijo}`);
        const selectEstadoInspeccion = document.getElementById(`idEstadoInspeccion${sufijo}`);

        if (estado == ESTADO_DER_CONTRUCCION_APAGAR) {
            rowAdjunto.style.display = "block";
            //inputFile.required = true;
        } else {
            rowAdjunto.style.display = "none";
            //inputFile.required = false;
            inputFile.value = ""; // limpio si cambia
        }

        if (estado == ESTADO_A_INSPECCIONAR) {
            rowInspeccion.style.display = "flex"; 
            //selectInspector.required = true;
            //selectEstadoInspeccion.required = true;

        } else {
            rowInspeccion.style.display = "none";
            // Limpiar y quitar required
            //selectInspector.required = false;
            //selectEstadoInspeccion.required = false;

            selectInspector.value = "";
            selectEstadoInspeccion.value = "";
        }
    }
    
    function validarAdjuntoAntesDeEnviar(sufijo) {
        const estado = document.getElementById(`idEstadoExpediente${sufijo}`).value;
        const inputFile = document.getElementById(`boletaPagoPdf${sufijo}`);

        if (estado == ESTADO_DER_CONTRUCCION_APAGAR) {
            if (!inputFile.files.length) {
                alert("Para el estado: DERECHO DE CONTRUCCION A PAGAR debe adjuntar un archivo PDF.");
                return false;
            }

            const archivo = inputFile.files[0];
            if (archivo.type !== "application/pdf") {
                alert("El archivo a adjuntar debe ser un PDF.");
                inputFile.value = "";
                return false;
            }
        }

        return true;
    }

    //=====================================================================================
    //Funciones para agregar y eliminar en tablas dinamicas de propietarios y profesionales
    //=====================================================================================
    function volverModoAgregarPropietario(sufijo) {

        // Salir del modo edición
        const editando = document.getElementById(
            "idPropietarioEditando" + sufijo
        );

        if (editando) {
            editando.value = "";
        }

        // Cambiar botón a Agregar
        const boton = document.getElementById(
            "btnPropietario" + sufijo
        );

        if (boton) {
            boton.innerHTML =
                "<i class='glyphicon glyphicon-plus'></i> Agregar Propietario";
            boton.title = "Agregar Propietario";
        }
    }

    function insertarPropietario(sufijo) {
        const idFilaInput = document.getElementById("idFila" + sufijo);
        let idFila = Number(idFilaInput.value);

        // Leer Datos Personales
        let nombre = document.getElementById("nombre" + sufijo).value;
        let apellido = document.getElementById("apellido" + sufijo).value;
        let cuil_cuit = document.getElementById("cuil_cuit" + sufijo).value;
        let figuraPpal = document.getElementById("figuraPpal" + sufijo).value;

        // Leer datos Contacto
        let calle = document.getElementById("calle" + sufijo).value;
        let nroCalle = document.getElementById("nroCalle" + sufijo).value;
        let piso = document.getElementById("piso" + sufijo).value;
        let dpto = document.getElementById("nroDpto" + sufijo).value;
        let areaCelular = document.getElementById("areaCelular" + sufijo).value;
        let nroCelular = document.getElementById("nroCelular" + sufijo).value;
        let email = document.getElementById("email" + sufijo).value.trim().toLowerCase();

        // Validar obligatoriedad

        // Verificar CUIT/CUIL duplicado
        const propietarioEditando = document.getElementById(
            "idPropietarioEditando" + sufijo
        ).value;

        const indiceEditando = propietarioEditando !== ""
            ? Number(propietarioEditando)
            : null;

        if (existeCuilCuitPropietario(sufijo, cuil_cuit, indiceEditando)) {
            alert("Ya existe un propietario con esa CUIL/CUIT.");
            return;
        }

        if(nombre === '') {
            alert("El Nombre del Propietario es obligatorio.");
            return;
        }

        if(apellido === '') {
            alert("El Apellido del Propietario es obligatorio.");
            return;
        }

        if(cuil_cuit === '') {
            alert("La CUIL/CUIT del Propietario es obligatoria.");
            return;
        }

        if((figuraPpal == 1) && ((areaCelular == '') || (nroCelular == ''))) {
            alert("Esta queriendo agregar un Propietario que figura como Contacto Ppal?. Por lo tanto el Télefono de Contacto es de ingreso obligatorio.");
            return;
        }

        if (email === '') {
            alert("El Email del Propietario es obligatorio.");
            document.getElementById("email" + sufijo).focus();
            return;
        }

        if (!REGEX_EMAIL.test(email)) {
            alert("El Email del Propietario no tiene un formato válido (ej: nombre@gmail.com).");
            document.getElementById("email" + sufijo).focus();
            return;
        }

        // Construir valor que se guarda en el hidden
        let valor = cuil_cuit + "/" + apellido + "/" + nombre + "/" + figuraPpal + "/" +
                    calle + "/" + nroCalle + "/" + piso + "/" + dpto + "/" +
                    areaCelular + "/" + nroCelular + "/" + email;

        // ==========================================================
        // MODIFICAR PROPIETARIO EXISTENTE
        // ==========================================================
        if (propietarioEditando !== "") {

            const indice = Number(propietarioEditando);

            // Buscar el hidden de ese propietario
            const hidden = document.getElementById(
                "prop" + sufijo + indice
            );

            if (!hidden) {
                console.error("No se encontró el propietario a modificar:", indice);
                return;
            }

            // Actualizar los datos guardados
            hidden.value = valor;

            // Actualizar la fila visual
            const fila = document.getElementById(
                "filaProp" + sufijo + indice
            );

            if (fila) {

                let ppal = (figuraPpal == 0) ? "NO" : "SI";

                fila.cells[2].innerText = cuil_cuit;
                fila.cells[3].innerText = apellido;
                fila.cells[4].innerText = nombre;
                fila.cells[5].innerText = ppal;
            }

            // Limpiar formulario
            document.getElementById("nombre" + sufijo).value = "";
            document.getElementById("apellido" + sufijo).value = "";
            document.getElementById("cuil_cuit" + sufijo).value = "";
            document.getElementById("figuraPpal" + sufijo).value = "0";
            document.getElementById("calle" + sufijo).value = "";
            document.getElementById("nroCalle" + sufijo).value = "";
            document.getElementById("piso" + sufijo).value = "";
            document.getElementById("nroDpto" + sufijo).value = "";
            document.getElementById("areaCelular" + sufijo).value = "";
            document.getElementById("nroCelular" + sufijo).value = "";
            document.getElementById("email" + sufijo).value = "";

            // Salir del modo edición
            document.getElementById(
                "idPropietarioEditando" + sufijo
            ).value = "";

            const boton = document.getElementById(`btnPropietario${sufijo}`);

            volverModoAgregarPropietario(sufijo);    

            return;
        }

        // ==========================================================
        // AGREGAR PROPIETARIO NUEVO
        // ==========================================================

        let style = (idFila % 2 !== 0) ? "sr" : "dr";
        let ppal = (figuraPpal == 0) ? "NO" : "SI";

        let fila = `
            <td class="${style}" width="2">
                <input type="hidden"
                    name="prop${sufijo}${idFila}"
                    id="prop${sufijo}${idFila}"
                    value="${valor}">
            </td>

            <td class='${style}' width='10'>
                <button type='button'
                        class='btn'
                        onclick='modificarPropietario("${sufijo}", ${idFila})'
                        title='Modificar Propietario'>
                    <i class='icon-pencil'></i>
                </button>

                <button type='button'
                        class='btn'
                        onclick='deletePropietario("${sufijo}", ${idFila})'
                        title='Borrar Propietario'>
                    <i class='icon-trash'></i>
                </button>
            </td>

            <td class="${style}" width="50">${cuil_cuit}</td>
            <td class="${style}" width="50">${apellido}</td>
            <td class="${style}" width="50">${nombre}</td>
            <td class="${style}" width="50">${ppal}</td>
            <td class="${style}" width="50"></td>
        `;

        let tr = document.createElement("tr");
        tr.id = "filaProp" + sufijo + idFila;
        tr.innerHTML = fila;

        /*document.getElementById(
            "tablaPropietarios" + sufijo
        ).appendChild(tr);*/

        document.getElementById(
            "tbodytablaPropietarios" + sufijo
        ).appendChild(tr);

        idFilaInput.value = idFila + 1;
    }

    function modificarPropietario(sufijo, indice) {
        // Obtener el propietario seleccionado
        const hidden = document.getElementById(`prop${sufijo}${indice}`);
        

        if (!hidden) {
            console.error("No se encontró el propietario:", `prop${sufijo}${indice}`);
            return;
        }
              
        // Separar los datos guardados en el hidden
        const datos = hidden.value.split('/');

        const cuilCuit    = datos[0];
        const apellido     = datos[1];
        const nombre       = datos[2];
        const ppal         = datos[3];
        const calle        = datos[4];
        const nroCalle     = datos[5];
        const piso         = datos[6];
        const nroDpto      = datos[7];
        const areaCelular  = datos[8];
        const nroCelular   = datos[9];
        const email        = datos[10];

        console.log("Propietario a modificar:", datos);

        // Cargar datos en el formulario
        document.getElementById(`cuil_cuit${sufijo}`).value = cuilCuit;
        document.getElementById(`apellido${sufijo}`).value = apellido;
        document.getElementById(`nombre${sufijo}`).value = nombre;
        document.getElementById(`calle${sufijo}`).value = calle;
        document.getElementById(`nroCalle${sufijo}`).value = nroCalle;
        document.getElementById(`piso${sufijo}`).value = piso;
        document.getElementById(`nroDpto${sufijo}`).value = nroDpto;
        document.getElementById(`areaCelular${sufijo}`).value = areaCelular;
        document.getElementById(`nroCelular${sufijo}`).value = nroCelular;
        document.getElementById(`email${sufijo}`).value = email;
        document.getElementById(`figuraPpal${sufijo}`).value = ppal;
     
        // Guardamos qué fila estamos modificando
        document.getElementById(`idPropietarioEditando${sufijo}`).value = indice;

        const boton = document.getElementById(`btnPropietario${sufijo}`);

        if (boton) {
            boton.innerHTML = "<i class='glyphicon glyphicon-ok'></i> Guardar modificación";
            boton.title = "Guardar modificación";
        }
    }

    function deletePropietario(sufijo, idFila) {

        const fila = document.getElementById(
            "filaProp" + sufijo + idFila
        );

        if (!fila) {
            return;
        }

        const hidden = document.getElementById(
            "prop" + sufijo + idFila
        );

        if (!hidden) {
            console.error("No se encontró el propietario:", idFila);
            return;
        }

        const idPropietario = hidden.dataset.idPropietario;

        // --------------------------------------------------
        // PROPIETARIO NUEVO
        // --------------------------------------------------
        if (!idPropietario) {

            if (confirm("¿Desea quitar este propietario de la lista?")) {
                fila.remove();
                volverModoAgregarPropietario(sufijo);
            }

            return;
        }

        // --------------------------------------------------
        // PROPIETARIO EXISTENTE
        // --------------------------------------------------
        const eliminarFisicamente = confirm(
            "¿Desea ELIMINAR este propietario porque fue cargado por error?\n\n" +
            "ACEPTAR = Sí, eliminarlo\n" +
            "CANCELAR = No"
        );

        // --------------------------------------------------
        // BAJA FÍSICA
        // --------------------------------------------------
        if (eliminarFisicamente) {

            const inputEliminados = document.getElementById(
                "propietariosEliminados" + sufijo
            );

            let eliminados = [];

            if (inputEliminados.value) {
                eliminados = JSON.parse(inputEliminados.value);
            }

            eliminados.push({
                idPropietario: Number(idPropietario),
                tipoBorrado: "FISICO"
            });

            inputEliminados.value = JSON.stringify(eliminados);

            fila.remove();

            volverModoAgregarPropietario(sufijo);

            return;
        }

        // --------------------------------------------------
        // SEGUNDA PREGUNTA
        // --------------------------------------------------
        const cambioTitularidad = confirm(
            "¿El propietario está siendo reemplazado por otro propietario?\n\n" +
            "ACEPTAR = Sí, cambio de titularidad\n" +
            "CANCELAR = No"
        );

        // --------------------------------------------------
        // CANCELÓ LAS DOS PREGUNTAS
        // --------------------------------------------------
        if (!cambioTitularidad) {
            return;
        }

        // --------------------------------------------------
        // BAJA POR CAMBIO DE TITULARIDAD
        // --------------------------------------------------
        const inputEliminados = document.getElementById(
            "propietariosEliminados" + sufijo
        );

        let eliminados = [];

        if (inputEliminados.value) {
            eliminados = JSON.parse(inputEliminados.value);
        }

        eliminados.push({
            idPropietario: Number(idPropietario),
            tipoBorrado: "CAMBIO_TITULARIDAD"
        });

        inputEliminados.value = JSON.stringify(eliminados);

        // NO eliminamos la fila.
        // La dejamos visible y marcamos la baja.

        fila.cells[6].innerText = "BAJA POR CAMBIO DE TITULARIDAD";

        // Marcamos la fila como baja por cambio de titularidad.
        // La baja todavía puede ser anulada antes de guardar.

        fila.cells[6].innerText = "BAJA POR CAMBIO DE TITULARIDAD";

        // Cambiamos el botón de borrar por "Anular baja"
        const botonBaja = fila.querySelector(".btn-baja-propietario");

        if (botonBaja) {
            botonBaja.innerHTML = "<i class='icon-undo'></i>";
            botonBaja.title = "Anular baja por cambio de titularidad";
            botonBaja.onclick = function () {
                anularBajaPropietario(sufijo, idFila);
            };
        }
    }


    function anularBajaPropietario(sufijo, idFila) {

        const fila = document.getElementById("filaProp" + sufijo + idFila);

        if (!fila) {
            return;
        }

        const hidden = document.getElementById("prop" + sufijo + idFila);

        if (!hidden) {
            return;
        }

        const inputEliminados = document.getElementById("propietariosEliminados" + sufijo);

        let eliminados = [];

        if (inputEliminados.value) {
            eliminados = JSON.parse(inputEliminados.value);
        }

        const idPropietario = Number(hidden.dataset.idPropietario);

        // Sacar este propietario de la lista de bajas
        eliminados = eliminados.filter(
            e => !(
                e.idPropietario === idPropietario &&
                e.tipoBorrado === "CAMBIO_TITULARIDAD"
            )
        );

        inputEliminados.value = JSON.stringify(eliminados);

        // Limpiar columna BAJA
        fila.cells[6].innerText = "";

        // Restaurar botón borrar
        const botonBaja = fila.querySelector(".btn-baja-propietario");

        if (botonBaja) {
            botonBaja.innerHTML = "<i class='icon-trash'></i>";
            botonBaja.title = "Borrar Propietario";

            botonBaja.onclick = function () {
                deletePropietario(sufijo, idFila);
            };
        }
    }


    function insertarProfesionales(sufijo){
   
        const idFilaInput = document.getElementById("idFilaProf" + sufijo);
        let idFila = Number(idFilaInput.value);

        // Leer Profesional (formato: id*Apellido,Nombre/Matrícula)
        let select = document.getElementById("idProfesional" + sufijo);
        let selectedOption = select.options[select.selectedIndex];

        let profesionalFull = selectedOption.value; 

        if(profesionalFull === ''){
            alert("El Profesional es de ingreso obligatorio.");
            return;
        }

        // Extraer ID
        let pos = profesionalFull.indexOf("*");
        let idProfesional = profesionalFull.substring(0, pos);

        if (existeProfesional(sufijo, idProfesional)) {
            alert("El profesional ya fue agregado a este expediente.");
            return;
        }

        let profesional = profesionalFull.substring(pos + 1);

        let email = selectedOption.dataset.email;

        let contactoPpal = document.getElementById("contactoPpal" + sufijo).value;

        let valor = idProfesional + "/" + contactoPpal + "/" + email;

        let style = (idFila % 2 !== 0) ? "sr" : "dr";
        let ppal = (contactoPpal == 0) ? "NO" : "SI";

        let fila = `
            <td class="${style}" width="2">
                <input type="hidden" name="prof${sufijo}${idFila}" id="prof${sufijo}${idFila}" value="${valor}">
            </td>
            <td class="${style}" width="10">
                <button type='button' class='btn btn-baja-profesional' onclick='deleteProfesional("${sufijo}", ${idFila})' title='Borrar Profesional'>
                    <i class='icon-trash'></i>
                </button>
            </td>
            <td class="${style}" width="50">${profesional}</td>
            <td class="${style}" width="50">${ppal}</td>
            <td class="${style}" width="50"></td>
        `;

        let tr = document.createElement("tr");
        tr.id = "filaProf" + sufijo + idFila;
        tr.innerHTML = fila;

        //document.getElementById("tablaProfesionales" + sufijo).appendChild(tr);
        document.getElementById(
            "tbodytablaProfesionales" + sufijo
        ).appendChild(tr);
        
        // Volver a "Seleccione Profesional"
        select.selectedIndex = 0;

        idFilaInput.value = idFila + 1;
    }

    function deleteProfesional(sufijo, idFila) {

        const fila = document.getElementById(
            "filaProf" + sufijo + idFila
        );

        if (!fila) {
            return;
        }

        const hidden = document.getElementById(
            "prof" + sufijo + idFila
        );

        if (!hidden) {
            console.error("No se encontró el profesional:", idFila);
            return;
        }

        const idProfesional = hidden.dataset.idProfesional;

        // --------------------------------------------------
        // PROFESIONAL NUEVO
        // --------------------------------------------------
        if (!idProfesional) {

            if (confirm("¿Desea quitar este profesional de la lista?")) {
                fila.remove();
            }

            return;
        }

        // --------------------------------------------------
        // PROFESIONAL EXISTENTE
        // --------------------------------------------------
        const eliminarFisicamente = confirm(
            "¿Desea ELIMINAR este profesional porque fue cargado por error?\n\n" +
            "ACEPTAR = Sí, eliminarlo\n" +
            "CANCELAR = No"
        );
        
        // --------------------------------------------------
        // BAJA FÍSICA
        // --------------------------------------------------
        if (eliminarFisicamente) {

            const inputEliminados = document.getElementById(
                "profesionalesEliminados" + sufijo
            );

            let eliminados = [];

            if (inputEliminados.value) {
                eliminados = JSON.parse(inputEliminados.value);
            }

            eliminados.push({
                idProfesional: Number(idProfesional),
                tipoBorrado: "FISICO"
            });

            inputEliminados.value = JSON.stringify(eliminados);

            fila.remove();

            return;
        }

        // --------------------------------------------------
        // SEGUNDA PREGUNTA
        // --------------------------------------------------
        const bajaProfesional = confirm(
            "¿Este profesional deja de estar asignado al expediente?\n\n" +
            "ACEPTAR = SI\n" +
            "CANCELAR = NO"
        );

        // El usuario canceló las dos preguntas
        if (!bajaProfesional) {
            return;
        }

        // --------------------------------------------------
        // BAJA LÓGICA
        // --------------------------------------------------
        const inputEliminados = document.getElementById(
            "profesionalesEliminados" + sufijo
        );

        let eliminados = [];

        if (inputEliminados.value) {
            eliminados = JSON.parse(inputEliminados.value);
        }

        eliminados.push({
            idProfesional: Number(idProfesional),
            tipoBorrado: "BAJA"
        });

        inputEliminados.value = JSON.stringify(eliminados);

        // Dejamos visible al profesional
        fila.cells[4].innerText = "CAMBIO DE TITULAR";

        // Cambiamos el botón por "anular baja"
        const botonBaja = fila.querySelector(".btn-baja-profesional");

        if (botonBaja) {
            botonBaja.innerHTML = "<i class='icon-undo'></i>";
            botonBaja.title = "Anular baja";

            botonBaja.onclick = function () {
                anularBajaProfesional(sufijo, idFila);
            };
        }
    }

    function anularBajaProfesional(sufijo, idFila) {

        const fila = document.getElementById(
            "filaProf" + sufijo + idFila
        );

        if (!fila) {
            return;
        }

        const hidden = document.getElementById(
            "prof" + sufijo + idFila
        );

        if (!hidden) {
            return;
        }

        const inputEliminados = document.getElementById(
            "profesionalesEliminados" + sufijo
        );

        let eliminados = [];

        if (inputEliminados.value) {
            eliminados = JSON.parse(inputEliminados.value);
        }

        const idProfesional = Number(hidden.dataset.idProfesional);

        // Sacar este profesional de la lista de bajas
        eliminados = eliminados.filter(
            e => !(
                e.idProfesional === idProfesional &&
                e.tipoBorrado === "BAJA"
            )
        );

        inputEliminados.value = JSON.stringify(eliminados);

        // Limpiar columna BAJA
        fila.cells[4].innerText = "";

        // Restaurar botón
        const botonBaja = fila.querySelector(".btn-baja-profesional");

        if (botonBaja) {
            botonBaja.innerHTML = "<i class='icon-trash'></i>";
            botonBaja.title = "Borrar Profesional";

            botonBaja.onclick = function () {
                deleteProfesional(sufijo, idFila);
            };
        }
    }

    //==========================================================================================
    //Validaciones de datos obligatorios de carga solo para estado ESTADO_DER_CONTRUCCION_APAGAR
    //==========================================================================================
    function validarEstadoExpediente(sufijo) {
    // Funcion que valida el ingreso obligatorio de los campos que se habilitan segun el Estado
    //   EstadoExpediente =  Liquidación Derecho Construcción Urbanismo (valor 11)
    //   EstadoExpediente =  A Inspeccionar (valor 4)
        const selectEstado = document.getElementById(`idEstadoExpediente${sufijo}`);
      
        if (!selectEstado) return true;

        // Estado = Liquidación Derecho Construcción Urbanismo
        if (selectEstado.value !== ESTADO_DER_CONTRUCCION_APAGAR && selectEstado.value !== ESTADO_A_INSPECCIONAR ) return true;

        if (selectEstado.value == ESTADO_DER_CONTRUCCION_PAGOS){

            const selectPago   = document.getElementById(`idTipoPago${sufijo}`);
            const fechaContado = document.getElementById(`fechaPagoContado${sufijo}`);
            const cantCuotas   = document.getElementById(`cantCuotas${sufijo}`);
            const fechaPrimera = document.getElementById(`fechaPagoPrimerCta${sufijo}`);
            const fechaUltima  = document.getElementById(`fechaPagoUltimaCta${sufijo}`);
 
            if (selectPago.value === "1") {
                if (!fechaContado.value) {
                    alert("Debe ingresar la fecha de pago CONTADO.");
                    return false;
                }
            } else {

                if (!cantCuotas.value || cantCuotas.value <= 1) {
                    alert("La cantidad de cuotas debe ser mayor a 1.");
                    return false;
                }

                if (!fechaPrimera.value) {
                    alert("Debe ingresar la fecha de la primera cuota.");
                    return false;
                }

                if (!fechaUltima.value) {
                    alert("Debe ingresar la fecha de la última cuota.");
                    return false;
                }
            }

            return true;
        }    
 
       if (selectEstado.value == ESTADO_A_INSPECCIONAR) {

            const selectInspector = document.getElementById(`idInspector${sufijo}`);
            const selectEstadoInspeccion = document.getElementById(`idEstadoInspeccion${sufijo}`);

            if (selectInspector && selectEstadoInspeccion) {

                const inspectorCargado = selectInspector.value !== "";
                const estadoInspeccionCargado = selectEstadoInspeccion.value !== "";

                if (inspectorCargado && !estadoInspeccionCargado) {
                    alert("Si ingresa un Inspector debe ingresar también el Estado de Inspección.");
                    return false;
                }

                if (!inspectorCargado && estadoInspeccionCargado) {
                    alert("Si ingresa un Estado de Inspección debe ingresar también el Inspector.");
                    return false;
                }
            }
        }
        
        return true;
    }

    function validarEstadosExpedienteSeleccionadosHistorico(sufijo){
        const seleccionados = [];

        //Leer estados seleccionados. Pueden ser mas de uno
        document.querySelectorAll(`#estadosExpedientesContainer${sufijo} .estado-expediente-check:checked`)
            .forEach(cb => {
                seleccionados.push(cb.value);
             });

        if (seleccionados.length === 0) {
            alert("Debe seleccionar a menos un Estado por el que paso el Expediente");
            return false;
        }

        //Armo Json para pasarlo del fontend al backend
        document.getElementById(`idEstadoExpedienteJSON${ sufijo }Hidden`).value = JSON.stringify(seleccionados);

    
        //=======================================================================
        // Validar NROEXPEDIENTE 
        // Corroborar que se ingrese segun el estado y/o tipo de Obra seleccioandos 
        //=======================================================================
        const faltaExpediente =
            document.getElementById("nroExpedienteHistorico").value == '' ||
            document.getElementById("anioExpedienteHistorico").value == '';

    
        if (!seleccionados.includes(ESTADO_DER_CONTRUCCION_PAGOS) && !faltaExpediente) {
            alert("Si ingresar el NRO. y el AÑO del Expediente debe marca el estado DERECHO CONSTRUCCION PAGO y cargar los datos requeridos para el estado.");
            return false;
        }

        if (seleccionados.includes(ESTADO_DER_CONTRUCCION_PAGOS) && faltaExpediente) {
            alert("Si marca el estado DERECHO CONSTRUCCION PAGO debe ingresar el NRO. y el AÑO del Expediente.");
            return false;
        }

        //=======================================================================
        // Validar NROPERMISO 
        // Corroborar que se ingrese segun el estado y/o tipo de Obra seleccioandos 
        //=======================================================================
        // Verifica si existe algún tipo de obra 1,3 o 6
        /*const tiposQueGeneranPermiso = TIPOS_OBRAS_GENERANPERMISO;

        const checks = document.querySelectorAll(`#tiposObrasContainer${sufijo} .tipo-obra-check`);

        const seleccionadosTiposObra = Array.from(checks)
            .filter(chk => chk.checked)
            .map(chk => parseInt(chk.value));

        const tieneTipoQueGeneraPermiso =
            seleccionadosTiposObra.some(id => tiposQueGeneranPermiso.includes(id));

        const faltaPermiso =
            document.getElementById("nroPermisoHistorico").value == '' ||
            document.getElementById("anioPermisoHistorico").value == '';


        if ((tieneTipoQueGeneraPermiso) &&
            (seleccionados.includes(ESTADO_DER_CONTRUCCION_PAGOS)) && 
            faltaPermiso) {
            alert("Si marca el estado DERECHO CONTRUCCION PAGO debe ingresar el NRO. y el AÑO del Permiso.");
           */

        //=========================================================================
        // Validar campos obligatorios segun seleccion de estado
        //=========================================================================
        // Estado = Liquidación Derecho Construcción Urbanismo
        if (!seleccionados.includes(ESTADO_DER_CONTRUCCION_APAGAR) && !seleccionados.includes(ESTADO_A_INSPECCIONAR)) return true;

        // ======================================================
        // ESTADO_DER_CONTRUCCION_APAGAR
        // ======================================================
        if (seleccionados.includes(ESTADO_DER_CONTRUCCION_PAGOS)){

            const selectPago   = document.getElementById(`idTipoPago${sufijo}`);
            const fechaContado = document.getElementById(`fechaPagoContado${sufijo}`);
            const cantCuotas   = document.getElementById(`cantCuotas${sufijo}`);
            const fechaPrimera = document.getElementById(`fechaPagoPrimerCta${sufijo}`);
            const fechaUltima  = document.getElementById(`fechaPagoUltimaCta${sufijo}`);

            if (selectPago.value === "1") {

                if (!fechaContado.value) {
                    alert("Debe ingresar la fecha de pago CONTADO.");
                    return false;
                }
            } else {

                if (!cantCuotas.value || cantCuotas.value <= 1) {
                    alert("La cantidad de cuotas debe ser mayor a 1.");
                    return false;
                }

                if (!fechaPrimera.value) {
                    alert("Debe ingresar la fecha de la primera cuota.");
                    return false;
                }

                if (!fechaUltima.value) {
                    alert("Debe ingresar la fecha de la última cuota.");
                    return false;
                }
            }

            return true;
        }    

        // ======================================================
        // ESTADO_A_INSPECCIONAR
        // ======================================================
        if (seleccionados.includes(ESTADO_A_INSPECCIONAR)){

            const selectInspector = document.getElementById(`idInspector${sufijo}`);
            const selectEstadoInspeccion = document.getElementById(`idEstadoInspeccion${sufijo}`);
            
            if (!selectInspector.value) {
                alert("Debe ingresar el Inspector.");
                return false;
            } 

            if (!selectEstadoInspeccion.value.trim()){
                alert("Debe ingresar el Estado de Inpección realizado por el Inspector.");
                return false;
            }

            return true;
        }

        return true;
    }  
    
    // Validar TipoExpediente/TipoObra antes de enviar el submit
    function validarDatosObligatoriosHistorico() {
    //Funcion que valida solo para los expedientes historico, si:
        //Tipo Obras ingresado = 7 o 8
        //  Nro y Año Expediente son de ingreso obligatorios
        //  Estado de Expediente = Derecho Construccion Pago es de ingreso obligatorio
        //Tipo Obras: 1, 3 o 6
        //  Nro y Año Permiso son de Ingreso Obligatortios
            
        
        //Leer tipos de obras seleccionados
        const checks = document.querySelectorAll(`#tiposObrasContainerHistorico .tipo-obra-check`);

        const seleccionados = Array.from(checks)
            .filter(chk => chk.checked)
            .map(chk => parseInt(chk.value));

        const requiereExpediente =
                    seleccionados.some(id => TIPOS_BLOQUEADOS_SIN_EXP.includes(id));


        const nroExpediente = document.getElementById("nroExpedienteHistorico").value.trim();
        const anioExpediente = document.getElementById("anioExpedienteHistorico").value.trim();

        const faltaExpediente =
                                nroExpediente === '' ||
                                anioExpediente === '';

      
        if (requiereExpediente) {
        
            if (faltaExpediente) {
                alert(`Para el/los Tipos de Obras seleccionados se debe ingresar el Nro. y Año de Expediente.`);
                return false;
            }  
        }
        
        const requierePermiso =
                seleccionados.some(id => TIPOS_OBRAS_GENERANPERMISO.includes(id));

        const faltaPermiso =            
                        document.getElementById("nroPermisoHistorico").value == '' ||
                        document.getElementById("anioPermisoHistorico").value == '';
        if (requierePermiso) {
            if (faltaPermiso) {
                alert(`Para el/los Tipos de Obras seleccionados se debe ingresar el Nro. y Año de Permiso.`);
                return false;
            }    
        }else{
            if(requierePermiso){
                alert(`Si ingresa el Nro. y Año de Permiso, debe seleccinal el/los Tipos de Obra: A Construir / A Demoler / RBC a Construir.`);
                return false;
            }   
        }    
        
        return true;
    }

    function actualizarVisibilidad(sufijo) {
        const selectEstado = document.getElementById(`idEstadoExpediente${sufijo}`);
        const rowDerecho = document.getElementById(`rowDerechoConstruccion${sufijo}`);
        const rowInspeccion = document.getElementById(`rowInspeccion${sufijo}`);

        if (!selectEstado || !rowDerecho || !rowInspeccion) return;

        const valor = selectEstado.value;

        if (valor === ESTADO_DER_CONTRUCCION_PAGOS) {
            rowDerecho.style.display = "block";
        } else {
            rowDerecho.style.display = "none";
        }

        if (valor === ESTADO_A_INSPECCIONAR) {
            rowInspeccion.style.display = "block";
        } else {
            rowInspeccion.style.display = "none";
        }
    }

    function actualizarTipoPago(sufijo) {
        const tipoPago   = document.getElementById(`idTipoPago${sufijo}`);
        const divContado = document.getElementById(`divContado${sufijo}`);
        const divCuotas  = document.getElementById(`divCuotas${sufijo}`);

        const cantCuotas  = document.getElementById(`cantCuotas${sufijo}`);
        const fechaPrimer = document.getElementById(`fechaPagoPrimerCta${sufijo}`);
        const fechaUltima = document.getElementById(`fechaPagoUltimaCta${sufijo}`);

        if (!tipoPago) return;

        if (tipoPago.value == "1") {

            divContado.style.display = "block";
            divCuotas.style.display = "none";

            cantCuotas.disabled = true;
            fechaPrimer.disabled = true;
            fechaUltima.disabled = true;

        } else if (tipoPago.value == "2") {

            divContado.style.display = "none";
            divCuotas.style.display = "flex";

            cantCuotas.disabled = false;
            fechaPrimer.disabled = false;
            fechaUltima.disabled = false;
        }
    }
        
    document.addEventListener("DOMContentLoaded", function () {
        ["", "Edit", "Fin"].forEach(sufijo => {

            const estado = document.getElementById(`idEstadoExpediente${sufijo}`);
            const tipoPago = document.getElementById(`idTipoPago${sufijo}`);

            estado?.addEventListener("change", () =>
                actualizarVisibilidad(sufijo)
            );

            tipoPago?.addEventListener("change", () =>
                actualizarTipoPago(sufijo)
            );

            actualizarVisibilidad(sufijo);
            actualizarTipoPago(sufijo);
        });

        // Caso Histórico: sólo depende del tipo de pago
        const tipoPagoHistorico = document.getElementById("idTipoPagoHistorico");

        tipoPagoHistorico?.addEventListener("change", () =>
            actualizarTipoPago("Historico")
        );

        actualizarTipoPago("Historico");
    });

   //=====================================================================================================================
   // Manejo de relacion entre tipos de expediente y tipos de obras. Establecer restricciones habilitando y deshabilitando
   //=====================================================================================================================
   const restriccionesPorTipoExp = {
        1: {
            prohibidas: [9],
            incompatibilidades: {
                2: [7],
                4: [7],
                6: [7]
            }
        },
        2: {
            soloPermitidas: [9]
        }
    };

    function actualizarRestricciones(sufijo) {
        const tipoExp = parseInt(document.getElementById(`idTipoExpediente${sufijo}`).value);
        const reglas = restriccionesPorTipoExp[tipoExp];
        const checks = document.querySelectorAll(`#tiposObrasContainer${sufijo} .tipo-obra-check`);
        const nroExpediente = document.getElementById(`nroExpediente${sufijo}`)?.value.trim() || "";
        const tieneNroExpediente = nroExpediente !== "";

        // ================================================
        // RESETEAR ESTADO DE CHECKBOXES DE TIPOS DE OBRAS
        // ================================================
        checks.forEach(chk => {
            chk.disabled = false;
            chk.parentElement.style.opacity = "1";
        });

        // ============================================
        // RESTRICCIÓN TIPOS 7 Y 8
        // No permitir seleccionar si entro por:
        //      Agregar expediente: Siempre bloqueados
        //      Actualizar expediente: Bloqueados si el expediente todavía no tiene número de expediente generado
        checks.forEach(chk => {
            const id = parseInt(chk.value);

            if (TIPOS_BLOQUEADOS_SIN_EXP.includes(id)) {

                const bloquear = (sufijo === "" || sufijo === "Historial") || (sufijo === "Edit" && !tieneNroExpediente);
                if (bloquear) {
                    chk.checked = false;
                    chk.disabled = true;
                    chk.parentElement.style.opacity = "0.5";
                } else {
                    chk.disabled = false;
                    chk.parentElement.style.opacity = "1";
                }
            }
        });

        if (!reglas) return;
        // ============================================
        // TIPOS PROHIBIDOS
        // Deshabilita Tipos de Obra que no pueden utilizarse para el Tipo de Expediente actual.
        // Ejemplo: TipoExp 1 -> prohibe Obra 9
        if (reglas.prohibidas) {
            reglas.prohibidas.forEach(id => {
                const chk = document.getElementById(`tipoObra${sufijo}_${id}`);

                if (chk) {
                    chk.checked = false;
                    chk.disabled = true;
                    chk.parentElement.style.opacity = "0.5";
                }
            });
        }

        // ============================================
        // SOLO TIPOS PERMITIDOS
        // Si existen restricciones de tipos permitidos, todos los demás tipos serán deshabilitados.
        // Ejemplo: TipoExp 2 -> solo permite Obra 9
        if (reglas.soloPermitidas) {
            checks.forEach(chk => {
                const id = parseInt(chk.value);

                if (!reglas.soloPermitidas.includes(id)) {
                    chk.checked = false;
                    chk.disabled = true;
                    chk.parentElement.style.opacity = "0.5";
                }
            });
        }

        // ============================================
        // INCOMPATIBILIDADES ENTRE TIPOS DE OBRA
        // ============================================
        // Permite bloquear combinaciones incompatibles entre Tipos de Obra.
        // Ejemplo: 2 -> [7] significa que:
        //   si se selecciona el tipo 2, no puede seleccionarse el tipo 7
        // Además se aplica la validación inversa:
        //   si se selecciona el tipo 7, tampoco podrá seleccionarse el tipo 2
        const seleccionados = Array.from(checks)
            .filter(chk => chk.checked)
            .map(chk => parseInt(chk.value));

        if (reglas.incompatibilidades) {
            seleccionados.forEach(sel => {
                // ============================================
                // INCOMPATIBILIDADES DEFINIDAS
                // ============================================
                if (reglas.incompatibilidades[sel]) {
                    reglas.incompatibilidades[sel].forEach(prohibido => {
                        const chk = document.getElementById(`tipoObra${sufijo}_${prohibido}`);

                        if (chk && !chk.checked) {
                            chk.disabled = true;
                            chk.parentElement.style.opacity = "0.5";
                        }
                    });
                }

                // ============================================
                // INCOMPATIBILIDADES REFLEJADAS
                // ============================================
                // Permite aplicar incompatibilidades en sentido inverso.
                // Ejemplo: si 2 bloquea 7, entonces 7 también bloquea 2
                for (const [key, values] of Object.entries(
                    reglas.incompatibilidades
                )) {
                    if (values.includes(sel)) {
                        const chk = document.getElementById(`tipoObra${sufijo}_${key}`);

                        if (chk && !chk.checked) {
                            chk.disabled = true;
                            chk.parentElement.style.opacity = "0.5";
                        }
                    }
                }
            });
        }
    }

    document.querySelectorAll('.tipo-obra-check').forEach(chk => {
    chk.addEventListener('change', function() {
            const sufijo = obtenerSufijo(this.id);
            actualizarRestricciones(sufijo);
        });
    });

    document.querySelectorAll('[id^="idTipoExpediente"]').forEach(select => {
        select.addEventListener('change', function() {
            const sufijo = obtenerSufijo(this.id);;
            actualizarRestricciones(sufijo);
        });
    });

   
    // Validar TipoExpediente/TipoObra antes de enviar el submit
    function validarCombinacionesTipoExpTipoObraAntesDeEnviar(sufijo) {
        const tipoExp = document.getElementById(`idTipoExpediente${sufijo}`).value;
        const reglas = restriccionesPorTipoExp[tipoExp];

        const checks = document.querySelectorAll(`#tiposObrasContainer${sufijo} .tipo-obra-check`);

        const seleccionados = Array.from(checks)
            .filter(chk => chk.checked)
            .map(chk => parseInt(chk.value));

        if (!reglas) return true;

        // PROHIBIDAS (ej: obra 9)
        if (reglas.prohibidas) {
            const conflicto = seleccionados.find(o => reglas.prohibidas.includes(o));
            if (conflicto) {
                alert(`No se puede seleccionar la obra ${conflicto} para este tipo de expediente`);
                return false;
            }
        }

        // SOLO PERMITIDAS (tipo 2)
        if (reglas.soloPermitidas) {
            const conflicto = seleccionados.find(o => !reglas.soloPermitidas.includes(o));
            if (conflicto) {
                alert(`Solo se permite seleccionar la obra ${reglas.soloPermitidas.join(", ")}`);
                return false;
            }
        }

        // INCOMPATIBILIDADES (ej: 2 y 7)
        if (reglas.incompatibilidades) {
            for (let i = 0; i < seleccionados.length; i++) {
                for (let j = i + 1; j < seleccionados.length; j++) {

                    const a = seleccionados[i];
                    const b = seleccionados[j];

                    if (reglas.incompatibilidades[a]?.includes(b)) {
                        alert(`No se puede combinar ${a} con ${b}`);
                        return false;
                    }

                    if (reglas.incompatibilidades[b]?.includes(a)) {
                        alert(`No se puede combinar ${b} con ${a}`);
                        return false;
                    }
                }
            }
        }

        return true;
    }

    function leerTiposSeleccionados(sufijo) {
        const seleccionados = [];

        document.querySelectorAll(`#tiposObrasContainer${sufijo} .tipo-obra-check:checked`)
            .forEach(cb => {
                seleccionados.push(cb.value);
            });

        if (seleccionados.length === 0) {
            alert("Debe seleccionar al menos un Tipo de Obra");
            return false;
        }

        document.getElementById(`idTipoObra${sufijo}`).value = JSON.stringify(seleccionados);

        return true;
    }

    //=========================================================================
    // VALIDAR PARTIDA CONTRA RAFAM AL MOMENTO DEL TIPEADO
    //=========================================================================
    async function ejecutarValidacionRAFAM(sufijo) {

        const input = document.getElementById(`nroPartida${sufijo}`);
       
        const partida = input.value.trim();
        if (!partida) return;

        const alerta = document.getElementById(`alertaPartida${sufijo}`);
        const datosDiv = document.getElementById(`datosCatastrales${sufijo}`);
        const hidden = document.getElementById(`catastroRafamHidden${sufijo}`);

        try {
            const response = await fetch(`/validar_partida?nroPartida=${partida}`);
            const data = await response.json();

            if (!data.existe) {
                alerta.style.display = "block";
                alerta.innerText = data.mensaje;

                datosDiv.innerHTML = "";
                if (hidden) hidden.value = "";
            } else {
                alerta.style.display = "none";

                const d = data.datos;

                const circ = d.circuns ?? "";
                const sec = d.seccion ?? "";
                const ch = d.chacra_nro ?? "";
                const chlet = d.chacra_let ?? "";
                const fr = d.fraccion_nro ?? "";
                const frlet = d.fraccion_let ?? "";
                const mz = d.manzana_nro ?? "";
                const mzlet = d.manzana_let ?? "";
                const par = d.parcela_nro ?? "";
                const parlet = d.parcela_let ?? "";

                const catastro = `${circ}-${sec}-CH ${ch}${chlet}-FR ${fr}${frlet}-MZ ${mz}${mzlet}-${par}${parlet}`;

                datosDiv.innerHTML = `
                    <div class="form-group col-md-12 mb-2">
                        <label><strong>CATASTRO RAFAM</strong></label>
                        <input type="text" class="form-control" value="${catastro}" title="${catastro}" disabled />
                    </div>
                `;

                if (hidden) hidden.value = catastro;
            }

        } catch (error) {
            console.error("Error validando partida", error);
        }
    }

    // ============================================================
    // CARGAR HISTORIAL COMPLETO DEL EXPEDIENTE
    // ============================================================
    async function cargarHistorialExpediente(idExpediente, idCiclo, sufijo) {

        let tabla = document.getElementById(`tablaEstados${sufijo}`);

        if (!tabla) {
            return;
        }

        // Limpiar tabla
        tabla.innerHTML = `
            <tr>
                <td colspan="4" class="titulo-tabla">
                    <strong>HISTORIAL DEL EXPEDIENTE</strong>
                </td>
            </tr>
        `;

        try {

            // Traer historial completo agrupado por ciclos
            const resp = await fetch(`/expediente/${idExpediente}/historial`);

            if (!resp.ok) {
                throw new Error("Error al cargar el historial");
            }

            const historial = await resp.json();


            // Recorrer los ciclos
            historial.forEach((ciclo) => {

                // Verificar si es el ciclo actual
                const esActual = ciclo.idCiclo == idCiclo;


                // -------------------------------------------------
                // FORMATEAR FECHAS DEL CICLO
                // Mostrar solamente DD/MM/YYYY
                // -------------------------------------------------
                let fechaInicio = "-";
                let fechaFin = "EN CURSO";

                if (ciclo.fechaInicio) {
                    fechaInicio = ciclo.fechaInicio.substring(0, 10)
                        .split("-")
                        .reverse()
                        .join("/");
                }

                if (ciclo.fechaFin) {
                    fechaFin = ciclo.fechaFin.substring(0, 10)
                        .split("-")
                        .reverse()
                        .join("/");
                }

                const escaparHtml = (texto) => String(texto)
                    .replace(/&/g, "&amp;")
                    .replace(/</g, "&lt;")
                    .replace(/>/g, "&gt;")
                    .replace(/"/g, "&quot;");

                let bloqueArchivoHtml = "";
                if (ciclo.fechaArchivo) {
                    const fechaArch = ciclo.fechaArchivo.substring(0, 10)
                        .split("-")
                        .reverse()
                        .join("/");
                    const usuarioArch = ciclo.usuarioArchivo ? ` (${escaparHtml(ciclo.usuarioArchivo)})` : "";
                    const obsArch = ciclo.observacionArchivo
                        ? ` — <em>"${escaparHtml(ciclo.observacionArchivo)}"</em>`
                        : "";

                    if (ciclo.fechaRecuperacion) {
                        const fechaRec = ciclo.fechaRecuperacion.substring(0, 10)
                            .split("-")
                            .reverse()
                            .join("/");
                        bloqueArchivoHtml = `
                            <div class="bloque-archivo-historial">
                                <i class="bi bi-archive-fill mr-1"></i>
                                <strong>Archivado:</strong> ${fechaArch}${usuarioArch}
                                &nbsp;·&nbsp;
                                <strong>Recuperado (reactivado):</strong> ${fechaRec}${obsArch}
                            </div>
                        `;
                    } else {
                        bloqueArchivoHtml = `
                            <div class="bloque-archivo-historial bloque-archivo-activo">
                                <i class="bi bi-archive-fill mr-1"></i>
                                <strong>EN ARCHIVO desde:</strong> ${fechaArch}${usuarioArch}${obsArch}
                            </div>
                        `;
                    }
                }


                // -------------------------------------------------
                // ENCABEZADO DEL CICLO
                // -------------------------------------------------
                let rowCiclo = document.createElement("tr");

                rowCiclo.innerHTML = `
                    <td colspan="4" class="titulo-ciclo">

                        <div style="display: flex; justify-content: space-between; align-items: center;">

                            <div class="titulo-ciclo-nombre">
                                CICLO ${ciclo.nroCiclo}
                                ${esActual ? " (ACTUAL)" : ""}
                            </div>

                            <div class="titulo-ciclo-fechas">
                                <strong>Inicio:</strong> ${fechaInicio}
                                &nbsp;&nbsp;&nbsp;
                                <strong>Fin:</strong> ${fechaFin}
                            </div>

                        </div>

                        <div class="titulo-ciclo-motivo">
                            ${ciclo.motivo ? escaparHtml(ciclo.motivo) : ""}
                        </div>
                        ${bloqueArchivoHtml}

                    </td>
                `;

                tabla.appendChild(rowCiclo);


                // -------------------------------------------------
                // ENCABEZADO DE ESTADOS
                // -------------------------------------------------
                let rowCabecera = document.createElement("tr");

                rowCabecera.innerHTML = `
                    <td class="hr" width="10" align="left"></td>
                    <td class="hr" width="50" align="left">
                        <strong>ESTADO</strong>
                    </td>
                    <td class="hr" width="50" align="left">
                        <strong>FECHA CAMBIO</strong>
                    </td>
                    <td class="hr" width="50" align="left">
                        <strong>USUARIO</strong>
                    </td>
                `;

                tabla.appendChild(rowCabecera);


                // -------------------------------------------------
                // ESTADOS DEL CICLO
                // -------------------------------------------------
                if (ciclo.estados && ciclo.estados.length > 0) {

                    ciclo.estados.forEach((p, idx) => {

                        let style = (idx % 2 === 0) ? "dr" : "sr";

                        let detallePartes = [];
                        if (p.inspector) {
                            detallePartes.push(`<strong>Inspector:</strong> ${escaparHtml(p.inspector)}`);
                        }
                        if (p.estadoInspeccion) {
                            detallePartes.push(`<strong>Inspección:</strong> ${escaparHtml(p.estadoInspeccion)}`);
                        }
                        if (p.observaciones) {
                            detallePartes.push(`<strong>Obs.:</strong> ${escaparHtml(p.observaciones)}`);
                        }
                        let subDetalle = detallePartes.length > 0
                            ? `<div class="text-muted" style="font-size: 11px; margin-top: 2px;">${detallePartes.join(" &nbsp;·&nbsp; ")}</div>`
                            : "";

                        let fila = `
                            <td class='${style}' width='10'></td>
                            <td class='${style}' width='50' align='left'>
                                ${escaparHtml(p.nombre)}
                                ${subDetalle}
                            </td>
                            <td class='${style}' width='50' align='left'>
                                ${p.fecha}
                            </td>
                            <td class='${style}' width='50' align='left'>
                                ${escaparHtml(p.usuario)}
                            </td>
                        `;

                        let row = document.createElement("tr");

                        row.innerHTML = fila;

                        tabla.appendChild(row);
                    });

                } else {

                    // El ciclo existe pero no tiene estados
                    let rowSinEstados = document.createElement("tr");

                    rowSinEstados.innerHTML = `
                        <td colspan="4" class="dr" align="center">
                            Sin estados registrados
                        </td>
                    `;

                    tabla.appendChild(rowSinEstados);
                }

            });

        } catch (err) {

            console.error("Error cargando historial: ", err);

            alert("No se pudo cargar el historial del expediente");
        }
    }