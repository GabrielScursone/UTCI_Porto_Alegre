// Monta um manuscrito .docx no padrão Springer a partir de um spec JSON.
// Uso: node docx_builder.js spec.json saida.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType,
  AlignmentType, BorderStyle, Footer, PageNumber, LineNumberRestartFormat, HighlightColor,
  ShadingType, VerticalAlign,
} = require("docx");

const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const FONT = spec.font || "Times New Roman";
const SIZE = Math.round((spec.size_pt || 12) * 2);
const LINE = Math.round(240 * (spec.line_spacing || 1.5));
const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1418; // A4, 2,5 cm
const TEXT_W = PAGE_W - 2 * MARGIN;

// *itálico*  **negrito**  ^sobrescrito^  ~subscrito~  [[destaque amarelo]]
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|\^[^^]+\^|~[^~]+~|\[\[[^\]]+\]\])/g;
  let last = 0, m;
  const push = (t, extra = {}) => {
    if (t.length) out.push(new TextRun({ text: t, font: FONT, size: base.size || SIZE, ...base, ...extra }));
  };
  while ((m = re.exec(text)) !== null) {
    push(text.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("**")) push(tok.slice(2, -2), { bold: true });
    else if (tok.startsWith("*")) push(tok.slice(1, -1), { italics: true });
    else if (tok.startsWith("^")) push(tok.slice(1, -1), { superScript: true });
    else if (tok.startsWith("~")) push(tok.slice(1, -1), { subScript: true });
    else push(tok.slice(2, -2), { highlight: HighlightColor.YELLOW });
    last = m.index + tok.length;
  }
  push(text.slice(last));
  return out;
}

const ALIGN = { center: AlignmentType.CENTER, justify: AlignmentType.JUSTIFIED, left: AlignmentType.LEFT };

function para(b) {
  return new Paragraph({
    alignment: ALIGN[b.align || "justify"],
    spacing: { line: LINE, before: b.before || 0, after: b.after === undefined ? 120 : b.after },
    indent: b.hanging ? { left: 567, hanging: 567 } : (b.indent ? { firstLine: 425 } : undefined),
    keepNext: !!b.keepNext,
    children: runs(b.text, { bold: !!b.bold, size: b.size ? Math.round(b.size * 2) : SIZE }),
  });
}

function heading(b, nivel) {
  const size = nivel === 1 ? SIZE + 2 : SIZE;
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { line: LINE, before: nivel === 1 ? 240 : 180, after: 120 },
    keepNext: true,
    children: runs(b.text, { bold: nivel <= 2, italics: nivel === 3, size }),
  });
}

const borda = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const semBorda = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };

function tabela(b) {
  const n = b.header.length;
  const total = TEXT_W;
  const pesos = b.widths || Array(n).fill(1);
  const soma = pesos.reduce((a, c) => a + c, 0);
  const larg = pesos.map(p => Math.floor(total * p / soma));
  larg[larg.length - 1] += total - larg.reduce((a, c) => a + c, 0);
  const tsize = Math.round((b.size_pt || 9) * 2);
  const celula = (t, i, cab, ultima) => new TableCell({
    width: { size: larg[i], type: WidthType.DXA },
    verticalAlign: VerticalAlign.CENTER,
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
    borders: { top: cab ? borda : semBorda, bottom: (cab || ultima) ? borda : semBorda,
               left: semBorda, right: semBorda },
    children: [new Paragraph({
      alignment: i === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
      spacing: { line: 240, before: 0, after: 0 },
      children: runs(String(t), { size: tsize, bold: cab }),
    })],
  });
  const linhas = [new TableRow({ tableHeader: true, children: b.header.map((t, i) => celula(t, i, true, false)) })];
  b.rows.forEach((r, k) => linhas.push(new TableRow({
    children: r.map((t, i) => celula(t, i, false, k === b.rows.length - 1)) })));
  const out = [];
  out.push(new Paragraph({
    spacing: { line: LINE, before: 240, after: 80 }, keepNext: true, alignment: AlignmentType.LEFT,
    children: [...runs(`**${b.label}**`), ...runs(" " + b.caption)],
  }));
  out.push(new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: larg, rows: linhas }));
  if (b.note) out.push(new Paragraph({ spacing: { line: 240, before: 60, after: 200 },
    children: runs(b.note, { size: tsize }) }));
  else out.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
  return out;
}

function figura(b) {
  const largPx = Math.round((b.width_cm || 16) / 2.54 * 96);
  const altPx = Math.round(largPx * b.h_px / b.w_px);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 80 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(b.path),
        transformation: { width: largPx, height: altPx },
        altText: { title: b.label, description: b.caption, name: b.label } })] }),
    new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, before: 0, after: 240 },
      children: [...runs(`**${b.label}**`), ...runs(" " + b.caption)] }),
  ];
}

const filhos = [];
for (const b of spec.blocks) {
  if (b.type === "title") filhos.push(new Paragraph({ alignment: AlignmentType.LEFT,
    spacing: { line: LINE, after: 240 }, children: runs(b.text, { bold: true, size: SIZE + 8 }) }));
  else if (b.type === "p") filhos.push(para(b));
  else if (b.type === "h1") filhos.push(heading(b, 1));
  else if (b.type === "h2") filhos.push(heading(b, 2));
  else if (b.type === "h3") filhos.push(heading(b, 3));
  else if (b.type === "pagebreak") filhos.push(new Paragraph({ pageBreakBefore: true, children: [] }));
  else if (b.type === "table") filhos.push(...tabela(b));
  else if (b.type === "figure") filhos.push(...figura(b));
  else if (b.type === "ref") filhos.push(para({ ...b, hanging: true, align: "left", after: 60 }));
}

const props = {
  page: { size: { width: PAGE_W, height: PAGE_H },
          margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } },
};
if (spec.line_numbers) props.lineNumbers = { countBy: 1, restart: LineNumberRestartFormat.CONTINUOUS, distance: 283 };

const doc = new Document({
  creator: spec.creator || "",
  title: spec.doc_title || "",
  styles: { default: { document: { run: { font: FONT, size: SIZE } } } },
  sections: [{
    properties: props,
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children: filhos,
  }],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(process.argv[3], buf); console.log("ok", process.argv[3]); });
