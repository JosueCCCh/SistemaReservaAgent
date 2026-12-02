#!/usr/bin/env node
/**
 * Copia la base vectorial ChromaDB desde su fuente versionada (rag_labs_urp/chroma_db)
 * hasta la ruta que lee el servidor (server/data/chroma_db, ver RAG_DB_PATH en config.py).
 *
 * Uso:
 *   node tools/setup-rag.mjs            # copia solo si el destino no existe (idempotente)
 *   node tools/setup-rag.mjs --force    # sobrescribe el destino
 *   npm run rag:setup
 *
 * Fuente: rag_labs_urp/chroma_db (colección `reglamentos_labs`, 365 chunks, 8 documentos).
 * Si la fuente no existe solo avisa: el servidor la copiará solo en el arranque
 * (inicializar_rag), y si aun así falta, los reglamentos responderán con un mensaje de error.
 */
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const FUENTE = join(ROOT, 'rag_labs_urp', 'chroma_db');
const DESTINO = join(ROOT, 'server', 'data', 'chroma_db');
const FORZAR = process.argv.includes('--force');

function tamanoMb(ruta) {
  let bytes = 0;
  const pendientes = [ruta];
  while (pendientes.length) {
    const actual = pendientes.pop();
    let entradas = [];
    try {
      entradas = readdirSync(actual, { withFileTypes: true });
    } catch {
      continue;
    }
    for (const entrada of entradas) {
      const hijo = join(actual, entrada.name);
      if (entrada.isDirectory()) pendientes.push(hijo);
      else if (entrada.isFile()) bytes += statSync(hijo).size;
    }
  }
  return (bytes / (1024 * 1024)).toFixed(1);
}

if (!existsSync(FUENTE)) {
  console.log(`[rag:setup] Fuente no encontrada: ${FUENTE}`);
  console.log('[rag:setup] No pasa nada: inicializar_rag() la copiará sola en el arranque del servidor.');
  process.exit(0);
}

if (existsSync(DESTINO) && !FORZAR) {
  console.log(`[rag:setup] Ya existe: ${DESTINO}`);
  console.log('[rag:setup] Usa "npm run rag:setup -- --force" para volver a copiarla.');
  process.exit(0);
}

mkdirSync(dirname(DESTINO), { recursive: true });
if (existsSync(DESTINO)) rmSync(DESTINO, { recursive: true, force: true });
cpSync(FUENTE, DESTINO, { recursive: true });

console.log(`[rag:setup] Copiada ${FUENTE}`);
console.log(`       ->  ${DESTINO} (${tamanoMb(DESTINO)} MB)`);
console.log('[rag:setup] Colección esperada: reglamentos_labs (365 chunks, 8 documentos).');
console.log('[rag:setup] Listo. El servidor la detectará en el arranque.');
