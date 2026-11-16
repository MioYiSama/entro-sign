import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";
import { expect, test } from "vite-plus/test";

import { createSeal, GRID } from "#lib/seal";

test("paints the frame the server expects", () => {
  // tests/test_seal.py pins the same digest for the same token, seed and frame.
  const seed = bytesToHex(Uint8Array.from({ length: 32 }, (_, i) => i));
  const cells = createSeal("ES2.12.356789012", seed)(7).slice();
  // Blank the header: QR encoders may pick different masks, only its text has to match.
  for (let y = 79; y < 145; y++) cells.fill(255, y * GRID + 79, y * GRID + 145);
  expect(bytesToHex(sha256(cells))).toBe(
    "3d68fae7fad51cf6c338ad039d1a41f875d7b0840acb81f33243bf2bcafc34b6",
  );
});
