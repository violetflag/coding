// 시드가 있는 의사 난수(mulberry32). 3D와 무관한 곳(쪽 그림의 종이 결 등)에서도 쓴다.
export const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
