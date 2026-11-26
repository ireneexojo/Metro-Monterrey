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
            tiempo: document.getElementById("tiempo")?.checked || false
        })
    });

    const data = await res.json();
    const box = document.getElementById("resultados");

    if (data.error) {
        box.innerHTML = `<p>${data.error}</p>`;
        return;
    }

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
    `;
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

document.getElementById("buscar-ruta").addEventListener("click", buscarRuta);

document.getElementById("intercambiar").addEventListener("click", () => {
    const o = document.getElementById("origen");
    const d = document.getElementById("destino");
    [o.value, d.value] = [d.value, o.value];
    guardarSeleccion();
    if(o.value !== "" && d.value !== "") buscarRuta();
});

document.getElementById("limpiar").addEventListener("click", () => {
    document.getElementById("origen").value = "";
    document.getElementById("destino").value = "";
    document.getElementById("fecha").value = "";
    document.getElementById("hora").value = "";
    document.getElementById("accesibilidad").checked = false;
    document.getElementById("resultados").innerHTML = "<p>Aquí aparecerá su ruta</p>";
    guardarSeleccion();
});