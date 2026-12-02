// Placeholder until the voice is recorded and timed: lets blender/export.mjs export the set textures.
// The real word-by-word shot timeline replaces this file.
export const FPS = 30, TOTAL = 1, XF = 8;
export const SHOTS = [{ id: 'pad', a: 0, b: 0, set: 'pad' }];
export const shotAt = () => SHOTS[0];
export const camAt = () => ({ pos: [0, 2, 30], look: [0, 10, 0], fov: 50, roll: 0 });
export const dofAt = () => ({ focus: 30, cinf: 0 });
export const actorsAt = () => [];
