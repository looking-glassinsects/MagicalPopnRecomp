# LakeSnes (vendored)

The `snes/` core of [LakeSnes](https://github.com/angelo-wf/LakeSnes) by angelo_wf, from the commit
listed in `UPSTREAM_COMMIT`. MIT licence, see `LICENSE.txt`.

It provides the SNES hardware: the PPU, the SPC700 + S-DSP, DMA/HDMA, timers, joypads and
cartridge mapping. Its 65816 interpreter is used by the build-time trace profiler, and at
runtime only as a fallback for code the build didn't recompile.

## Local changes

Marked `[widescreen]` or `[recomp]` in the code.

`ppu.c` / `ppu.h`:
- extra columns on each side of the 256-pixel picture (widescreen): a wider output buffer,
  sprites with the wider X range, per-layer extension control, and a hook through which the host
  supplies tile data for the extra columns
- lines are drawn layer by layer into buffers and then combined, instead of dot by dot, which is
  several times faster and gives the same picture; the dot-by-dot code remains for the modes the
  fast path doesn't cover
- helpers for motion smoothing's in-between pictures (finer brightness steps, parts of a line)

`snes.c` / `snes.h`:
- a vblank-start hook, which the host uses to present the finished frame and set the controller
  state right before the auto-joypad read
- stretches of a line where nothing happens are run in one batch, with the same timing
- optional inserted lines that give the game more CPU time per frame (menu: Remove slowdown)

`snes_other.c`: header sizes that would shift out of range are ignored, and `snes_checkState`.

Loading a state keeps values that index tables in range, so a damaged file can't crash the game
(`snes.c`, `dma.c`, `dsp.c`, `ppu.c`).
