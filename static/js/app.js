//======================================================================
// Funcion que se usa para realizar la máscara del CUIT/CUIL con formato:
// **-********-*
//======================================================================
function handleMask(event, mask) {
    const input = event.target;

    // Obtener solo números
    let digits = input.value.replace(/\D/g, "");

    // Limitar a la cantidad de dígitos permitidos
    const max = (mask.match(/9/g) || []).length;
    digits = digits.slice(0, max);

    // Aplicar máscara
    input.value = applyMask(digits, mask);

    // Posicionar cursor al final
    const pos = input.value.length;
    input.setSelectionRange(pos, pos);
}

function applyMask(digits, mask) {
    let out = "";
    let i = 0;

    for (const m of mask) {
        if (m === "9") {
            if (digits[i] !== undefined) {
                out += digits[i];
                i++;
            }
        } else {
            // Solo agregar separadores si todavía quedan números
            if (i < digits.length) {
                out += m;
            }
        }
    }

    return out;
}
//======================================================================
// Fin máscara
//======================================================================

//======================================================================
//Funcion para cerrar ventanas modales
//======================================================================
function cerrarModal(idModal) {
       var modal = document.getElementById(idModal);
       modal.style.display = "none"; //  o modal.classList.remove('show');
       //  Ocultar el fondo oscuro:
       //  document.querySelector('.modal-overlay').style.display = 'none';
}

//======================================================================
// Función para cerrar el modal al hacer clic fuera de él (opcional)
//======================================================================
window.onclick = function(event) {
       var modals = document.getElementsByClassName('modal');
       for (var i = 0; i < modals.length; i++) {
         if (event.target == modals[i]) {
           modals[i].style.display = "none";
         }
       }
}

$(document).ready(function () {
    //======================================================================
    // MODAL INSPECTOR 
    //======================================================================
    $('#update_Inspector').on('show.bs.modal', function (event) {
        let button = $(event.relatedTarget);
        let id = button.data('id');
        let nombre = button.data('nombre');
        let apellido = button.data('descripcion');

        let modal = $(this);
        modal.find('#IDINSPECTOREditHIDDEN').val(id);
        modal.find('#NOMBREEdit').val(nombre);
        modal.find('#APELLIDOEdit').val(apellido);
    });

    $('#delete_Inspector').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let apellido = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDINSPECTORDelHIDDEN').val(id);

            // Cambiar el título
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Inspector: ' + apellido +  ','  + nombre + ' ?');
            modal.find('#NOMBREDel').val(nombre);
            modal.find('#APELLIDODel').val(apellido);
    });

