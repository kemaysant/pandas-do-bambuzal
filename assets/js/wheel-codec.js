// wheel-codec.js — Tibia Panda ↔ código oficial da Roda do Destino (Wheel of Destiny)
//
// Formato pós-Winter Update 2026 (30/11/2026), conferido com o planner oficial do Tibia.com
// (tibia.com/community/?subtopic=wheelofdestinyplanner):
//   <letra da vocação K/P/S/D/M><versão 0|1><base64url sem "=" de deflate-raw(bytes)>
//   bytes[0..35]  = pontos de cada fatia, na ordem EGridTile do jogo
//   bytes[36..]   = gemas encaixadas (v1: 8 vessels × 3 bytes; v0: 4 vessels × 3 bytes), 255 = vazio
// Versão 1 = roda nova (8 Gem Vessels). Versão 0 = código antigo (antes do Winter Update 2026):
// lido normalmente, mas a disposição das fatias mudou, então o import avisa.
// Não depende mais do módulo WASM (wheel-codec-core.js); usa só deflate-raw nativo do navegador.
//
// wheelPts é indexado pelo índice de fatia do Tibia Panda `i` (0..35, igual ao TP_WHEEL).
// O mapa fatia Panda -> EGridTile foi validado como isomorfismo de grafo (48 arestas) e
// conferido com o planner oficial (código K1… com 317 pts decodificado igual).

// Panda slot index i (0..35)  ->  EGridTile value (0..35)
const I2V = {0:21,1:20,2:14,3:15,4:22,5:27,6:26,7:19,8:13,9:8,10:9,11:16,12:23,13:28,14:33,15:32,16:25,17:18,18:12,19:7,20:2,21:3,22:10,23:17,24:29,25:34,26:31,27:24,28:6,29:1,30:4,31:11,32:35,33:30,34:0,35:5};
const V2I = {}; for (const i in I2V) V2I[I2V[i]] = +i;

const VOC_BY_PREFIX = { K:'knight', P:'paladin', S:'sorcerer', D:'druid', M:'monk' };
const PREFIX_BY_VOC = { knight:'K', paladin:'P', sorcerer:'S', druid:'D', monk:'M' };
const CUR_VERSION = '1';
const GEM_BYTES = { '0': 12, '1': 24 };

function _b64urlToBytes(s) {
  s = String(s).replace(/-/g, '+').replace(/_/g, '/');
  while (s.length % 4) s += '=';
  const bin = atob(s); const out = new Uint8Array(bin.length);
  for (let k = 0; k < bin.length; k++) out[k] = bin.charCodeAt(k);
  return out;
}
function _bytesToB64url(bytes) {
  let bin = ''; for (let k = 0; k < bytes.length; k++) bin += String.fromCharCode(bytes[k]);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
async function _pipe(bytes, stream) {
  const buf = await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer();
  return new Uint8Array(buf);
}
function _needStreams() {
  if (typeof DecompressionStream === 'undefined' || typeof CompressionStream === 'undefined')
    throw new Error('Navegador sem suporte a compressão (atualize o navegador).');
}

/** Lê um código do jogo -> { voc, wheelPts:{i:pts}, spent, version, legacy }. */
export async function importarDoTibia(code) {
  code = String(code || '').trim();
  const m = code.match(/[?&]code=([^&#\s]+)/); if (m) code = decodeURIComponent(m[1]); // aceita link do planner
  if (!code) throw new Error('Código vazio.');
  const voc = VOC_BY_PREFIX[code[0].toUpperCase()];
  if (!voc) throw new Error('Código de roda inválido (vocação não reconhecida: "' + code[0] + '").');
  const ver = code[1];
  if (!(ver in GEM_BYTES)) throw new Error('Versão de código desconhecida ("' + ver + '").');
  _needStreams();
  let raw;
  try { raw = await _pipe(_b64urlToBytes(code.slice(2)), new DecompressionStream('deflate-raw')); }
  catch (e) { throw new Error('Código corrompido (não consegui descompactar).'); }
  if (raw.length < 36) throw new Error('Código incompleto.');
  const wheelPts = {}; let spent = 0;
  for (let v = 0; v < 36; v++) {
    const p = raw[v]; if (p > 0 && p !== 255) { wheelPts[V2I[v]] = p; spent += p; }
  }
  return { voc, wheelPts, spent, version: +ver, legacy: ver !== CUR_VERSION };
}

/** Gera o código do jogo (versão atual) -> { code, spent, wanted, complete }. */
export async function copiarProJogo(wheelPts, voc) {
  voc = String(voc || '').toLowerCase();
  const pre = PREFIX_BY_VOC[voc]; if (!pre) throw new Error('Vocação inválida.');
  _needStreams();
  const bytes = new Uint8Array(36 + GEM_BYTES[CUR_VERSION]);
  bytes.fill(255, 36);
  let spent = 0;
  for (const i in (wheelPts || {})) {
    const v = I2V[+i]; if (v === undefined) continue;
    const p = Math.max(0, Math.min(200, Math.round(+wheelPts[i] || 0)));
    bytes[v] = p; spent += p;
  }
  const comp = await _pipe(bytes, new CompressionStream('deflate-raw'));
  return { code: pre + CUR_VERSION + _bytesToB64url(comp), spent, wanted: spent, complete: true };
}

/** Pré-carrega (compatibilidade com a API antiga; não há mais WASM). */
export function ready() { return Promise.resolve(true); }

if (typeof window !== 'undefined') {
  window.TibiaWheelCodec = { importarDoTibia, copiarProJogo, ready };
}

export default { importarDoTibia, copiarProJogo, ready };
