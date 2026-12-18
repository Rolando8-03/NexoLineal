(() => {
  'use strict';

  const niveles = [90, 100, 115, 130, 150];
  const valorInicial = 1;
  const clave = 'mesa.escala-hoja';
  const contenido = document.getElementById('contenido-mesa');
  const salida = document.getElementById('escala-hoja');
  const reducir = document.getElementById('reducir-hoja');
  const ampliar = document.getElementById('ampliar-hoja');
  const restablecer = document.getElementById('restablecer-hoja');
  let indice = valorInicial;
  try {
    const guardado = niveles.indexOf(Number(localStorage.getItem(clave)));
    if (guardado !== -1) indice = guardado;
  } catch {}

  function aplicar(nuevo, guardar = true) {
    if (nuevo < 0 || nuevo >= niveles.length) return;
    indice = nuevo;
    const porcentaje = niveles[indice];
    contenido.style.setProperty('--zoom-hoja', porcentaje / 100);
    salida.value = porcentaje + ' %';
    reducir.setAttribute('aria-disabled', String(indice === 0));
    ampliar.setAttribute('aria-disabled', String(indice === niveles.length - 1));
    if (guardar) {
      try { localStorage.setItem(clave, String(porcentaje)); } catch {}
    }
  }

  reducir.addEventListener('click', () => aplicar(indice - 1));
  ampliar.addEventListener('click', () => aplicar(indice + 1));
  restablecer.addEventListener('click', () => aplicar(valorInicial));
  aplicar(indice, false);
})();