//======================================================
// MODAL EXPEDIENTE
//======================================================
    async function cargarProfesionalesModal(idExpediente, sufijo) {
        const tbody = document.getElementById(`tbodytablaProfesionales${sufijo}`);

        if (!tbody) {
            console.error(`No se encontró tbodytablaProfesionales${sufijo}`);
            return;
        }

        // Limpiar solamente las filas dinámicas
        tbody.innerHTML = "";

        try {

            const resp = await fetch(`/expediente/${idExpediente}/profesionales`);

            if (!resp.ok) {
                throw new Error("Error al cargar profesionales");
            }

            const profesionales = await resp.json();

            profesionales.forEach((p, idx) => {

                const idFila = idx + 1;

                const style = (idx % 2 === 0) ? "dr" : "sr";
                const ppal = (p.contactoPpal == 1) ? "SI" : "NO";

                const fila = `
                    <td class='${style}' width='2'>
                        <input type='hidden'
                            name='prof${sufijo}${idFila}'
                            id='prof${sufijo}${idFila}'
                            data-id-profesional='${p.idProfesional}'
                            value='${p.idProfesional}/${p.contactoPpal}/${p.email}'>
                    </td>

                    <td class='${style}' width='10'>
                        <button type='button'
                                class='btn btn-baja-profesional'
                                onclick='deleteProfesional("${sufijo}", ${idFila})'
                                title='Borrar Profesional'>
                            <i class='icon-trash'></i>
                        </button>
                    </td>

                    <td class='${style}' width='50' align='left'>
                        ${p.apellido}, ${p.nombre} /Mat. ${p.matricula}
                    </td>

                    <td class='${style}' width='50' align='left'>
                        ${ppal}
                    </td>

                    <td class='${style}' width='50' align='left'></td>
                `;

                const row = document.createElement("tr");

                row.id = `filaProf${sufijo}${idFila}`;

                row.innerHTML = fila;

                // Agregar la fila al tbody
                tbody.appendChild(row);
            });

            // El próximo profesional comienza después de los existentes
            document.getElementById(`idFilaProf${sufijo}`).value =
                profesionales.length + 1;

        } catch (err) {

            console.error("Error cargando profesionales: ", err);
            alert("No se pudieron cargar los profesionales");
        }
    }    

    async function cargarPropietariosModal(idExpediente, sufijo) {
        const tbody = document.getElementById(`tbodytablaPropietarios${sufijo}`);

        if (!tbody) {
            console.error(`No se encontró tbodytablaPropietarios${sufijo}`);
            return;
        }

        // Limpiar solamente las filas dinámicas
        tbody.innerHTML = "";

        try {

            const respProp = await fetch(`/expediente/${idExpediente}/propietarios`);

            if (!respProp.ok) {
                throw new Error("Error al cargar propietarios");
            }

            const propietarios = await respProp.json();

            propietarios.forEach((p, idx) => {

                const idFila = idx + 1;

                const style = (idx % 2 === 0) ? "dr" : "sr";
                const figura = (p.ppal == 1) ? "SI" : "NO";

                // Armamos los datos del propietario.
                // Si algún campo viene NULL o undefined, se guarda como vacío.
                const datosPropietario =
                    `${p.cuil_cuit ?? ""}/${p.apellido ?? ""}/${p.nombre ?? ""}/${p.ppal ?? ""}/${p.calle ?? ""}/${p.nroCalle ?? ""}/${p.piso ?? ""}/${p.nroDpto ?? ""}/${p.areaCelular ?? ""}/${p.nroCelular ?? ""}/${p.email ?? ""}`;

                // Escapamos el valor para poder colocarlo dentro del atributo HTML
                const datosPropietarioSeguro = datosPropietario
                    .replace(/&/g, "&amp;")
                    .replace(/'/g, "&#39;")
                    .replace(/"/g, "&quot;")
                    .replace(/</g, "&lt;")
                    .replace(/>/g, "&gt;");

                const fila = `
                    <td class='${style}' width='2'>
                        <input type='hidden'
                            name='prop${sufijo}${idFila}'
                            id='prop${sufijo}${idFila}'
                            data-id-propietario='${p.idPropietario}' 
                            value='${datosPropietarioSeguro}'>
                    </td>

                    <td class='${style}' width='10'>
                        <button type='button'
                                class='btn' 
                                onclick='modificarPropietario("${sufijo}", ${idFila})' 
                                title='Modificar Propietario'>
                            <i class='icon-pencil'></i>
                        </button>

                        <button type='button'
                                class='btn btn-baja-propietario' 
                                onclick='deletePropietario("${sufijo}", ${idFila})' 
                                title='Borrar Propietario'>
                            <i class='icon-trash'></i>
                        </button>
                    </td>

                    <td class='${style}' width='50' align='left'>${p.cuil_cuit ?? ""}</td>
                    <td class='${style}' width='50' align='left'>${p.apellido ?? ""}</td>
                    <td class='${style}' width='50' align='left'>${p.nombre ?? ""}</td>
                    <td class='${style}' width='50' align='left'>${figura}</td>
                    <td class='${style}' width='50' align='left'></td>
                `;

                const row = document.createElement("tr");

                row.id = `filaProp${sufijo}${idFila}`;
                row.innerHTML = fila;

                // Agregar al tbody, NO a la tabla
                tbody.appendChild(row);
            });

            // El próximo propietario comienza después de los existentes
            document.getElementById(`idFila${sufijo}`).value =
                propietarios.length + 1;

        } catch (err) {

            console.error("Error cargando propietarios: ", err);
            alert("No se pudieron cargar los propietarios");
        }
    }

    function limpiarTiposObra(sufijo) {
        document.querySelectorAll(`#tiposObrasContainer${sufijo} .tipo-obra-check`)
            .forEach(chk => {
                chk.checked = false;
                chk.disabled = false;
                chk.parentElement.style.opacity = "1";
            });

        const hiddenTipoObra = document.getElementById(`idTipoObra${sufijo}`);
        if (hiddenTipoObra) {
            hiddenTipoObra.value = "";
        }
    }

    $('#add_Expediente').on('shown.bs.modal', function () {
        actualizarVisibilidad("");
        actualizarTipoPago("");
        actualizarRestricciones("");
    });

    $('#add_Expediente').on('hidden.bs.modal', function () {
        const form = this.querySelector('form');

        if (form) {
            form.reset();
        }

        // Limpiar tablas dinámicas
        $('#tbodytablaPropietarios').empty();
        $('#tbodytablaProfesionales').empty();

        // Desmarcar tipos de obra sin borrar los checkboxes del DOM
        limpiarTiposObra("");

        // Limpiar datos catastrales / RAFAM
        const datosDiv = document.getElementById("datosCatastrales");

        if (datosDiv) {
            datosDiv.innerHTML = "";
        }

        // Ocultar y limpiar alerta de RAFAM
        const alerta = document.getElementById("alertaPartida");

        if (alerta) {
            alerta.style.display = "none";
            alerta.innerText = "";
        }

        actualizarVisibilidad("");
        actualizarTipoPago("");
        actualizarRestricciones("");

    });

    $('#add_ExpedienteHistorico').on('shown.bs.modal', function () {
       // actualizarVisibilidad("Historico");
        actualizarTipoPago("Historico");
        actualizarRestricciones("Historico");
    });

    $('#add_ExpedienteHistorico').on('hidden.bs.modal', function () {
        const form = this.querySelector('form');

        if (form) {
            form.reset();
        }

        // Limpiar tablas dinámicas
        $('#tbodytablaPropietariosHistorico').empty();
        $('#tbodytablaProfesionalesHistorico').empty();

        // Desmarcar tipos de obra sin borrar los checkboxes del DOM
        limpiarTiposObra("Historico");

        // Limpiar datos catastrales / RAFAM
        const datosDiv = document.getElementById("datosCatastralesHistorico");

        if (datosDiv) {
            datosDiv.innerHTML = "";
        }

        // Ocultar y limpiar alerta de RAFAM
        const alerta = document.getElementById("alertaPartidaHistorico");

        if (alerta) {
            alerta.style.display = "none";
            alerta.innerText = "";
        }

      //  actualizarVisibilidad("Historico");
        actualizarTipoPago("Historico");
        actualizarRestricciones("Historico");

    });
    
    $('#update_Expediente').on('shown.bs.modal', function () {
        actualizarVisibilidad("Edit");
        actualizarTipoPago("Edit");
        controlarAdjuntoPorEstado("Edit");
    });

    $('#update_Expediente').on('show.bs.modal', async function (event) {
        //Cargar datos backend
        let button = $(event.relatedTarget);
        
        let idExpediente = button.data('id');
        let idCiclo = button.data('idciclo');
     // let esFinalizado = button.data('finalizado');
        let nroLegajo = button.data('nrolegajo');
        let nroExpediente = button.data('nroexpediente');
        let nroPartida = button.data('nropartida');
        let catastroRafam = button.data('catastrorafam');
        let nroExpedienteMesaEntrada = button.data('nroexpedientemesaentr');
        let anioMesaEntrada = button.data('aniomesaentr');
        let sucesion = button.data('sucesion');
        let idTipoExpediente = button.data('idtipoexpediente');
        let observaciones = button.data('observaciones');
        let idEstadoExpediente = button.data('idestadoexpediente');
        let nroPermiso = button.data('nropermiso');
        let idTipoPago = button.data('idtipopago');
        let cantCuotas = button.data('cantcuotas');
        let fechaPagoPrimerCta = button.data('fechapagocta1');
        let fechaPagoUltimaCta = button.data('fechaultimacta');
        let fechaPagoContado = button.data('fechapagocdo');
        let idInspector = button.data('idinspector');
        let idEstadoInspeccion = button.data('idestadoinspeccion');

        const tiposObraStr = button.data('tiposobra'); 
        
        // Propietarios eliminados durante esta modificación
        document.getElementById("propietariosEliminadosEdit").value = "[]";
        // Profesionales eliminados durante esta modificación
        document.getElementById("profesionalesEliminadosEdit").value = "[]";

        // Limpiar todos los checks de tipo de obras
        limpiarTiposObra("Edit");  

        const datosDiv = document.getElementById("datosCatastralesEdit");
            
        let modal = $(this);

        modal.find('#IDEXPEDIENTEEditHIDDEN').val(idExpediente);
        modal.find('#nroLegajoEdit').val(nroLegajo);
        modal.find('#nroExpedienteEdit').val(nroExpediente);
        modal.find('#nroPermisoEdit').val(nroPermiso);
        modal.find('#nroPartidaEdit').val(nroPartida);
    
        // Verificar que mostrar si la partida existe o no en rafam al momento de crear el expediente
        if (catastroRafam != null && catastroRafam !== "" && catastroRafam != "None") { 
             datosDiv.innerHTML = `
                    <div class="form-group col-md-12 mb-2">
                        <label><strong>CATASTRO RAFAM</strong></label>
                        <input type="text" class="form-control" value="${catastroRafam}" title="${catastroRafam}"disabled />
                    </div>
                `;
        }else{
            const alerta = document.getElementById("alertaPartidaEdit");
            alerta.style.display = "block";
            alerta.innerText = "La Partida No Existe en Rafam";
                
            datosDiv.innerHTML = "";
        }    

        modal.find('#nroExpedienteMesaEntradaEdit').val(nroExpedienteMesaEntrada);
        modal.find('#anioMesaEntradaEdit').val(anioMesaEntrada);
        modal.find('#sucesionEdit').val(sucesion);
        modal.find('#idTipoExpedienteEdit').val(idTipoExpediente);
        modal.find('#observacionesEdit').val(observaciones);
        modal.find('#idEstadoExpedienteEdit').val(idEstadoExpediente);
        modal.find('#IDESTADOEXPEDIENTEEditHIDDEN').val(idEstadoExpediente);
        modal.find('#idInspectorEdit').val(idInspector);
        modal.find('#idEstadoInspeccionEdit').val(idEstadoInspeccion);
        modal.find('#idTipoPagoEdit').val(idTipoPago);
        /*modal.find('#cantCuotasEdit').val(cantCuotas);
        modal.find('#fechaPagoPrimerCtaEdit').val(fechaPagoPrimerCta);
        modal.find('#fechaPagoUltimaCtaEdit').val(fechaPagoUltimaCta);
        modal.find('#fechaPagoContadoEdit').val(fechaPagoContado);
        */

        // =====================================================
        // NORMALIZAR CANTIDAD DE CUOTAS
        // =====================================================
        const cuotasNormalizadas = cantCuotas == null
            ? ""
            : String(cantCuotas).trim();

        if (
            ["", "none", "null", "undefined"].includes(
                cuotasNormalizadas.toLowerCase()
            )
        ) {
            modal.find('#cantCuotasEdit').val("");
        } else {
            modal.find('#cantCuotasEdit').val(cuotasNormalizadas);
        }

        // =====================================================
        // NORMALIZAR FECHAS DE PAGO
        // =====================================================
        function normalizarCampoVacio(valor) {
            if (valor == null) {
                return "";
            }

            const valorNormalizado = String(valor).trim();

            if (
                ["", "none", "null", "undefined"].includes(
                    valorNormalizado.toLowerCase()
                )
            ) {
                return "";
            }

            return valor;
        }

        modal.find('#fechaPagoPrimerCtaEdit').val(fechaPagoPrimerCta == null || ["none", "null", "undefined"].includes(String(fechaPagoPrimerCta).trim().toLowerCase())
            ? ""
            : fechaPagoPrimerCta
            );

        modal.find('#fechaPagoUltimaCtaEdit').val(fechaPagoUltimaCta == null || ["none", "null", "undefined"].includes(String(fechaPagoUltimaCta).trim().toLowerCase())
            ? ""
            : fechaPagoUltimaCta
            );

        modal.find('#fechaPagoContadoEdit').val(fechaPagoContado == null || ["none", "null", "undefined"].includes( String(fechaPagoContado).trim().toLowerCase())
            ? ""
            : fechaPagoContado
            );

        if (tiposObraStr) {
            const tiposArray = tiposObraStr.toString().split(',').map(Number);

            // Marcar checks
            tiposArray.forEach(id => {
                const checkbox = document.getElementById(`tipoObraEdit_${id}`);
                /*alert(
                    "ID que busco: tipoObraEdit_" + id +
                    "\n\nCheckbox encontrado: " + (checkbox ? "SI" : "NO")
                );*/
                if (checkbox) {
                    checkbox.checked = true;
                }
            });

            // Actualizar hidden (CLAVE para el submit)
            document.getElementById("idTipoObraEdit").value = JSON.stringify(tiposArray);
        }

        // Validar combinaciones
        setTimeout(() => {
            // PRIMERO: validar exactamente lo que vino de la DB
            if (!validarCombinacionesTipoExpTipoObraAntesDeEnviar("Edit")) { 
                alert("El expediente tiene combinaciones inválidas guardadas. Verifique la información cargada.");
            }

            // DESPUÉS: aplicar las restricciones visuales
            actualizarRestricciones("Edit");
        }, 0);

        // Cargar HISTORIAL DEL EXPEDIENTE
        await cargarHistorialExpediente(idExpediente, idCiclo, `Edit`);
        
        // Propietarios
        await cargarPropietariosModal(idExpediente,"Edit");

        // Profesionales
        await cargarProfesionalesModal(idExpediente,"Edit");
    });

    $('#update_ExpedienteFinalizado').on('show.bs.modal', async function (event) {
         //Cargar datos backend
        let button = $(event.relatedTarget);
        
        let idExpediente = button.data('id');
        let idCiclo = button.data('idciclo');
        //let esFinalizado = button.data('finalizado');
        let nroLegajo = button.data('nrolegajo');
        let nroExpediente = button.data('nroexpediente');
        let nroPartida = button.data('nropartida');
        let catastroRafam = button.data('catastrorafam');
        let nroExpedienteMesaEntrada = button.data('nroexpedientemesaentr');
        let anioMesaEntrada = button.data('aniomesaentr');
        let sucesion = button.data('sucesion');
        let idTipoExpediente = button.data('idtipoexpediente');
        let observaciones = button.data('observaciones');
        let idEstadoExpediente = button.data('idestadoexpediente');
        let nroPermiso = button.data('nropermiso');
        let  tiposObraStr = button.data('tiposobra'); 
        let idTipoPago = button.data('idtipopago');
        let cantCuotas = button.data('cantcuotas');
        let fechaPagoPrimerCta = button.data('fechapagocta1');
        let fechaPagoUltimaCta = button.data('fechaultimacta');
        let fechaPagoContado = button.data('fechapagocdo');
        let idInspector = button.data('idinspector');
        let idEstadoInspeccion = button.data('idestadoinspeccion');
        let enArchivo = button.data('enarchivo');
        let fechaArchivo = button.data('fechaarchivo');
        let obsArchivo = button.data('obsarchivo');

         // Limpiar todos los checks de tipo de obras
        limpiarTiposObra("Fin1"); 
        
        const datosDiv = document.getElementById("datosCatastralesFin");
            
        let modal = $(this);

        // Mostrar u ocultar alerta si el expediente está en archivo
        const alertaArchivo = modal.find('#alertaEnArchivoFin');
        const detalleArchivo = modal.find('#detalleArchivoFin');
        if (String(enArchivo) === '1') {
            let textoDetalle = '';
            if (fechaArchivo) {
                textoDetalle += ` (Archivado el ${fechaArchivo}`;
                if (obsArchivo) {
                    textoDetalle += ` - ${obsArchivo}`;
                }
                textoDetalle += '). ';
            }
            detalleArchivo.text(textoDetalle);
            alertaArchivo.show();
        } else {
            detalleArchivo.text('');
            alertaArchivo.hide();
        }

        modal.find('#IDEXPEDIENTEFinHIDDEN').val(idExpediente);
        modal.find('#nroLegajoFin1').val(nroLegajo);
        modal.find('#nroExpedienteFin1').val(nroExpediente);
        modal.find('#nroPermisoFin1').val(nroPermiso);
        modal.find('#nroPartidaFin1').val(nroPartida);
    
        // Verificar que mostrar si la partida existe o no en rafam al momento de crear el expediente
        if (catastroRafam != null && catastroRafam !== "" && catastroRafam != "None") { 
             datosDiv.innerHTML = `
                    <div class="form-group col-md-12 mb-2">
                        <label><strong>CATASTRO RAFAM</strong></label>
                        <input type="text" class="form-control" value="${catastroRafam}" title="${catastroRafam}"disabled />
                    </div>
                `;
        }else{
            const alerta = document.getElementById("alertaPartidaFin");
            alerta.style.display = "block";
            alerta.innerText = "La Partida No Existe en Rafam";
                
            datosDiv.innerHTML = "";
        }    

        modal.find('#nroExpedienteMesaEntradaFin1').val(nroExpedienteMesaEntrada);
        modal.find('#anioMesaEntradaFin1').val(anioMesaEntrada);
        modal.find('#sucesionFin1').val(sucesion);
        modal.find('#idTipoExpedienteFin1').val(idTipoExpediente);
        modal.find('#observacionesFin1').val(observaciones);
        modal.find('#idEstadoExpedienteFin1').val(idEstadoExpediente);
        modal.find('#IDESTADOEXPEDIENTEFinHIDDEN').val(idEstadoExpediente);
        modal.find('#idInspectorFin1').val(idInspector);
        modal.find('#idEstadoInspeccionFin1').val(idEstadoInspeccion);
        modal.find('#idTipoPagoFin1').val(idTipoPago);
        modal.find('#cantCuotasFin1').val(cantCuotas);
        modal.find('#fechaPagoPrimerCtaFin1').val(fechaPagoPrimerCta);
        modal.find('#fechaPagoUltimaCtaFin1').val(fechaPagoUltimaCta);
        modal.find('#fechaPagoContadoFin1').val(fechaPagoContado);

        if (tiposObraStr) {
            const tiposArray = tiposObraStr.toString().split(',').map(Number);

            // Marcar checks
            tiposArray.forEach(id => {
                const checkbox = document.getElementById(`tipoObraFin1_${id}`);
                /*alert(
                    "ID que busco: tipoObraEdit_" + id +
                    "\n\nCheckbox encontrado: " + (checkbox ? "SI" : "NO")
                );*/
               if (checkbox) {
                    checkbox.checked = true;
                }
            });

            // Actualizar hidden (CLAVE para el submit)
            document.getElementById("idTipoObraFin").value = JSON.stringify(tiposArray);
        }

        // Cargar HISTORIAL DEL EXPEDIENTE
        await cargarHistorialExpediente(idExpediente, idCiclo, `Fin`);
        
        // Propietarios
        await cargarPropietariosModal(idExpediente,"Fin");

        // Profesionales
        await cargarProfesionalesModal(idExpediente,"Fin");
    });

    $('#delete_Expediente').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nroExpediente = button.data('nroexpediente');
            
            let modal = $(this);
            modal.find('#IDEXPEDIENTEDelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Expediente: ' +  nroExpediente );     
    });

    $('#archivar_Expediente').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nroLegajo = button.data('nrolegajo') || '-';
            let nroExpediente = button.data('nroexpediente') || 'No generado';
            let propietario = button.data('propietario') || '-';

            let modal = $(this);
            modal.find('#IDEXPEDIENTEArchivarHIDDEN').val(id);
            modal.find('#archivarNroLegajo').text(nroLegajo);
            modal.find('#archivarNroExpediente').text(nroExpediente);
            modal.find('#archivarPropietario').text(propietario);
            modal.find('#observacionArchivo').val('');
    });

