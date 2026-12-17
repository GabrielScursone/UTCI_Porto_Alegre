/* Painel de resultados do artigo: níveis de calor em Porto Alegre, 2001–2025.
   Lê window.DADOS (dados/dashboard.js, gerado por exportar_dashboard.py). */
(function () {
  "use strict";
  const D = window.DADOS;
  const R = D.resumo;
  const raiz = document.documentElement;
  const css = (v) => getComputedStyle(raiz).getPropertyValue(v).trim();
  const nf = (x, c = 1) => (x == null || !isFinite(x)) ? "–" :
    Number(x).toLocaleString("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });
  const sinal = (x, c = 1) => (x > 0 ? "+" : x < 0 ? "−" : "") + nf(Math.abs(x), c);
  const pTxt = (p) => p == null ? "" : (p < 0.001 ? "p < 0,001" : "p = " + nf(p, 3));
  const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  const NOME_MOD = { persistencia: "Persistência", persistencia_diaria: "Persistência diária",
    climatologia: "Climatologia", elasticnet: "ElasticNet", lightgbm: "LightGBM", xgboost: "XGBoost" };
  const COR_MOD = { persistencia: "--s-pers", persistencia_diaria: "--s-pers2", climatologia: "--s-clim",
    elasticnet: "--s-elasticnet", lightgbm: "--s-lightgbm", xgboost: "--s-xgboost" };
  const corNivel = (k) => css("--n" + k);
  const txtNivel = (k) => (k >= 4 ? "#ffffff" : "#17323c");

  // ---------------------------------------------------------------- dica (tooltip)
  const dica = document.getElementById("dica");
  function mostrarDica(ev, titulo, linhas) {
    dica.replaceChildren();
    if (titulo) { const t = document.createElement("div"); t.className = "l"; t.textContent = titulo; dica.appendChild(t); }
    for (const ln of linhas) {
      const r = document.createElement("div"); r.className = "r";
      if (ln.cor) { const k = document.createElement("span"); k.className = ln.caixa ? "q" : "k";
        if (ln.caixa) k.style.background = ln.cor; else k.style.borderColor = ln.cor; r.appendChild(k); }
      const v = document.createElement("span"); v.className = "v"; v.textContent = ln.v; r.appendChild(v);
      if (ln.l) { const l = document.createElement("span"); l.className = "l"; l.textContent = ln.l; r.appendChild(l); }
      dica.appendChild(r);
    }
    const w = dica.offsetWidth, h = dica.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - 14;
    if (y + h > window.innerHeight - 8) y = ev.clientY - h - 14;
    dica.style.left = x + "px"; dica.style.top = y + "px"; dica.style.opacity = 1;
  }
  const esconderDica = () => { dica.style.opacity = 0; };

  // ---------------------------------------------------------------- utilidades de gráfico
  const renders = [];
  function registrar(fn) { renders.push(fn); fn(); }
  function svgEm(id, altura, margem) {
    const el = document.getElementById(id);
    el.replaceChildren();
    const L = Math.max(280, el.clientWidth || 600);
    const svg = d3.select(el).append("svg").attr("viewBox", `0 0 ${L} ${altura}`).attr("role", "img");
    const m = Object.assign({ t: 24, r: 14, b: 30, l: 44 }, margem || {});
    return { svg, L, A: altura, m, w: L - m.l - m.r, h: altura - m.t - m.b, g: svg.append("g").attr("transform", `translate(${m.l},${m.t})`) };
  }
  function eixos(c, x, y, opt = {}) {
    const gy = c.g.append("g").attr("class", "grade-linhas").call(d3.axisLeft(y).ticks(opt.ty || 5).tickSize(-c.w).tickFormat(""));
    gy.selectAll(".tick line").attr("stroke", css("--grade"));
    if (!opt.semX) c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${c.h})`)
      .call(opt.ax || d3.axisBottom(x).ticks(opt.tx || 6).tickFormat(opt.fx || null).tickSizeOuter(0));
    c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y).ticks(opt.ty || 5).tickFormat(opt.fy || ((v) => nf(v, opt.cy || 0))).tickSizeOuter(0));
    if (opt.rotY) c.g.append("text").attr("x", -c.m.l + 2).attr("y", -12).attr("font-size", 11.5).text(opt.rotY);
  }
  function legenda(id, itens, aoClicar) {
    const el = document.getElementById(id);
    el.replaceChildren();
    for (const it of itens) {
      const b = document.createElement(aoClicar ? "button" : "span");
      b.className = "item" + (it.desligado ? " desligado" : "");
      if (aoClicar) { b.type = "button"; b.setAttribute("aria-pressed", it.desligado ? "false" : "true");
        b.addEventListener("click", () => aoClicar(it)); }
      const k = document.createElement("span");
      k.className = it.tipo === "linha" ? "linha" + (it.trac ? " trac" : "") : "caixa";
      if (it.tipo === "linha") k.style.borderColor = it.cor; else k.style.background = it.cor;
      b.appendChild(k);
      const t = document.createElement("span"); t.textContent = it.nome; b.appendChild(t);
      el.appendChild(b);
    }
  }
  function tabelaHTML(id, cab, linhas) {
    const el = document.getElementById(id);
    el.replaceChildren();
    const t = document.createElement("table"); t.className = "t";
    const th = t.createTHead().insertRow();
    for (const c of cab) { const x = document.createElement("th"); x.textContent = c; th.appendChild(x); }
    const tb = t.createTBody();
    for (const l of linhas) { const r = tb.insertRow(); for (const v of l) { const td = r.insertCell(); td.textContent = v; } }
    el.appendChild(t);
  }
  function segmentado(id, aoMudar) {
    const el = document.getElementById(id);
    el.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      el.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
      aoMudar(b.dataset.v);
    });
    return () => el.querySelector('button[aria-pressed="true"]').dataset.v;
  }
  const senLinha = (anos, vals, senAno) => {
    const ok = anos.map((a, i) => [a, vals[i]]).filter((d) => d[1] != null);
    const mx = d3.median(ok, (d) => d[0]), my = d3.median(ok, (d) => d[1]);
    return [ok[0][0], ok[ok.length - 1][0]].map((a) => [a, my + senAno * (a - mx)]);
  };

  // ---------------------------------------------------------------- resumo e KPIs
  const freq = D.frequencia; // nivel, dias, %, dias_temporada, %_temporada
  const pctN3 = d3.sum(freq.filter((f) => f.nivel >= 3), (f) => f["%"]);
  const pctN3t = d3.sum(freq.filter((f) => f.nivel >= 3), (f) => f["%_temporada"]);
  const tN3 = R.tendencias.dias_nivel_3_ou_mais, tH34 = R.tendencias.horas_utci_34;
  const tVento = R.tendencias_entradas.vvel_media_dia, tT = R.tendencias.t_max_diaria_media;
  document.getElementById("texto-resumo").textContent =
    `Entre 2001 e 2025, ${nf(pctN3, 0)}% dos dias classificados chegaram ao Nível 3 ou acima, e na temporada de calor (novembro a março) essa parcela foi de ${nf(pctN3t, 0)}%. ` +
    `Os dias em Nível 3 ou acima aumentaram ${sinal(tN3.sen_por_decada)} por década (${pTxt(tN3.p_mk)}), enquanto a temperatura máxima do ar ficou quase estável (${sinal(tT.sen_por_decada, 2)} °C por década). ` +
    `O vento mais fraco e o ar mais úmido explicam a maior parte desse aumento.`;
  const kpis = [
    { rot: "Dias de novembro a março em Nível 3 ou acima", val: nf(pctN3t, 0) + "%", det: `${nf(pctN3, 0)}% de todos os dias do ano`, heroi: true },
    { rot: "Tendência dos dias em Nível 3+", val: sinal(tN3.sen_por_decada), det: `dias por década; ${pTxt(tN3.p_mk)}` },
    { rot: "Tendência das horas com UTCI ≥ 34 °C", val: sinal(tH34.sen_por_decada, 0), det: `horas por década; ${pTxt(tH34.p_mk)}` },
    { rot: "Tendência do vento diurno", val: sinal(tVento.sen_por_decada, 2), det: `m/s por década; ${pTxt(tVento.p_mk)}` },
    { rot: "Dias classificados", val: (R.dias_classificados).toLocaleString("pt-BR"), det: `de ${R.dias_possiveis.toLocaleString("pt-BR")} dias (2001–2025)` },
  ];
  if (D.prev_metricas) {
    const rm = (h) => D.prev_metricas.find((m) => m.modelo === "lightgbm" && m.h === h).rmse;
    kpis.push({ rot: "Erro da previsão (LightGBM)", val: `${nf(rm(1))} · ${nf(rm(6))} · ${nf(rm(24))} °C`, det: "REQM em 1, 6 e 24 h, teste 2024–2025" });
  }
  const elK = document.getElementById("kpis");
  for (const k of kpis) {
    const d = document.createElement("div"); d.className = "kpi" + (k.heroi ? " heroi" : "");
    for (const [cls, txt] of [["rot", k.rot], ["val", k.val], ["det", k.det]]) {
      const p = document.createElement("p"); p.className = cls; p.textContent = txt; d.appendChild(p);
    }
    elK.appendChild(d);
  }

  // ---------------------------------------------------------------- calendário
  const cal = D.calendario.linhas.map((r) => {
    const [a, m, d] = r[0].split("-").map(Number);
    const dt = new Date(Date.UTC(a, m - 1, d));
    let doy = Math.round((dt - Date.UTC(a, 0, 1)) / 864e5) + 1;
    const bissexto = (a % 4 === 0 && a % 100 !== 0) || a % 400 === 0;
    if (!bissexto && m > 2) doy += 1;
    return { data: r[0], ano: a, col: doy - 1, nivel: r[1], nivel_gatilho: r[2], pico: r[3], h34: r[4], h38: r[5], tmin: r[6], tmax: r[7] };
  });
  const porCelula = new Map(cal.map((c) => [c.ano + "-" + c.col, c]));
  let modoCal = "nivel";
  segmentado("cal-modo", (v) => { modoCal = v; desenharCalendario(); });
  legenda("cal-legenda", [1, 2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
  function desenharCalendario() {
    const anos = d3.range(2001, 2026);
    const linhaA = 12;
    const c = svgEm("graf-calendario", anos.length * linhaA + 30, { t: 4, r: 4, b: 24, l: 38 });
    const cw = c.w / 366;
    const g = c.g.append("g");
    for (const d of cal) {
      g.append("rect").attr("x", d.col * cw).attr("y", (d.ano - 2001) * linhaA)
        .attr("width", Math.max(cw - (cw > 2.5 ? 0.6 : 0), 0.8)).attr("height", linhaA - 2)
        .attr("fill", corNivel(d[modoCal]));
    }
    c.g.append("g").attr("class", "eixo").call(d3.axisLeft(d3.scaleBand().domain(anos).range([0, anos.length * linhaA]))
      .tickValues(anos.filter((a) => a % 2 === 1)).tickSize(0)).select(".domain").remove();
    const inicioMes = [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335];
    const gx = c.g.append("g").attr("transform", `translate(0,${anos.length * linhaA + 4})`);
    inicioMes.forEach((s, i) => gx.append("text").attr("x", s * cw + 2).attr("y", 12).attr("font-size", 11.5).text(MESES[i]));
    const sel = c.g.append("rect").attr("fill", "none").attr("class", "marca-hover").attr("stroke", css("--tinta")).style("display", "none");
    c.g.append("rect").attr("width", c.w).attr("height", anos.length * linhaA).attr("fill", "transparent")
      .on("pointermove", (ev) => {
        const [px, py] = d3.pointer(ev);
        const col = Math.floor(px / cw), ano = 2001 + Math.floor(py / linhaA);
        const d = porCelula.get(ano + "-" + col);
        if (!d) { sel.style("display", "none"); esconderDica(); return; }
        sel.style("display", null).attr("x", d.col * cw - 1).attr("y", (d.ano - 2001) * linhaA - 1).attr("width", cw + 2).attr("height", linhaA);
        const [aa, mm, dd] = d.data.split("-");
        mostrarDica(ev, `${dd}/${mm}/${aa}`, [
          { v: "Nível " + d.nivel, l: d.nivel_gatilho !== d.nivel ? `(só pelo UTCI: Nível ${d.nivel_gatilho})` : "", cor: corNivel(d.nivel), caixa: true },
          { v: nf(d.pico) + " °C", l: "UTCI máximo" },
          { v: d.h34 + " h", l: `com UTCI ≥ 34 °C (${d.h38} h ≥ 38 °C)` },
          { v: nf(d.tmin) + " °C", l: "mínima da noite seguinte" },
        ]);
      })
      .on("pointerleave", () => { sel.style("display", "none"); esconderDica(); });
  }
  registrar(desenharCalendario);

  // ---------------------------------------------------------------- níveis por mês
  legenda("mes-legenda", [1, 2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
  function desenharMes() {
    const c = svgEm("graf-mes", 260, { l: 40, b: 26 });
    const x = d3.scaleBand().domain(d3.range(1, 13)).range([0, c.w]).padding(0.25);
    const y = d3.scaleLinear().domain([0, 100]).range([c.h, 0]);
    eixos(c, x, y, { ax: d3.axisBottom(x).tickFormat((m) => MESES[m - 1]).tickSizeOuter(0), fy: (v) => v + "%" });
    const bw = Math.min(24, x.bandwidth());
    for (const r of D.niveis_por_mes) {
      let acum = 0;
      for (const k of [1, 2, 3, 4, 5]) {
        const v = r[String(k)]; if (!v) continue;
        const y0 = y(acum), y1 = y(acum + v); acum += v;
        c.g.append("rect").attr("x", x(r.mes) + (x.bandwidth() - bw) / 2).attr("width", bw)
          .attr("y", y1 + 1).attr("height", Math.max(0, y0 - y1 - 2)).attr("fill", corNivel(k)).attr("rx", 2)
          .on("pointermove", function (ev) { d3.select(this).attr("class", "marca-hover");
            mostrarDica(ev, MESES[r.mes - 1], [{ v: nf(v) + "%", l: "dos dias em Nível " + k, cor: corNivel(k), caixa: true }]); })
          .on("pointerleave", function () { d3.select(this).attr("class", null); esconderDica(); });
      }
    }
  }
  registrar(desenharMes);
  tabelaHTML("tab-mes", ["Mês", "Nível 1", "Nível 2", "Nível 3", "Nível 4", "Nível 5"],
    D.niveis_por_mes.map((r) => [MESES[r.mes - 1], ...[1, 2, 3, 4, 5].map((k) => nf(r[String(k)]) + "%")]));

  // ---------------------------------------------------------------- mês x hora
  let limMH = "34";
  segmentado("mh-limiar", (v) => { limMH = v; desenharMH(); });
  function desenharMH() {
    const c = svgEm("graf-mes-hora", 290, { l: 34, b: 44, r: 10 });
    const x = d3.scaleBand().domain(d3.range(24)).range([0, c.w]).padding(0.04);
    const y = d3.scaleBand().domain(d3.range(12)).range([0, c.h - 14]).padding(0.06);
    const escuro = css("color-scheme") === "dark";
    const cor = d3.scaleSequential(d3.interpolateLab(escuro ? "#1f444e" : "#fdf1e6", escuro ? "#ffb27a" : "#6b2405")).domain([0, 100]);
    const tab = D.mes_hora[limMH];
    tab.forEach((linha, m) => linha.forEach((v, h) => {
      c.g.append("rect").attr("x", x(h)).attr("y", y(m)).attr("width", x.bandwidth()).attr("height", y.bandwidth())
        .attr("rx", 2).attr("fill", cor(v))
        .on("pointermove", function (ev) { d3.select(this).attr("class", "marca-hover");
          mostrarDica(ev, `${MESES[m]}, ${String(h).padStart(2, "0")}h`, [{ v: nf(v) + "%", l: `das horas com UTCI ≥ ${limMH} °C` }]); })
        .on("pointerleave", function () { d3.select(this).attr("class", null); esconderDica(); });
    }));
    c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y).tickFormat((m) => MESES[m]).tickSize(0)).select(".domain").remove();
    c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${c.h - 14})`)
      .call(d3.axisBottom(x).tickValues([0, 3, 6, 9, 12, 15, 18, 21]).tickFormat((h) => String(h).padStart(2, "0") + "h").tickSize(0)).select(".domain").remove();
    const lg = c.g.append("g").attr("transform", `translate(0,${c.h + 14})`);
    const lw = Math.min(220, c.w);
    const grad = c.svg.append("defs").append("linearGradient").attr("id", "grad-mh");
    d3.range(0, 1.01, 0.1).forEach((t) => grad.append("stop").attr("offset", t).attr("stop-color", cor(t * 100)));
    lg.append("rect").attr("width", lw).attr("height", 8).attr("rx", 2).attr("fill", "url(#grad-mh)");
    lg.append("text").attr("y", 22).attr("font-size", 11).text("0%");
    lg.append("text").attr("x", lw).attr("y", 22).attr("font-size", 11).attr("text-anchor", "end").text("100% das horas");
  }
  registrar(desenharMH);

  // ---------------------------------------------------------------- tabelas de frequência e regras
  const fg = new Map(D.frequencia_gatilho.map((f) => [f.nivel_gatilho ?? f.nivel, f]));
  tabelaHTML("tab-frequencia", ["Nível", "Dias", "% do ano", "% nov–mar", "% só pelo UTCI"],
    freq.map((f) => { const g = D.frequencia_gatilho.find((x) => (x.nivel_gatilho ?? x.nivel) === f.nivel) || {};
      return ["Nível " + f.nivel, f.dias.toLocaleString("pt-BR"), nf(f["%"]), nf(f["%_temporada"]), nf(g["%"])]; }));
  tabelaHTML("tab-regras", ["Regra", "Dias", "% dos dias"], D.regras.map((r) => [r.regra, r.dias.toLocaleString("pt-BR"), nf(r["%_dos_dias"])]));

  // ---------------------------------------------------------------- dias por ano (empilhado)
  legenda("anos-legenda", [2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
  function desenharAnos() {
    const c = svgEm("graf-anos", 280, { l: 40 });
    const anos = D.anual.map((r) => r.ano);
    const x = d3.scaleBand().domain(anos).range([0, c.w]).padding(0.2);
    const tot = D.anual.map((r) => [2, 3, 4, 5].reduce((s, k) => s + (r["dias_nivel_" + k] || 0), 0));
    const y = d3.scaleLinear().domain([0, d3.max(tot) * 1.08]).nice().range([c.h, 0]);
    eixos(c, x, y, { ax: d3.axisBottom(x).tickValues(anos.filter((a) => a % 5 === 0)).tickSizeOuter(0), rotY: "dias por ano" });
    const bw = Math.min(24, x.bandwidth());
    D.anual.forEach((r) => {
      let acum = 0;
      for (const k of [2, 3, 4, 5]) {
        const v = r["dias_nivel_" + k] || 0; const y0 = y(acum), y1 = y(acum + v); acum += v;
        c.g.append("rect").attr("x", x(r.ano) + (x.bandwidth() - bw) / 2).attr("width", bw).attr("y", y1 + 1)
          .attr("height", Math.max(0, y0 - y1 - 2)).attr("rx", 2).attr("fill", corNivel(k));
      }
      c.g.append("rect").attr("x", x(r.ano)).attr("width", x.bandwidth()).attr("y", 0).attr("height", c.h).attr("fill", "transparent")
        .on("pointermove", (ev) => mostrarDica(ev, String(r.ano), [5, 4, 3, 2].map((k) => ({ v: nf(r["dias_nivel_" + k], 0) + " dias", l: "Nível " + k, cor: corNivel(k), caixa: true }))))
        .on("pointerleave", esconderDica);
    });
  }
  registrar(desenharAnos);

  // ---------------------------------------------------------------- indicador escolhido
  const INDICADORES = [
    ["dias_nivel_2_ou_mais", "Dias em Nível 2 ou acima", "dias por ano", "anual"],
    ["dias_nivel_3_ou_mais", "Dias em Nível 3 ou acima", "dias por ano", "anual"],
    ["dias_nivel_4_ou_mais", "Dias em Nível 4 ou acima", "dias por ano", "anual"],
    ["dias_nivel_5_ou_mais", "Dias em Nível 5", "dias por ano", "anual"],
    ["dias_gatilho_3_ou_mais", "Dias em Nível 3+ só pelo UTCI (sem as regras)", "dias por ano", "anual"],
    ["horas_utci_28", "Horas com UTCI ≥ 28 °C", "horas por ano", "anual"],
    ["horas_utci_32", "Horas com UTCI ≥ 32 °C", "horas por ano", "anual"],
    ["horas_utci_34", "Horas com UTCI ≥ 34 °C", "horas por ano", "anual"],
    ["horas_utci_38", "Horas com UTCI ≥ 38 °C", "horas por ano", "anual"],
    ["horas_utci_frio_9", "Horas com UTCI < 9 °C (frio)", "horas por ano", "anual"],
    ["dias_em_episodios_n3_3dias", "Dias em episódios de 3+ dias em Nível 3+", "dias por ano", "anual"],
    ["utci_max_diaria_media", "UTCI máximo diário médio", "°C", "anual"],
    ["t_max_diaria_media", "Temperatura máxima diária média", "°C", "anual"],
    ["dias_nivel_3_ou_mais", "Temporada nov–mar: dias em Nível 3+", "dias por temporada", "temporada"],
    ["noites_quentes_22", "Temporada nov–mar: noites com mínima ≥ 22 °C", "noites por temporada", "temporada"],
    ["noites_frescas_20", "Temporada nov–mar: noites com mínima < 20 °C", "noites por temporada", "temporada"],
    ["tmin_noite_media", "Temporada nov–mar: mínima média da noite", "°C", "temporada"],
  ];
  const selInd = document.getElementById("ind-sel");
  INDICADORES.forEach((d, i) => { const o = document.createElement("option"); o.value = i; o.textContent = d[1]; if (d[0] === "dias_nivel_3_ou_mais" && d[3] === "anual") o.selected = true; selInd.appendChild(o); });
  selInd.addEventListener("change", desenharIndicador);
  function desenharIndicador() {
    const [col, titulo, unid, fonte] = INDICADORES[+selInd.value];
    const dados = fonte === "anual" ? D.anual.map((r) => [r.ano, r[col]]) : D.temporadas.map((r) => [r.temporada, r[col]]);
    const tend = (fonte === "anual" ? D.tendencias : D.tendencias_temporada).find((t) => t.indicador === col);
    document.getElementById("ind-titulo").textContent = titulo;
    document.getElementById("ind-sub").textContent = tend ?
      `Sen: ${sinal(tend.sen_por_decada, Math.abs(tend.sen_por_decada) < 1 ? 2 : 1)} ${unid.split(" ")[0]} por década; ${pTxt(tend.p_mk)} (Hamed–Rao: ${pTxt(tend.p_hamed_rao)})` +
      (fonte === "temporada" ? ". Temporada rotulada pelo ano em que termina." : "") : "";
    const c = svgEm("graf-indicador", 260, { l: 46 });
    const x = d3.scaleLinear().domain(d3.extent(dados, (d) => d[0])).range([0, c.w]);
    const ys = dados.map((d) => d[1]).filter((v) => v != null);
    const pad = (d3.max(ys) - d3.min(ys)) * 0.12 || 1;
    const y = d3.scaleLinear().domain([d3.min(ys) - pad, d3.max(ys) + pad]).nice().range([c.h, 0]);
    eixos(c, x, y, { fx: d3.format("d"), cy: Math.abs(d3.max(ys)) < 50 ? 1 : 0, rotY: unid });
    const cor = css("--n4");
    c.g.append("path").datum(dados.filter((d) => d[1] != null)).attr("fill", "none").attr("stroke", cor).attr("stroke-width", 2)
      .attr("stroke-linejoin", "round").attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])));
    if (tend) c.g.append("path").datum(senLinha(dados.map((d) => d[0]), dados.map((d) => d[1]), tend.sen_por_ano))
      .attr("fill", "none").attr("stroke", css("--tinta2")).attr("stroke-width", 1.5).attr("stroke-dasharray", "6 4")
      .attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])));
    c.g.selectAll("circle").data(dados.filter((d) => d[1] != null)).join("circle").attr("cx", (d) => x(d[0])).attr("cy", (d) => y(d[1]))
      .attr("r", 4).attr("fill", cor).attr("stroke", css("--superficie")).attr("stroke-width", 2);
    const guia = c.g.append("line").attr("y1", 0).attr("y2", c.h).attr("stroke", css("--eixo")).style("display", "none");
    c.g.append("rect").attr("width", c.w).attr("height", c.h).attr("fill", "transparent")
      .on("pointermove", (ev) => { const a = Math.round(x.invert(d3.pointer(ev)[0])); const d = dados.find((q) => q[0] === a);
        if (!d) return; guia.style("display", null).attr("x1", x(a)).attr("x2", x(a));
        mostrarDica(ev, String(a), [{ v: nf(d[1], Math.abs(d[1]) < 50 ? 1 : 0) + " " + unid.split(" ")[0], l: "", cor, caixa: false }]); })
      .on("pointerleave", () => { guia.style("display", "none"); esconderDica(); });
  }
  registrar(desenharIndicador);
  const ROT_IND = Object.fromEntries(INDICADORES.filter((d) => d[3] === "anual").map((d) => [d[0], d[1]]));
  tabelaHTML("tab-tend", ["Indicador", "Média", "Sen por década", "p (MK)", "p (Hamed–Rao)"],
    D.tendencias.map((t) => [ROT_IND[t.indicador] || t.indicador, nf(t.media), sinal(t.sen_por_decada, 2), nf(t.p_mk, 3), nf(t.p_hamed_rao, 3)]));

  // ---------------------------------------------------------------- entradas (pequenos múltiplos)
  const ENTRADAS = [
    ["vvel_media_dia", "Vento médio diurno a 10 m", "m/s", "--s-lightgbm"],
    ["ur_media", "Umidade relativa média", "%", "--s-elasticnet"],
    ["t_media", "Temperatura média do ar", "°C", "--s-xgboost"],
    ["rad_w_media_dia", "Radiação global diurna média", "W/m²", "--s-amarelo"],
    ["tmrt_media_dia", "Temperatura radiante média diurna", "°C", "--n4"],
    ["fracao_calmaria_<0,5", "Fração de horas de calmaria (< 0,5 m/s)", "fração", "--s-violeta"],
  ];
  function desenharEntradas() {
    const cont = document.getElementById("graf-entradas");
    cont.replaceChildren();
    // primeiro monta todos os cartões (a grade define a largura), depois desenha
    const fila = [];
    for (const [col, tit, un, corv] of ENTRADAS) {
      const card = document.createElement("div"); card.className = "cartao";
      const h = document.createElement("h3"); h.textContent = tit; card.appendChild(h);
      const t = D.entradas_tend.find((q) => q.indicador === col);
      const s = document.createElement("p"); s.className = "sub";
      s.textContent = t ? `Sen: ${sinal(t.sen_por_decada, Math.abs(t.sen_por_decada) < 1 ? 3 : 2)} ${un}/década; ${pTxt(t.p_mk)}` +
        (t.p_valor < 0.05 ? `. Mudança de patamar depois de ${t.ultimo_antes_mudanca}` : "") : "";
      card.appendChild(s);
      const alvo = document.createElement("div"); alvo.id = "ent-" + col.replace(/[^a-z_]/gi, ""); card.appendChild(alvo);
      cont.appendChild(card);
      fila.push([col, un, corv, t, alvo]);
    }
    for (const [col, un, corv, t, alvo] of fila) {
      const c = svgEm(alvo.id, 170, { l: 44, b: 24, t: 12 });
      const dados = D.entradas.map((r) => [r.ano, r[col]]).filter((d) => d[1] != null);
      const x = d3.scaleLinear().domain(d3.extent(dados, (d) => d[0])).range([0, c.w]);
      const ext = d3.extent(dados, (d) => d[1]); const pad = (ext[1] - ext[0]) * 0.15;
      const y = d3.scaleLinear().domain([ext[0] - pad, ext[1] + pad]).nice().range([c.h, 0]);
      eixos(c, x, y, { fx: d3.format("d"), tx: 5, ty: 4, cy: ext[1] < 5 ? 2 : (ext[1] < 50 ? 1 : 0) });
      const cor = css(corv);
      if (t && t.p_valor < 0.05) {
        const k = +t.ultimo_antes_mudanca + 0.5;
        c.g.append("path").attr("fill", "none").attr("stroke", css("--tinta2")).attr("stroke-width", 1.5).attr("stroke-dasharray", "6 4")
          .attr("d", d3.line()([[x(dados[0][0]), y(t.media_antes)], [x(k), y(t.media_antes)], [x(k), y(t.media_depois)], [x(dados[dados.length - 1][0]), y(t.media_depois)]]));
      }
      c.g.append("path").datum(dados).attr("fill", "none").attr("stroke", cor).attr("stroke-width", 2).attr("d", d3.line().x((d) => x(d[0])).y((d) => y(d[1])));
      c.g.append("rect").attr("width", c.w).attr("height", c.h).attr("fill", "transparent")
        .on("pointermove", (ev) => { const a = Math.round(x.invert(d3.pointer(ev)[0])); const d = dados.find((q) => q[0] === a);
          if (d) mostrarDica(ev, String(a), [{ v: nf(d[1], ext[1] < 5 ? 3 : 1) + " " + un, cor }]); })
        .on("pointerleave", esconderDica);
    }
  }
  registrar(desenharEntradas);

  // ---------------------------------------------------------------- contrafactuais
  const CEN = [["observado", "Observado", "--tinta"], ["vento_fixo", "Vento fixo", "--s-lightgbm"], ["ur_fixa", "UR fixa", "--s-elasticnet"],
    ["vento_e_ur_fixos", "Vento e UR fixos", "--s-violeta"], ["t_fixa", "Temperatura fixa", "--s-xgboost"], ["radiacao_fixa", "Radiação fixa", "--s-amarelo"]];
  const ligado = { observado: true, vento_fixo: true, ur_fixa: true, vento_e_ur_fixos: true, t_fixa: false, radiacao_fixa: false };
  let cfInd = "dias";
  segmentado("cf-ind", (v) => { cfInd = v; desenharCF(); });
  function desenharCF() {
    const fonte = cfInd === "dias" ? D.contrafactuais : D.contrafactuais_h34;
    const nomeInd = cfInd === "dias" ? "dias_nivel_3_ou_mais" : "horas_utci_34";
    const tend = D.contrafactuais_tend.filter((t) => t.indicador === nomeInd);
    legenda("cf-legenda", CEN.map(([k, n, cv]) => { const t = tend.find((q) => q.cenario === k);
      return { nome: `${n} (${sinal(t.sen_por_decada, cfInd === "dias" ? 1 : 0)}/década)`, cor: css(cv), tipo: "linha", trac: k !== "observado", desligado: !ligado[k], chave: k }; }),
      (it) => { ligado[it.chave] = !ligado[it.chave]; desenharCF(); });
    const c = svgEm("graf-cf", 260, { l: 46 });
    const anos = fonte.map((r) => r.ano);
    const x = d3.scaleLinear().domain(d3.extent(anos)).range([0, c.w]);
    const vals = fonte.flatMap((r) => CEN.filter(([k]) => ligado[k]).map(([k]) => r[k]));
    const y = d3.scaleLinear().domain(d3.extent(vals)).nice().range([c.h, 0]);
    eixos(c, x, y, { fx: d3.format("d"), rotY: cfInd === "dias" ? "dias por ano" : "horas por ano" });
    for (const [k, , cv] of CEN) {
      if (!ligado[k]) continue;
      c.g.append("path").datum(fonte).attr("fill", "none").attr("stroke", css(cv)).attr("stroke-width", 2)
        .attr("stroke-dasharray", k === "observado" ? null : "6 4").attr("d", d3.line().x((r) => x(r.ano)).y((r) => y(r[k])));
    }
    const guia = c.g.append("line").attr("y1", 0).attr("y2", c.h).attr("stroke", css("--eixo")).style("display", "none");
    c.g.append("rect").attr("width", c.w).attr("height", c.h).attr("fill", "transparent")
      .on("pointermove", (ev) => { const a = Math.round(x.invert(d3.pointer(ev)[0])); const r = fonte.find((q) => q.ano === a); if (!r) return;
        guia.style("display", null).attr("x1", x(a)).attr("x2", x(a));
        mostrarDica(ev, String(a), CEN.filter(([k]) => ligado[k]).map(([k, n, cv]) => ({ v: nf(r[k], 0), l: n, cor: css(cv) }))); })
      .on("pointerleave", () => { guia.style("display", "none"); esconderDica(); });
    tabelaHTML("tab-cf", ["Cenário", "Sen por década", "p (MK)", "Parcela da tendência explicada"],
      CEN.map(([k, n]) => { const t = tend.find((q) => q.cenario === k);
        return [n, sinal(t.sen_por_decada, cfInd === "dias" ? 2 : 1), nf(t.p_mk, 3), k === "observado" ? "–" : nf(t["parcela_atribuida_%"], 0) + "%"]; }));
  }
  registrar(desenharCF);

  // ---------------------------------------------------------------- previsão
  if (D.prev_metricas) {
    const ORDEM = ["persistencia", "persistencia_diaria", "climatologia", "elasticnet", "lightgbm", "xgboost"];
    const H = [1, 6, 24];
    legenda("rmse-legenda", ORDEM.map((m) => ({ nome: NOME_MOD[m], cor: css(COR_MOD[m]), tipo: "linha", trac: ["persistencia", "persistencia_diaria", "climatologia"].includes(m) })));
    const desenharRMSE = () => {
      const c = svgEm("graf-rmse", 250, { l: 44 });
      const x = d3.scalePoint().domain(H).range([0, c.w]).padding(0.3);
      const y = d3.scaleLinear().domain([0, d3.max(D.prev_metricas, (m) => m.rmse) * 1.1]).nice().range([c.h, 0]);
      eixos(c, x, y, { ax: d3.axisBottom(x).tickFormat((h) => h + " h").tickSizeOuter(0), rotY: "REQM (°C)", cy: 0 });
      for (const m of ORDEM) {
        const pts = H.map((h) => D.prev_metricas.find((q) => q.modelo === m && q.h === h)).filter(Boolean);
        const base = ["persistencia", "persistencia_diaria", "climatologia"].includes(m);
        c.g.append("path").datum(pts).attr("fill", "none").attr("stroke", css(COR_MOD[m])).attr("stroke-width", 2)
          .attr("stroke-dasharray", base ? "6 4" : null).attr("d", d3.line().x((q) => x(q.h)).y((q) => y(q.rmse)));
        c.g.selectAll(null).data(pts).join("circle").attr("cx", (q) => x(q.h)).attr("cy", (q) => y(q.rmse)).attr("r", 4)
          .attr("fill", css(COR_MOD[m])).attr("stroke", css("--superficie")).attr("stroke-width", 2);
      }
      H.forEach((h) => c.g.append("rect").attr("x", x(h) - x.step() / 2).attr("width", x.step()).attr("height", c.h).attr("fill", "transparent")
        .on("pointermove", (ev) => mostrarDica(ev, `Horizonte de ${h} h`, ORDEM.map((m) => { const q = D.prev_metricas.find((z) => z.modelo === m && z.h === h);
          return { v: nf(q.rmse, 2) + " °C", l: NOME_MOD[m], cor: css(COR_MOD[m]) }; })))
        .on("pointerleave", esconderDica));
    };
    registrar(desenharRMSE);
    tabelaHTML("tab-rmse", ["Modelo", "REQM 1 h", "REQM 6 h", "REQM 24 h", "Habilidade 1 h", "Habilidade 6 h", "Habilidade 24 h"],
      ORDEM.map((m) => { const q = (h) => D.prev_metricas.find((z) => z.modelo === m && z.h === h);
        return [NOME_MOD[m], ...H.map((h) => nf(q(h).rmse, 2)), ...H.map((h) => nf(100 * q(h).skill_vs_melhor_referencia, 0) + "%")]; }));

    let limCSI = "34";
    const CORES_H = { 1: "#9dc8f7", 6: "#338ced", 24: "#0f4a96" };
    legenda("csi-legenda", H.map((h) => ({ nome: h + " h", cor: CORES_H[h] })));
    const MODS_CSI = ["persistencia", "persistencia_diaria", "elasticnet", "lightgbm", "xgboost"];
    const desenharCSI = () => {
      const lim = +limCSI;
      const c = svgEm("graf-csi", 250, { l: 40, b: 34 });
      const x0 = d3.scaleBand().domain(MODS_CSI).range([0, c.w]).padding(0.2);
      const x1 = d3.scaleBand().domain(H).range([0, x0.bandwidth()]).padding(0.12);
      const y = d3.scaleLinear().domain([0, 1]).range([c.h, 0]);
      eixos(c, x0, y, { ax: d3.axisBottom(x0).tickFormat((m) => NOME_MOD[m].replace("Persistência diária", "Pers. diária")).tickSizeOuter(0), cy: 1 });
      for (const m of MODS_CSI) for (const h of H) {
        const q = D.prev_limiares.find((z) => z.modelo === m && z.h === h && z.limiar === lim); if (!q) continue;
        const bw = Math.min(24, x1.bandwidth());
        c.g.append("rect").attr("x", x0(m) + x1(h) + (x1.bandwidth() - bw) / 2).attr("width", bw).attr("y", y(q.CSI)).attr("height", c.h - y(q.CSI))
          .attr("rx", 2).attr("fill", CORES_H[h])
          .on("pointermove", function (ev) { d3.select(this).attr("class", "marca-hover");
            mostrarDica(ev, `${NOME_MOD[m]}, ${h} h, UTCI ≥ ${lim} °C`, [{ v: "CSI " + nf(q.CSI, 2) }, { v: "POD " + nf(q.POD, 2) }, { v: "FAR " + nf(q.FAR, 2) }]); })
          .on("pointerleave", function () { d3.select(this).attr("class", null); esconderDica(); });
      }
      tabelaHTML("tab-csi", ["Modelo", "Horizonte", "POD", "FAR", "CSI", "HSS", "Eventos"],
        D.prev_limiares.filter((z) => z.limiar === lim && MODS_CSI.concat(["climatologia"]).includes(z.modelo))
          .map((z) => [NOME_MOD[z.modelo], z.h + " h", nf(z.POD, 2), nf(z.FAR, 2), nf(z.CSI, 2), nf(z.HSS, 2), z.n_eventos]));
    };
    segmentado("csi-limiar", (v) => { limCSI = v; desenharCSI(); });
    registrar(desenharCSI);

    const selM = document.getElementById("cont-modelo");
    Object.keys(D.prev_contingencia).forEach((m) => { const o = document.createElement("option"); o.value = m; o.textContent = NOME_MOD[m]; if (m === "lightgbm") o.selected = true; selM.appendChild(o); });
    const desenharCont = () => {
      const tab = D.prev_contingencia[selM.value];
      const ks = [1, 2, 3, 4, 5].filter((k, i) => d3.sum(tab[i]) > 0 || d3.sum(tab, (l) => l[i]) > 0);
      const c = svgEm("graf-cont", 250, { l: 70, b: 40, t: 8 });
      const lado = Math.min(c.w, c.h);
      const x = d3.scaleBand().domain(ks).range([0, lado]).padding(0.06);
      const y = d3.scaleBand().domain(ks).range([0, lado]).padding(0.06);
      const cor = d3.scaleSequential(d3.interpolateLab(css("--superficie-2"), css("--s-lightgbm"))).domain([0, 100]);
      ks.forEach((ko) => { const i = ko - 1; const linha = tab[i]; const tot = d3.sum(linha);
        ks.forEach((kp) => { const v = linha[kp - 1]; const pct = tot ? 100 * v / tot : 0;
          c.g.append("rect").attr("x", x(kp)).attr("y", y(ko)).attr("width", x.bandwidth()).attr("height", y.bandwidth()).attr("rx", 3).attr("fill", cor(pct))
            .on("pointermove", (ev) => mostrarDica(ev, `Observado Nível ${ko}, previsto Nível ${kp}`, [{ v: v + " dias", l: `(${nf(pct, 0)}% da linha)` }]))
            .on("pointerleave", esconderDica);
          c.g.append("text").attr("x", x(kp) + x.bandwidth() / 2).attr("y", y(ko) + y.bandwidth() / 2 + 4).attr("text-anchor", "middle")
            .attr("font-size", 12).style("fill", pct > 55 ? "#ffffff" : css("--tinta")).style("pointer-events", "none").text(v); }); });
      c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${lado})`).call(d3.axisBottom(x).tickFormat((k) => "N" + k).tickSize(0)).select(".domain").remove();
      c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y).tickFormat((k) => "N" + k).tickSize(0)).select(".domain").remove();
      c.g.append("text").attr("x", lado / 2).attr("y", lado + 30).attr("text-anchor", "middle").attr("font-size", 11.5).text("previsto");
      c.g.append("text").attr("x", -lado / 2).attr("y", -42).attr("transform", "rotate(-90)").attr("text-anchor", "middle").attr("font-size", 11.5).text("observado");
    };
    selM.addEventListener("change", desenharCont);
    registrar(desenharCont);
    tabelaHTML("tab-dia", ["Modelo", "Acerto exato", "Até 1 nível", "HSS", "CSI Nível 2+", "CSI Nível 3+", "CSI Nível 4+"],
      D.prev_dia_seguinte.filter((r) => NOME_MOD[r.modelo] && r.modelo !== "persistencia_diaria")
        .map((r) => [NOME_MOD[r.modelo], nf(100 * r.acerto_exato, 0) + "%", nf(100 * r.acerto_ate_1_nivel, 0) + "%", nf(r.HSS_multiclasse, 2), nf(r["CSI_2+"], 2), nf(r["CSI_3+"], 2), nf(r["CSI_4+"], 2)]));

    legenda("conf-legenda", [["1h", "1 h", "#9dc8f7"], ["6h", "6 h", "#338ced"], ["24h", "24 h", "#0f4a96"]].map(([k, n, cr]) => ({ nome: n, cor: cr, tipo: "linha" })));
    const desenharConf = () => {
      const c = svgEm("graf-conf", 260, { l: 44 });
      const lado = Math.min(c.w, c.h);
      const x = d3.scaleLinear().domain([0, 1]).range([0, lado]);
      const y = d3.scaleLinear().domain([0, 1]).range([lado, 0]);
      c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${lado})`).call(d3.axisBottom(x).ticks(5).tickFormat((v) => nf(v, 1)));
      c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y).ticks(5).tickFormat((v) => nf(v, 1)));
      c.g.append("line").attr("x1", 0).attr("y1", lado).attr("x2", lado).attr("y2", 0).attr("stroke", css("--eixo")).attr("stroke-dasharray", "6 4");
      for (const [k, cr] of [["1h", "#9dc8f7"], ["6h", "#338ced"], ["24h", "#0f4a96"]]) {
        const pts = (D.prev_conf[k] || []).filter((p) => p.n >= 20);
        c.g.append("path").datum(pts).attr("fill", "none").attr("stroke", cr).attr("stroke-width", 2).attr("d", d3.line().x((p) => x(p.prob_media)).y((p) => y(p.freq_obs)));
        c.g.selectAll(null).data(pts).join("circle").attr("cx", (p) => x(p.prob_media)).attr("cy", (p) => y(p.freq_obs)).attr("r", 4).attr("fill", cr)
          .attr("stroke", css("--superficie")).attr("stroke-width", 2)
          .on("pointermove", (ev, p) => mostrarDica(ev, `${k.replace("h", " h")}`, [{ v: nf(p.freq_obs, 2), l: `observado, para ${nf(p.prob_media, 2)} previsto (${p.n} h)`, cor: cr }]))
          .on("pointerleave", esconderDica);
      }
      c.g.append("text").attr("x", lado / 2).attr("y", lado + 28).attr("text-anchor", "middle").attr("font-size", 11.5).text("probabilidade prevista");
    };
    registrar(desenharConf);
    tabelaHTML("tab-prob", ["Horizonte", "Limiar", "Brier", "BSS", "ROC AUC"],
      D.prev_prob.map((p) => [p.h + " h", "≥ " + p.limiar + " °C", nf(p.brier, 3), nf(p.BSS, 2), nf(p.ROC_AUC, 2)]));

    if (D.prev_shap) {
      legenda("shap-legenda", H.map((h) => ({ nome: h + " h", cor: CORES_H[h] })));
      const desenharShap = () => {
        const fams = [...new Set(D.prev_shap.map((s) => s.familia))];
        const tot = Object.fromEntries(H.map((h) => [h, d3.sum(D.prev_shap.filter((s) => s.h === h), (s) => s.valor)]));
        const pct = (f, h) => { const s = D.prev_shap.find((q) => q.familia === f && q.h === h); return s ? 100 * s.valor / tot[h] : 0; };
        fams.sort((a, b) => d3.max(H, (h) => pct(b, h)) - d3.max(H, (h) => pct(a, h)));
        const c = svgEm("graf-shap", 40 + fams.length * 30, { l: 200, b: 28 });
        const y0 = d3.scaleBand().domain(fams).range([0, c.h]).padding(0.18);
        const y1 = d3.scaleBand().domain(H).range([0, y0.bandwidth()]).padding(0.1);
        const x = d3.scaleLinear().domain([0, d3.max(fams, (f) => d3.max(H, (h) => pct(f, h))) * 1.05]).range([0, c.w]);
        c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${c.h})`).call(d3.axisBottom(x).ticks(5).tickFormat((v) => v + "%"));
        c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y0).tickSize(0)).select(".domain").remove();
        for (const f of fams) for (const h of H) {
          const v = pct(f, h);
          c.g.append("rect").attr("y", y0(f) + y1(h)).attr("height", y1.bandwidth()).attr("x", 0).attr("width", x(v)).attr("rx", 2).attr("fill", CORES_H[h])
            .on("pointermove", (ev) => mostrarDica(ev, f, [{ v: nf(v) + "%", l: `em ${h} h`, cor: CORES_H[h], caixa: true }]))
            .on("pointerleave", esconderDica);
        }
      };
      registrar(desenharShap);
    }

    // estudo de caso
    const caso = D.caso_horario.map((r) => ({ ...r, t: new Date(r.datahora_local.replace(" ", "T")) }));
    const cn = D.caso_niveis;
    const ec = R.estudo_caso;
    const fmtD = (s) => { const [a, m, d] = s.slice(0, 10).split("-"); return `${d}/${m}/${a}`; };
    document.getElementById("caso-titulo").textContent = `Episódio de calor de ${fmtD(ec.inicio)} a ${fmtD(ec.fim)}`;
    document.getElementById("caso-intro").textContent =
      `${ec.dias} dias seguidos em Nível 3 ou acima, com máxima de Nível ${ec.nivel_max} e UTCI máximo de ${nf(ec.pico_utci)} °C. Observado e previsões do LightGBM com 6 e 24 h de antecedência.`;
    legenda("caso-legenda", [{ nome: "Observado", cor: css("--tinta"), tipo: "linha" }, { nome: "LightGBM 6 h", cor: css("--s-xgboost"), tipo: "linha" },
      { nome: "LightGBM 24 h", cor: css("--s-lightgbm"), tipo: "linha", trac: true }, { nome: "Intervalo de 90% (24 h)", cor: css("--s-lightgbm") }]);
    const desenharCaso = () => {
      const c = svgEm("graf-caso", 330, { l: 44, b: 54 });
      const hPrinc = c.h - 40;
      const x = d3.scaleTime().domain(d3.extent(caso, (r) => r.t)).range([0, c.w]);
      const vmax = d3.max(caso, (r) => Math.max(r.observado ?? 0, r.hi_24h ?? 0));
      const y = d3.scaleLinear().domain([Math.max(10, d3.min(caso, (r) => r.observado) - 3), vmax + 2]).range([hPrinc, 0]);
      const faixas = [[-10, 28, 1], [28, 34, 2], [34, 38, 3], [38, 46, 4], [46, 60, 5]];
      for (const [lo, hi, k] of faixas) {
        const a = Math.max(lo, y.domain()[0]), b = Math.min(hi, y.domain()[1]); if (b <= a) continue;
        c.g.append("rect").attr("x", 0).attr("width", c.w).attr("y", y(b)).attr("height", y(a) - y(b)).attr("fill", corNivel(k)).attr("opacity", 0.16);
      }
      c.g.append("g").attr("class", "eixo").call(d3.axisLeft(y).ticks(5).tickFormat((v) => v + " °C"));
      const area = d3.area().defined((r) => r.lo_24h != null).x((r) => x(r.t)).y0((r) => y(r.lo_24h)).y1((r) => y(r.hi_24h));
      c.g.append("path").datum(caso).attr("fill", css("--s-lightgbm")).attr("opacity", 0.12).attr("d", area);
      const linha = (k) => d3.line().defined((r) => r[k] != null).x((r) => x(r.t)).y((r) => y(r[k]));
      c.g.append("path").datum(caso).attr("fill", "none").attr("stroke", css("--s-lightgbm")).attr("stroke-width", 1.6).attr("stroke-dasharray", "6 4").attr("d", linha("lightgbm_24h"));
      c.g.append("path").datum(caso).attr("fill", "none").attr("stroke", css("--s-xgboost")).attr("stroke-width", 1.6).attr("d", linha("lightgbm_6h"));
      c.g.append("path").datum(caso).attr("fill", "none").attr("stroke", css("--tinta")).attr("stroke-width", 2).attr("d", linha("observado"));
      // faixas diárias de nível
      const gD = c.g.append("g").attr("transform", `translate(0,${hPrinc + 8})`);
      const dia = 864e5;
      for (const d of cn) {
        const t0 = new Date(d.data.slice(0, 10) + "T00:00"), t1 = new Date(+t0 + dia - 36e5);
        if (t1 < x.domain()[0] || t0 > x.domain()[1]) continue;
        gD.append("rect").attr("x", x(t0)).attr("width", Math.max(1, x(t1) - x(t0))).attr("y", 0).attr("height", 14).attr("fill", corNivel(d.nivel));
        gD.append("text").attr("x", (x(t0) + x(t1)) / 2).attr("y", 11).attr("text-anchor", "middle").attr("font-size", 10).style("fill", txtNivel(d.nivel)).text(d.nivel);
      }
      gD.append("text").attr("x", -6).attr("y", 11).attr("text-anchor", "end").attr("font-size", 10.5).text("obs.");
      c.g.append("g").attr("class", "eixo").attr("transform", `translate(0,${hPrinc + 26})`)
        .call(d3.axisBottom(x).ticks(d3.timeDay.every(2)).tickFormat(d3.timeFormat("%d/%m")));
      const guia = c.g.append("line").attr("y1", 0).attr("y2", hPrinc).attr("stroke", css("--eixo")).style("display", "none");
      const bis = d3.bisector((r) => r.t).center;
      c.g.append("rect").attr("width", c.w).attr("height", hPrinc).attr("fill", "transparent")
        .on("pointermove", (ev) => { const r = caso[bis(caso, x.invert(d3.pointer(ev)[0]))]; if (!r) return;
          guia.style("display", null).attr("x1", x(r.t)).attr("x2", x(r.t));
          const p = (n) => String(n).padStart(2, "0");
          mostrarDica(ev, `${p(r.t.getDate())}/${p(r.t.getMonth() + 1)} ${p(r.t.getHours())}h`, [
            { v: nf(r.observado) + " °C", l: "observado", cor: css("--tinta") },
            { v: nf(r.lightgbm_6h) + " °C", l: "LightGBM 6 h", cor: css("--s-xgboost") },
            { v: nf(r.lightgbm_24h) + " °C", l: `LightGBM 24 h (90%: ${nf(r.lo_24h)} a ${nf(r.hi_24h)})`, cor: css("--s-lightgbm") }]); })
        .on("pointerleave", () => { guia.style("display", "none"); esconderDica(); });
    };
    registrar(desenharCaso);
  } else {
    document.getElementById("previsao").style.display = "none";
    document.getElementById("episodio").style.display = "none";
  }

  // ---------------------------------------------------------------- downloads
  const ARQS = [
    ["T04_niveis_diarios.csv", "Nível de calor de cada dia (2001–2025), com diagnósticos do protocolo"],
    ["T05_frequencia_niveis.csv", "Frequência dos níveis no ano e na temporada"],
    ["T06_efeito_das_regras.csv", "Efeito de cada regra do protocolo"],
    ["T07_niveis_por_mes.csv", "Níveis por mês"],
    ["T02_freq_utci_34_mes_hora.csv", "Horas com UTCI ≥ 34 °C por mês e hora (há também 28, 32 e 38 °C)"],
    ["T09_indicadores_anuais.csv", "Indicadores anuais"],
    ["T09b_temporadas_calor.csv", "Indicadores das temporadas de calor"],
    ["T10_tendencias.csv", "Tendências (Mann–Kendall, Hamed–Rao, Sen)"],
    ["T11b_tendencias_e_pettitt_entradas.csv", "Tendências e pontos de mudança das variáveis de entrada"],
    ["T12c_contrafactuais_tendencias.csv", "Contrafactuais e parcela atribuída"],
    ["T14_teste_metricas_continuas.csv", "Métricas da previsão no teste"],
    ["T15_teste_limiares_protocolo.csv", "POD, FAR e CSI nos limiares do protocolo"],
    ["T20_nivel_gatilho_dia_seguinte.csv", "Nível do dia seguinte"],
  ];
  const ul = document.getElementById("downloads");
  for (const [f, desc] of ARQS) {
    const li = document.createElement("li"); const a = document.createElement("a");
    a.href = "tabelas/" + f; a.textContent = desc; li.appendChild(a); ul.appendChild(li);
  }

  // ---------------------------------------------------------------- tema e redimensionamento
  const botao = document.getElementById("botao-tema");
  const temaAtual = () => raiz.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const rotular = () => { botao.textContent = temaAtual() === "dark" ? "Tema claro" : "Tema escuro"; };
  try { const s = localStorage.getItem("tema-utci-poa"); if (s) raiz.dataset.theme = s; } catch (e) { /* sem armazenamento */ }
  rotular();
  const redesenhar = () => { legenda("cal-legenda", [1, 2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
    legenda("mes-legenda", [1, 2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
    legenda("anos-legenda", [2, 3, 4, 5].map((k) => ({ nome: "Nível " + k, cor: corNivel(k) })));
    renders.forEach((f) => f()); };
  botao.addEventListener("click", () => { raiz.dataset.theme = temaAtual() === "dark" ? "light" : "dark";
    try { localStorage.setItem("tema-utci-poa", raiz.dataset.theme); } catch (e) { /* sem armazenamento */ }
    rotular(); redesenhar(); });
  let tmr; window.addEventListener("resize", () => { clearTimeout(tmr); tmr = setTimeout(redesenhar, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { rotular(); redesenhar(); });
})();
