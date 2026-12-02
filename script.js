const nombres = [
    "TALLERES", "SAN BERNABÉ", "UNIDAD MODELO", "AZTLÁN", "PENITENCIARÍA", 
    "ALFONSO REYES", "MITRAS", "SIMÓN BOLÍVAR", "HOSPITAL", "EDISON", "CENTRAL", 
    "CUAUHTÉMOC", "DEL GOLFO", "FÉLIX U.GÓMEZ", "PARQUE FUNDIDORA", "Y GRIEGA", 
    "ELOY CAVAZOS", "LERDO DE TEJEDA", "EXPOSICIÓN", "SENDERO", "SANTIAGO TAPIA", 
    "SAN NICOLÁS", "ANÁHUAC", "UNIVERSIDAD", "NIÑOS HÉROES", "REGINA", "GRAL. ANAYA", 
    "ALAMEDA", "FUNDADORES", "PADRE MIER", "GRAL. I. ZARAGOZA", "SANTA LUCÍA",
    "COL. OBRERA", "METALÚRGICOS", "COL. MODERNA", "RUIZ CORTINES", "LOS ÁNGELES",
    "HOSPITAL METROPOLITANO"
];

const ESTACIONES_ASCENSOR = new Set([
    "SAN BERNABÉ", "CUAUHTÉMOC", "FÉLIX U.GÓMEZ",
    "SENDERO", "SANTIAGO TAPIA", "SAN NICOLÁS", "ANÁHUAC",
    "UNIVERSIDAD", "NIÑOS HÉROES", "REGINA",
    "HOSPITAL METROPOLITANO", "LOS ÁNGELES", "RUIZ CORTINES",
    "COL. MODERNA", "METALÚRGICOS", "COL. OBRERA", "SANTA LUCÍA"
]);

const ICONO_SILLA = `<svg class="ico-silla" viewBox="0 0 24 24"><use href="#icono-silla"/></svg>`;

// Una ruta es accesible si hay ascensor en origen, destino y en cada transbordo
// (las estaciones intermedias no cuentan: el viajero no sale del tren).
function evaluarAccesibilidad(data) {
    const ruta = data.ruta.filter(e => e !== "Inicio" && e !== "Fin");
    if (ruta.length === 0) return null;
    const clave = [ruta[0], ruta[ruta.length - 1], ...data.transbordos];
    const sinAscensor = [...new Set(clave)].filter(e => !ESTACIONES_ASCENSOR.has(e));
    return { accesible: sinAscensor.length === 0, sinAscensor };
}

function htmlAccesibilidad(data) {
    // solo se muestra si la casilla "Accesibilidad" está marcada
    if (!document.getElementById("accesibilidad")?.checked) return "";
    const acc = evaluarAccesibilidad(data);
    if (acc === null) return "";
    if (acc.accesible) {
        const donde = data.transbordos.length ? "origen, destino y transbordos" : "origen y destino";
        return `<p class="acc-res acc-si">${ICONO_SILLA}<span><strong>Ruta accesible:</strong> hay ascensor en ${donde}.</span></p>`;
    }
    return `<p class="acc-res acc-no">${ICONO_SILLA}<span><strong>Ruta no accesible:</strong> sin ascensor en ${acc.sinAscensor.join(", ")}.</span></p>`;
}

function mostrarRuta(ruta) {
    mostrarMapaCompleto();
    const mapa = document.getElementById("mapaInteract");
    const nom = nombre => nombre.replace(" (transmetro)", "").toUpperCase();
    const paradas = new Set(ruta.map(nom));

    document.querySelectorAll(".puntos circle, .estaciones text, .icono-ascensor").forEach(el => {
        if(paradas.has(el.dataset.nombre)) {
            el.classList.add("en-ruta");
        }
    });

    const tramos = document.querySelectorAll(".line");
    for(let i=0; i < ruta.length - 1; i++) {
        if(ruta[i + 1].includes("(transmetro)")) continue;

        const estacionA = nom(ruta[i]);
        const estacionB = nom(ruta[i + 1]);

        tramos.forEach(tramo => {
            const d = tramo.dataset.desde;
            const h = tramo.dataset.hasta;
            
            if((d === estacionA && h === estacionB) || (d === estacionB && h === estacionA)) {
                tramo.classList.add("en-ruta");
            }
        });
    }

    mapa.classList.add("filtrando");
}

function mostrarMapaCompleto() {
    document.getElementById("mapaInteract").classList.remove("filtrando");
    document.querySelectorAll(".en-ruta").forEach(el => el.classList.remove("en-ruta"));
}

async function buscarRuta() {
    guardarSeleccion();

    const res = await fetch("/buscar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            origen: document.getElementById("origen").value,
            destino: document.getElementById("destino").value,
            fecha: document.getElementById("fecha")?.value || "",
            hora: document.getElementById("hora")?.value || "",
            accesibilidad: document.getElementById("accesibilidad")?.checked || false,
            precipitaciones: document.getElementById("precipitaciones")?.value || ""
        })
    });

    const data = await res.json();
    const box = document.getElementById("resultados");

    if (data.error) {
        mostrarMapaCompleto();
        box.innerHTML = `<p>${data.error}</p>`;
        return;
    }

    mostrarRuta(data.ruta);

    let llegadatxt = "";
    if (data.climaAdv) {
        llegadatxt = `AVISO: Clima adverso -> ${data.minutos}`;
    }
    else {
        llegadatxt = `${data.llegada} (${data.minutos} min)`;
    }
    box.innerHTML = `
        <p><strong>Ruta:</strong> ${data.ruta.join(" → ")}</p>
        <p><strong>Transbordos:</strong> ${data.transbordos.length ? data.transbordos.join(", ") : "Ninguno"}</p>
        <p><strong>Salida:</strong> ${data.fecha} ${data.hora} · <strong>Llegada:</strong> ${llegadatxt}</p>
        ${data.clima ? `<p><strong>Clima Monterrey:</strong> ${data.clima.temperature_2m}°C, lluvia ${data.clima.precipitation} mm</p>` : ""}
        ${htmlAccesibilidad(data)}
        ${avisosLluvia(data)}
    `;
}