//======================================================
// MODAL ESTADO EXPEDIENTE
//======================================================
    $('#update_EstadoExpediente').on('show.bs.modal', function (event) {
        let button = $(event.relatedTarget);
        let id = button.data('id');
        let nombre = button.data('nombre');
        let descripcion = button.data('descripcion');

        let modal = $(this);
        modal.find('#IDESTADOEXPEDIENTEEditHIDDEN').val(id);
        modal.find('#NOMBREEdit').val(nombre);
        modal.find('#DESCRIPCIONEdit').val(descripcion);
    });

    $('#delete_EstadoExpediente').on('show.bs.modal', function (event) {
        let button = $(event.relatedTarget);
        let id = button.data('id');
        let nombre = button.data('nombre');
        let descripcion = button.data('descripcion');

        let modal = $(this);
        modal.find('#IDESTADOEXPEDIENTEDelHIDDEN').val(id);
        modal.find('.modal-title2').text('¿Estás seguro de eliminar el Estado: ' + nombre + ' de los Expediente ?');     
    });

//======================================================
// MODAL ESTADO INSPECCION
//======================================================
    $('#update_EstadoInspeccion').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDESTADOINSPECCIONEditHIDDEN').val(id);
            modal.find('#NOMBREEdit').val(nombre);
            modal.find('#DESCRIPCIONEdit').val(descripcion);
    });

    $('#delete_EstadoInspeccion').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDESTADOINSPECCIONDelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Estado: ' + nombre + ' de las Inspecciones ?');     
    });

