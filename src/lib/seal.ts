import { shake256 } from "@noble/hashes/sha3.js";
import { hexToBytes, utf8ToBytes } from "@noble/hashes/utils.js";
import { encode } from "uqr";

// The check-in code as the teacher's screen shows it. The server scores every scan against
// these exact cells (`render` in src/entro_sign/services/seal.py); change both or neither.
export const GRID = 224;
export const FRAME_MS = 1000 / 30;
export const FRAMES = 150;
const RING = 4;
const MODULE = 2;
const WINDOW = 66;

const inRing = (i: number) => i < RING || i >= GRID - RING;

function fill(cells: Uint8Array, x: number, y: number, size: number, grey: number): void {
  for (let dy = 0; dy < size; dy++)
    cells.fill(grey, (y + dy) * GRID + x, (y + dy) * GRID + x + size);
}

/** White page with the static sync ring: 2x2-cell blocks, black where the keystream bit is set. */
function ringCells(): Uint8Array {
  const cells = new Uint8Array(GRID * GRID).fill(255);
  const blocks = GRID / 2;
  const bits = shake256(utf8ToBytes("EntroSign/ring"), { dkLen: blocks * blocks });
  let i = 0;
  for (let y = 0; y < GRID; y += 2) {
    for (let x = 0; x < GRID; x += 2) {
      if (!inRing(y) && !inRing(x)) continue;
      if ((bits[i >> 3] >> (7 - (i & 7))) & 1) fill(cells, x, y, 2, 0);
      i++;
    }
  }
  return cells;
}

/** Row-major positions of the noise cells: everything but the ring and the header window. */
function fieldCells(): Uint32Array {
  const cells: number[] = [];
  const start = (GRID - WINDOW) / 2;
  const end = start + WINDOW;
  for (let y = 0; y < GRID; y++) {
    for (let x = 0; x < GRID; x++) {
      const header = y >= start && y < end && x >= start && x < end;
      if (!inRing(y) && !inRing(x) && !header) cells.push(y * GRID + x);
    }
  }
  return Uint32Array.from(cells);
}

const ring = ringCells();
const field = fieldCells();

/** Returns the grey level of every cell of frame `n` (0..FRAMES-1) of one slot; the array is reused. */
export function createSeal(token: string, seed: string): (frame: number) => Uint8Array {
  const cells = ring.slice();
  // Pinned to version 2 so the header always spans the same cells.
  const qr = encode(token, { ecc: "M", minVersion: 2, maxVersion: 2, border: 0 });
  const start = (GRID - qr.size * MODULE) / 2;
  qr.data.forEach((row, y) =>
    row.forEach((dark, x) => {
      if (dark) fill(cells, start + x * MODULE, start + y * MODULE, MODULE, 0);
    }),
  );
  const input = new Uint8Array(34);
  input.set(hexToBytes(seed));
  return (frame) => {
    input[32] = frame >> 8;
    input[33] = frame & 255;
    const noise = shake256(input, { dkLen: field.length });
    for (let i = 0; i < field.length; i++) cells[field[i]] = noise[i];
    return cells;
  };
}
