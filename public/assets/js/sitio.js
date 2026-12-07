// MAD Rugby Boadilla — comportamiento del sitio (sin dependencias)
(function () {
  // Menú en móvil
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var abierto = nav.classList.toggle('abierto');
    btn.setAttribute('aria-expanded', abierto);
  });

  // Formularios: abren el correo del visitante con el mensaje ya redactado
  document.querySelectorAll('form[data-correo]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var lineas = [];
      new FormData(f).forEach(function (v, k) { if (v) lineas.push(k + ': ' + v); });
      location.href = 'mailto:' + f.dataset.correo +
        '?subject=' + encodeURIComponent(f.dataset.asunto || 'Contacto desde la web') +
        '&body=' + encodeURIComponent(lineas.join('\n'));
    });
  });

  // Datos de la Federación de Rugby de Madrid (data/frm.json)
  var huecos = document.querySelectorAll('[data-frm]');
  if (!huecos.length) return;
  var NOS = 'MAD Boadilla';
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var corto = function (n) { return n; };
  var fecha = function (iso, largo) {
    var d = new Date(iso + 'T12:00:00');
    return d.toLocaleDateString('es-ES', largo ? { weekday: 'long', day: 'numeric', month: 'long' } : { day: '2-digit', month: '2-digit', year: '2-digit' });
  };
  var hora = function (p) { return p.hora ? p.hora + ' h' : 'hora por confirmar'; };
  var marcador = function (p) {
    var m = p.en_casa ? p.resultado : [p.resultado[1], p.resultado[0]];
    return { cls: m[0] > m[1] ? 'v' : (m[0] < m[1] ? 'd' : ''), letra: m[0] > m[1] ? 'Victoria' : (m[0] < m[1] ? 'Derrota' : 'Empate') };
  };

  fetch('data/frm.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
    var hoy = new Date().toISOString().slice(0, 10);
    var jugados = d.partidos.filter(function (p) { return p.resultado; });
    var prox = d.partidos.filter(function (p) { return !p.resultado && !p.descanso && p.fecha >= hoy; })[0];
    var ult = jugados[jugados.length - 1];
    var fila = d.clasificacion.filter(function (f) { return f.nuestro; })[0];
    var pinta = {
      proximo: function () {
        if (!prox) return '<p class="dato">Sin partidos programados</p>';
        return '<p class="dato">' + esc(corto(prox.local)) + ' – ' + esc(corto(prox.visitante)) + '</p>' +
          '<p class="nota">' + fecha(prox.fecha, true) + ' · ' + hora(prox) + (prox.campo ? ' · ' + esc(prox.campo) : '') + '</p>';
      },
      ultimo: function () {
        if (!ult) return '<p class="dato">—</p>';
        var m = marcador(ult);
        return '<p class="dato">' + esc(corto(ult.local)) + ' ' + ult.resultado[0] + ' – ' + ult.resultado[1] + ' ' + esc(corto(ult.visitante)) + '</p>' +
          '<p class="nota">' + m.letra + ' · jornada ' + ult.jornada + ' · ' + fecha(ult.fecha) + '</p>';
      },
      posicion: function () {
        if (!fila) return '<p class="dato">—</p>';
        return '<p class="dato">' + fila.pos + 'º de ' + d.clasificacion.length + ' · ' + fila.puntos + ' puntos</p>' +
          '<p class="nota">' + esc(d.competicion) + ' · ' + fila.g + ' G · ' + fila.e + ' E · ' + fila.p + ' P</p>';
      },
      partido: function () {
        if (!prox) return '<p>Sin partidos programados.</p>';
        return '<span class="antetitulo">Próximo partido · jornada ' + prox.jornada + '</span>' +
          '<div class="equipos"><span>' + esc(prox.local) + '</span><span class="vs">contra</span><span>' + esc(prox.visitante) + '</span></div>' +
          '<p class="meta">' + fecha(prox.fecha, true) + ' · ' + hora(prox) + ' · ' + (prox.campo ? esc(prox.campo) : 'campo por confirmar') + '</p>';
      },
      tabla: function () {
        return '<div class="tabla-caja"><table><thead><tr><th>#</th><th class="izq">Equipo</th><th>J</th><th>G</th><th>E</th><th>P</th><th>TF</th><th>TC</th><th>Dif.</th><th>Bonus</th><th>Puntos</th></tr></thead><tbody>' +
          d.clasificacion.map(function (f) {
            return '<tr' + (f.nuestro ? ' class="nuestro"' : '') + '><td>' + f.pos + '</td><td class="izq">' + esc(f.equipo) + '</td><td>' + f.j + '</td><td>' + f.g + '</td><td>' + f.e + '</td><td>' + f.p + '</td><td>' + f.tf + '</td><td>' + f.tc + '</td><td>' + f.dt + '</td><td>' + (f.bo + f.bd) + '</td><td><strong>' + f.puntos + '</strong></td></tr>';
          }).join('') + '</tbody></table></div>';
      },
      calendario: function () {
        return '<div class="tabla-caja"><table><thead><tr><th>J.</th><th>Fecha</th><th class="izq">Partido</th><th>Resultado</th><th class="izq">Campo</th></tr></thead><tbody>' +
          d.partidos.map(function (p) {
            var res = p.descanso ? 'Descanso' : (p.resultado ? '<span class="res ' + marcador(p).cls + '">' + p.resultado[0] + ' – ' + p.resultado[1] + '</span>' : (p.hora ? p.hora + ' h' : 'Por confirmar'));
            var quien = p.descanso ? 'Jornada de descanso' : esc(corto(p.local)) + ' – ' + esc(corto(p.visitante));
            return '<tr><td>' + p.jornada + '</td><td>' + fecha(p.fecha) + '</td><td class="izq">' + quien + '</td><td>' + res + '</td><td class="izq">' + esc(p.campo || '') + '</td></tr>';
          }).join('') + '</tbody></table></div>';
      },
      fuente: function () {
        var a = new Date(d.actualizado);
        return 'Datos de la <a href="' + esc(d.fuente) + '" target="_blank" rel="noopener">Federación de Rugby de Madrid</a> · temporada ' + esc(d.temporada) + ' · actualizado el ' + a.toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' }) + '.';
      }
    };
    huecos.forEach(function (h) { var f = pinta[h.dataset.frm]; if (f) h.innerHTML = f(); });
  }).catch(function () {
    huecos.forEach(function (h) {
      h.innerHTML = '<p class="nota">No se han podido cargar los datos. Consulta la <a href="https://rugbymadrid.com/3a-regional-grupo-a/" target="_blank" rel="noopener">web de la Federación</a>.</p>';
    });
  });
})();