function avisosLluvia(data) {
    if (!data.avisos || !data.avisos.length) return "";
    return data.avisos.map(msg => `<p class="aviso-lluvia">${msg}</p>`).join("");
}
function guardarSeleccion() {
    const o = document.getElementById("origen").value.toUpperCase();
    const d = document.getElementById("destino").value.toUpperCase();

    document.querySelectorAll(".puntos circle").forEach(c => {
        c.classList.toggle("origen", c.dataset.nombre === o);
        c.classList.toggle("destino", c.dataset.nombre === d);
    });
}

function seleccionarEstacion(nombre) {
    const origen = document.getElementById("origen");
    const destino = document.getElementById("destino");

    if(nombre === origen.value.toUpperCase()) return;

    if(origen.value === "" || destino.value !== "") {
        mostrarMapaCompleto();
        origen.value = nombre;
        destino.value = "";
    } else {
        destino.value = nombre;
        buscarRuta();
    }

    guardarSeleccion();
}

const lista = document.getElementById("listaEstaciones");
nombres.forEach(n => {
    const opcion = document.createElement("option");
    opcion.value = n;
    lista.appendChild(opcion);
});

document.querySelectorAll(".puntos circle").forEach((c, i) => {
    c.dataset.nombre = nombres[i];
    c.addEventListener("click", () => seleccionarEstacion(c.dataset.nombre));
});

document.querySelectorAll(".estaciones text").forEach((t, i) => {
    t.dataset.nombre = nombres[i];
});

document.getElementById("buscar-ruta").addEventListener("click", buscarRuta);

document.getElementById("intercambiar").addEventListener("click", () => {
    const o = document.getElementById("origen");
    const d = document.getElementById("destino");
    [o.value, d.value] = [d.value, o.value];
    guardarSeleccion();
    if(o.value !== "" && d.value !== "") {
        buscarRuta();
    } else {
        mostrarMapaCompleto();
    }
});

document.getElementById("limpiar").addEventListener("click", () => {
    document.getElementById("origen").value = "";
    document.getElementById("destino").value = "";
    document.getElementById("fecha").value = "";
    document.getElementById("hora").value = "";
    document.getElementById("accesibilidad").checked = false;
    document.getElementById("precipitaciones").value = "";
    document.getElementById("resultados").innerHTML = "<p>Aquí aparecerá su ruta</p>";
    mostrarMapaCompleto();
    guardarSeleccion();
});

document.getElementById("opciones-avanzadas").addEventListener("click", () => {
    const menu = document.getElementById("menu-avanzadas");
    const boton = document.getElementById("opciones-avanzadas");
    const estaOculto = menu.classList.toggle("oculto");
    boton.textContent = estaOculto ? "Opciones avanzadas ▾" : "Opciones avanzadas ▴";
});

// Iconos de silla de ruedas junto a las estaciones con ascensor
const textosMapa = [...document.querySelectorAll(".estaciones text")];

document.querySelectorAll(".puntos circle").forEach(c => {
    if (!ESTACIONES_ASCENSOR.has(c.dataset.nombre)) return;
    const cx = +c.getAttribute("cx");
    const cy = +c.getAttribute("cy");
    const txt = textosMapa.find(t => t.dataset.nombre === c.dataset.nombre);
    const tx = txt ? +txt.getAttribute("x") : cx;
    const ty = txt ? +txt.getAttribute("y") : cy;

    const dx = Math.abs(tx - cx) < 25 && ty < cy ? -10 : (tx < cx ? 14 : -34);
    const dy = Math.abs(tx - cx) < 25 && ty < cy ? 14 : -10;

    const NS = "http://www.w3.org/2000/svg";
    const icono = document.createElementNS(NS, "use");
    icono.setAttribute("href", "#icono-silla");
    icono.setAttribute("x", cx + dx);
    icono.setAttribute("y", cy + dy);
    icono.setAttribute("width", 20);
    icono.setAttribute("height", 20);
    icono.setAttribute("class", "icono-ascensor");
    icono.dataset.nombre = c.dataset.nombre;
    const titulo = document.createElementNS(NS, "title");
    titulo.textContent = "Ascensor en " + c.dataset.nombre;
    icono.appendChild(titulo);
    c.closest(".puntos").parentNode.appendChild(icono);
});


// Al marcar/desmarcar "Accesibilidad" se recalcula para mostrar u ocultar el mensaje
document.getElementById("accesibilidad").addEventListener("change", () => {
    const o = document.getElementById("origen").value;
    const d = document.getElementById("destino").value;
    if (o !== "" && d !== "") buscarRuta();
});

document.getElementById("precipitaciones").addEventListener("change", () => {
    const o = document.getElementById("origen").value;
    const d = document.getElementById("destino").value;
    if (o !== "" && d !== "") buscarRuta();
});