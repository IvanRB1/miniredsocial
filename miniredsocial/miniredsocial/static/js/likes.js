// static/js/likes.js -> PERSONA 3
// Maneja los botones de "Me gusta" con fetch (sin recargar la página).

function getCookie(nombre) {
  const prefijo = nombre + '=';
  const partes = document.cookie.split(';');
  for (const parte of partes) {
    const limpia = parte.trim();
    if (limpia.startsWith(prefijo)) {
      return decodeURIComponent(limpia.substring(prefijo.length));
    }
  }
  return '';
}

document.addEventListener('click', async function (evento) {
  const boton = evento.target.closest('.btn-like');
  if (!boton) return;

  evento.preventDefault();

  const contenedor = boton.closest('.acciones-publicacion');
  const csrf = contenedor?.dataset.csrf || getCookie('csrftoken');
  const yaEstaLikeado = boton.dataset.like === 'true';
  const url = yaEstaLikeado ? boton.dataset.unlikeUrl : boton.dataset.likeUrl;

  boton.disabled = true;

  try {
    const respuesta = await fetch(url, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrf,
        'X-Requested-With': 'XMLHttpRequest'
      }
    });
    const datos = await respuesta.json();

    if (datos.ok) {
      boton.dataset.like = datos.like ? 'true' : 'false';
      boton.classList.toggle('red', datos.like);
      const contador = boton.querySelector('.contador-likes');
      if (contador) contador.textContent = datos.total;
    }
  } catch (error) {
    console.error('No se pudo actualizar el like:', error);
  } finally {
    boton.disabled = false;
  }
});

// Pinta el corazón en rojo cuando el usuario ya dio like.
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.btn-like[data-like="true"]').forEach(function (boton) {
    boton.classList.add('red');
  });
});