//======================================================
// MODAL TIPO EXPEDIENTE
//======================================================
    $('#update_TipoExpediente').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOEXPEDIENTEEditHIDDEN').val(id);
            modal.find('#NOMBREEdit').val(nombre);
            modal.find('#DESCRIPCIONEdit').val(descripcion);
    });

    $('#delete_TipoExpediente').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOEXPEDIENTEDelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Tipo: ' + nombre + ' de Expediente ?');     
    });
        
//======================================================
// MODAL TIPO OBRA
//======================================================
    $('#update_TipoObra').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOOBRAEditHIDDEN').val(id);
            modal.find('#NOMBREEdit').val(nombre);
            modal.find('#DESCRIPCIONEdit').val(descripcion);
    });

    $('#delete_TipoObra').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOOBRADelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Tipo: ' + nombre + ' de Obra ?');     
    });

//======================================================
// MODAL TIPO PROFESION
//======================================================
    $('#update_TipoProfesion').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOPROFESIONEditHIDDEN').val(id);
            modal.find('#NOMBREEdit').val(nombre);
            modal.find('#DESCRIPCIONEdit').val(descripcion);
    });

    $('#delete_TipoProfesion').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let descripcion = button.data('descripcion');

            let modal = $(this);
            modal.find('#IDTIPOPROFESIONDelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Tipo de Profesión: ' + nombre + ' ?');     
    });
    
