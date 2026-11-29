/* Frontend do Simulador de Infraestrutura de Rede.
   Todo o desenho do grafo é feito à mão no <canvas> (sem bibliotecas). */
(() => {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const canvas = $('canvas');
  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const H = canvas.height;

  const RAIO = 24;           // raio do nó
  const DESLOC = 7;          // afastamento lateral das setas (mão dupla = 2 linhas)
  const COR_TIPO = { Roteador: '#3b82f6', PC: '#8b5cf6', Servidor: '#f59e0b' };
  const SIGLA = { Roteador: 'R', PC: 'PC', Servidor: 'SV' };
  const COR_ROTA = '#22c55e';
  const COR_FALHA = '#ef4444';
  const COR_FUNDO = '#0e1a2b';

  let estado = { nos: [], arestas: [] };
  let rota = null;           // lista de ids do caminho destacado
  let arrastando = null;     // { no, dx, dy, moveu }

  /* ------------------------------------------------------------------ */
  /* API                                                                */
  /* ------------------------------------------------------------------ */
  async function api(url, metodo = 'GET', corpo = null) {
    const opcoes = { method: metodo, headers: {} };
    if (corpo !== null) {
      opcoes.headers['Content-Type'] = 'application/json';
      opcoes.body = JSON.stringify(corpo);
    }
    const resp = await fetch(url, opcoes);
    const dados = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(dados.erro || 'Erro na requisição.');
    return dados;
  }

  async function executar(fn) {
    try { await fn(); } catch (e) { registrar(e.message, 'erro'); mostrarResultado([e.message], 'erro'); }
  }

  /* ------------------------------------------------------------------ */
  /* Mensagens                                                          */
  /* ------------------------------------------------------------------ */
  function registrar(texto, tipo = 'info') {
    const li = document.createElement('li');
    li.className = tipo;
    const hora = new Date().toLocaleTimeString('pt-BR');
    li.textContent = `${hora}  ${texto}`;
    const log = $('log');
    log.prepend(li);
    while (log.children.length > 40) log.lastChild.remove();
  }

  function mostrarResultado(linhas, tipo = 'ok') {
    const caixa = $('resultado');
    caixa.className = `resultado ${tipo}`;
    caixa.replaceChildren();
    linhas.forEach((linha, i) => {
      const p = document.createElement('p');
      p.textContent = linha;
      if (i === 0) p.className = 'destaque';
      caixa.appendChild(p);
    });
    caixa.hidden = false;
  }

  function esconderResultado() { $('resultado').hidden = true; }

  /* ------------------------------------------------------------------ */
  /* Estado e selects                                                   */
  /* ------------------------------------------------------------------ */
  const nomeDe = (id) => {
    const no = estado.nos.find((n) => n.id === id);
    return no ? no.nome : `#${id}`;
  };

  const IDS_SELECT = ['con-origem', 'con-destino', 'rota-origem', 'rota-destino', 'falha-no'];

  function atualizarSelects() {
    for (const sid of IDS_SELECT) {
      const sel = $(sid);
      const anterior = sel.value;
      sel.replaceChildren();
      for (const n of estado.nos) {
        const op = document.createElement('option');
        op.value = n.id;
        op.textContent = n.ativo ? n.nome : `${n.nome} (fora do ar)`;
        sel.appendChild(op);
      }
      if ([...sel.options].some((o) => o.value === anterior)) {
        sel.value = anterior;
      } else if (sid.endsWith('destino') && sel.options.length > 1) {
        sel.selectedIndex = 1;   // evita origem = destino por padrão
      }
    }
  }

  function setEstado(novo, manterRota = false) {
    estado = novo;
    if (!manterRota) rota = null;
    atualizarSelects();
    desenhar();
  }

  async function carregar() {
    setEstado(await api('/api/grafo'));
  }

  /* ------------------------------------------------------------------ */
  /* Desenho                                                            */
  /* ------------------------------------------------------------------ */
  function desenharSeta(x1, y1, x2, y2, cor, largura, tracejada) {
    ctx.save();
    ctx.strokeStyle = cor;
    ctx.fillStyle = cor;
    ctx.lineWidth = largura;
    ctx.setLineDash(tracejada ? [6, 5] : []);
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    ctx.setLineDash([]);
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const t = 9 + largura;
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - t * Math.cos(ang - 0.4), y2 - t * Math.sin(ang - 0.4));
    ctx.lineTo(x2 - t * Math.cos(ang + 0.4), y2 - t * Math.sin(ang + 0.4));
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function desenharRotulo(texto, x, y, cor) {
    ctx.save();
    ctx.font = '12px ui-monospace, Menlo, Consolas, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const larg = ctx.measureText(texto).width + 8;
    ctx.fillStyle = COR_FUNDO;
    ctx.fillRect(x - larg / 2, y - 8, larg, 16);
    ctx.fillStyle = cor;
    ctx.fillText(texto, x, y);
    ctx.restore();
  }

  function formatarMs(v) {
    return `${Number.isInteger(v) ? v : v.toFixed(1)} ms`;
  }

  function desenhar() {
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = COR_FUNDO;
    ctx.fillRect(0, 0, W, H);

    const mapa = new Map(estado.nos.map((n) => [n.id, n]));
    const naRota = new Set();
    if (rota) for (let i = 0; i < rota.length - 1; i++) naRota.add(`${rota[i]}>${rota[i + 1]}`);

    // Arestas: normais primeiro, destacadas por cima
    const ordenadas = [...estado.arestas].sort(
      (a, b) => naRota.has(`${a.origem}>${a.destino}`) - naRota.has(`${b.origem}>${b.destino}`)
    );
    for (const a of ordenadas) {
      const o = mapa.get(a.origem);
      const d = mapa.get(a.destino);
      if (!o || !d) continue;
      const dx = d.x - o.x;
      const dy = d.y - o.y;
      const len = Math.hypot(dx, dy) || 1;
      const ux = dx / len;
      const uy = dy / len;
      const px = -uy * DESLOC;   // perpendicular: cada sentido fica de um lado
      const py = ux * DESLOC;

      const destacada = naRota.has(`${a.origem}>${a.destino}`);
      const morta = !o.ativo || !d.ativo;
      const cor = destacada ? COR_ROTA : morta ? '#7f3b3b' : '#6b7a90';

      desenharSeta(
        o.x + px + ux * RAIO, o.y + py + uy * RAIO,
        d.x + px - ux * (RAIO + 2), d.y + py - uy * (RAIO + 2),
        cor, destacada ? 4 : 1.8, morta
      );
      desenharRotulo(formatarMs(a.latencia), (o.x + d.x) / 2 + px * 2.3, (o.y + d.y) / 2 + py * 2.3,
        destacada ? COR_ROTA : morta ? '#b07070' : '#b6c2d4');
    }

    // Nós
    for (const n of estado.nos) {
      const naRotaNo = rota && rota.includes(n.id);
      const cor = !n.ativo ? COR_FALHA : naRotaNo ? COR_ROTA : COR_TIPO[n.tipo];

      ctx.beginPath();
      ctx.arc(n.x, n.y, RAIO, 0, Math.PI * 2);
      ctx.fillStyle = cor;
      ctx.fill();
      ctx.lineWidth = 3;
      ctx.strokeStyle = '#ffffff';
      ctx.stroke();

      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 14px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(n.ativo ? SIGLA[n.tipo] : '✕', n.x, n.y + 1);

      ctx.font = '13px system-ui, sans-serif';
      ctx.fillStyle = n.ativo ? '#e8eef7' : '#fca5a5';
      ctx.fillText(n.nome, n.x, n.y + RAIO + 14);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Arrastar nós                                                       */
  /* ------------------------------------------------------------------ */
  function posicaoMouse(e) {
    const r = canvas.getBoundingClientRect();
    return { x: (e.clientX - r.left) * (W / r.width), y: (e.clientY - r.top) * (H / r.height) };
  }

  function noEm(p) {
    for (let i = estado.nos.length - 1; i >= 0; i--) {
      const n = estado.nos[i];
      if (Math.hypot(n.x - p.x, n.y - p.y) <= RAIO) return n;
    }
    return null;
  }

  const limitar = (v, min, max) => Math.max(min, Math.min(max, v));

  canvas.addEventListener('pointerdown', (e) => {
    const p = posicaoMouse(e);
    const no = noEm(p);
    if (!no) return;
    arrastando = { no, dx: no.x - p.x, dy: no.y - p.y, moveu: false };
    canvas.setPointerCapture(e.pointerId);
    canvas.style.cursor = 'grabbing';
  });

  canvas.addEventListener('pointermove', (e) => {
    const p = posicaoMouse(e);
    if (arrastando) {
      const n = arrastando.no;
      n.x = limitar(p.x + arrastando.dx, RAIO + 4, W - RAIO - 4);
      n.y = limitar(p.y + arrastando.dy, RAIO + 4, H - RAIO - 20);
      arrastando.moveu = true;
      desenhar();
    } else {
      canvas.style.cursor = noEm(p) ? 'grab' : 'default';
    }
  });

  async function soltar() {
    if (!arrastando) return;
    const { no, moveu } = arrastando;
    arrastando = null;
    canvas.style.cursor = 'default';
    if (moveu) await executar(() => api(`/api/nos/${no.id}/posicao`, 'PATCH', { x: no.x, y: no.y }));
  }
  canvas.addEventListener('pointerup', soltar);
  canvas.addEventListener('pointercancel', soltar);

  /* ------------------------------------------------------------------ */
  /* Ações da interface                                                 */
  /* ------------------------------------------------------------------ */
  $('btn-add-no').addEventListener('click', () => executar(async () => {
    const nome = $('no-nome').value.trim();
    if (!nome) throw new Error('Informe um nome para o dispositivo.');
    const x = 60 + Math.random() * (W - 120);
    const y = 60 + Math.random() * (H - 140);
    setEstado(await api('/api/nos', 'POST', { nome, tipo: $('no-tipo').value, x, y }));
    $('no-nome').value = '';
    registrar(`Dispositivo "${nome}" adicionado.`, 'ok');
    esconderResultado();
  }));

  $('btn-conectar').addEventListener('click', () => executar(async () => {
    const origem = Number($('con-origem').value);
    const destino = Number($('con-destino').value);
    const latencia = Number($('con-latencia').value);
    const bidirecional = $('con-bidir').checked;
    setEstado(await api('/api/arestas', 'POST', { origem, destino, latencia, bidirecional }));
    registrar(`Conexão ${nomeDe(origem)} ${bidirecional ? '↔' : '→'} ${nomeDe(destino)} (${latencia} ms).`, 'ok');
    esconderResultado();
  }));

  $('btn-desconectar').addEventListener('click', () => executar(async () => {
    const origem = Number($('con-origem').value);
    const destino = Number($('con-destino').value);
    const bidirecional = $('con-bidir').checked;
    setEstado(await api('/api/arestas', 'DELETE', { origem, destino, bidirecional }));
    registrar(`Conexão entre ${nomeDe(origem)} e ${nomeDe(destino)} removida.`, 'ok');
    esconderResultado();
  }));

  $('btn-rota').addEventListener('click', () => executar(async () => {
    const origem = Number($('rota-origem').value);
    const destino = Number($('rota-destino').value);
    const metodo = $('rota-metodo').value;
    const r = await api('/api/rota', 'POST', { origem, destino, metodo });
    if (!r.encontrada) {
      rota = null;
      desenhar();
      registrar(r.mensagem, 'aviso');
      mostrarResultado(['Sem rota disponível', r.mensagem], 'aviso');
      return;
    }
    rota = r.caminho;
    desenhar();
    const criterio = metodo === 'latencia' ? 'menor latência (Dijkstra)' : 'menos saltos (BFS)';
    mostrarResultado([
      r.nomes.join(' → '),
      `Latência total: ${formatarMs(r.latencia_total)}`,
      `Saltos: ${r.saltos}  ·  Critério: ${criterio}`,
    ], 'ok');
    registrar(`Rota ${nomeDe(origem)} → ${nomeDe(destino)}: ${formatarMs(r.latencia_total)}, ${r.saltos} salto(s).`, 'ok');
  }));

  $('btn-limpar-rota').addEventListener('click', () => {
    rota = null;
    desenhar();
    esconderResultado();
  });

  function tratarConectividade(resp, acao) {
    setEstado(resp.grafo);
    const c = resp.conectividade;
    registrar(`${acao} ${c.mensagem}`, c.isolada ? 'aviso' : 'ok');
    mostrarResultado(
      [c.isolada ? 'Rede isolada' : 'Rede conectada', c.mensagem,
       `Sub-redes ativas: ${c.total_componentes}  ·  Dispositivos fora do ar: ${c.nos_derrubados.length}`],
      c.isolada ? 'aviso' : 'ok'
    );
  }

  $('btn-derrubar').addEventListener('click', () => executar(async () => {
    const id = Number($('falha-no').value);
    const nome = nomeDe(id);
    tratarConectividade(await api(`/api/nos/${id}/falha`, 'POST'), `"${nome}" derrubado.`);
  }));

  $('btn-recuperar').addEventListener('click', () => executar(async () => {
    const id = Number($('falha-no').value);
    const nome = nomeDe(id);
    tratarConectividade(await api(`/api/nos/${id}/recuperar`, 'POST'), `"${nome}" recuperado.`);
  }));

  $('btn-remover-no').addEventListener('click', () => executar(async () => {
    const id = Number($('falha-no').value);
    const nome = nomeDe(id);
    setEstado(await api(`/api/nos/${id}`, 'DELETE'));
    registrar(`Dispositivo "${nome}" removido da rede.`, 'ok');
    esconderResultado();
  }));

  $('btn-exemplo').addEventListener('click', () => executar(async () => {
    setEstado(await api('/api/exemplo', 'POST'));
    registrar('Topologia de exemplo carregada.', 'ok');
    esconderResultado();
  }));

  $('btn-limpar').addEventListener('click', () => executar(async () => {
    setEstado(await api('/api/limpar', 'POST'));
    registrar('Rede limpa.', 'ok');
    esconderResultado();
  }));

  $('input-importar').addEventListener('change', (e) => executar(async () => {
    const arquivo = e.target.files[0];
    if (!arquivo) return;
    let dados;
    try { dados = JSON.parse(await arquivo.text()); }
    catch { throw new Error('O arquivo não é um JSON válido.'); }
    setEstado(await api('/api/importar', 'POST', dados));
    registrar(`Rede importada de "${arquivo.name}".`, 'ok');
    esconderResultado();
    e.target.value = '';
  }));

  /* ------------------------------------------------------------------ */
  executar(carregar);
})();