//======================================================
// MODAL PROFESIONAL
//======================================================
    $('#update_Profesional').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let nombre = button.data('nombre');
            let apellido = button.data('apellido');
            let cuil = button.data('cuil');
            let calle = button.data('calle');
            let nrocalle = button.data('nrocalle');
            let piso = button.data('piso');
            let dpto = button.data('dpto');
            let areacel = button.data('areacel');
            let nrocel = button.data('nrocel');
            let idtipoprofesion = button.data('idtipoprof');
            let matricula = button.data('matricula');
            let razonsocial = button.data('razonsocial');
            let mail = button.data('mail');
            let mailAlternativo = button.data('mailalternativo');
        
            let modal = $(this);

            modal.find('#IDPROFESIONALEditHIDDEN').val(id);
            modal.find('#apellidoEdit').val(apellido);
            modal.find('#nombreEdit').val(nombre);
            modal.find('#cuil_cuitEdit').val(cuil);
            modal.find('#calleEdit').val(calle);
            modal.find('#nroCalleEdit').val(nrocalle);
            modal.find('#pisoEdit').val(piso);
            modal.find('#dptoEdit').val(dpto);
            modal.find('#areaCelularEdit').val(areacel);
            modal.find('#nroCelularEdit').val(nrocel);
            modal.find('#idTipoProfesionEdit').val(idtipoprofesion);
            //modal.find('.modal-body #IdTipoProfesionEdit').val(idtipoprofesion);

            modal.find('#matriculaEdit').val(matricula);
            modal.find('#razonSocialEdit').val(razonsocial);
            modal.find('#emailEdit').val(mail && mail !== 'None' ? mail : '');
            modal.find('#emailAlternativoEdit').val(mailAlternativo && mailAlternativo !== 'None' ? mailAlternativo : '');

            if (cuil != "") {
                document.getElementById("cuil_cuitEdit").disabled = true;
            } else{
                document.getElementById("cuil_cuitEdit").disabled = false;
            }

    });

    $('#delete_Profesional').on('show.bs.modal', function (event) {
            let button = $(event.relatedTarget);
            let id = button.data('id');
            let apellido = button.data('apellido');
            let nombre = button.data('nombre');
            
            let modal = $(this);
            modal.find('#IDPROFESIONALDelHIDDEN').val(id);
            modal.find('.modal-title2').text('¿Estás seguro de eliminar el Profesional: ' + apellido + ', ' + nombre );     
    });
});

//======================================================
// Funcion generica para los modales DELETE.
//======================================================
async function eliminarEntidad(url, mensajeExitoDefault) {
    try {
        const response = await fetch(url, {
            method: "DELETE",
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message || mensajeExitoDefault);
            location.reload();
        } else {
            alert(data.detail || data.error || "Error al eliminar");
        }

    } catch (error) {
        console.error(error);
        alert("Error de conexión con el servidor");
    }
}
