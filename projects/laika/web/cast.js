// Story cast: the approved design sheet (laika_cast.js) plus background extras.
export const CAST = {
  laika:    { name: 'Laika', kind: 'dog', coat: '#f8f6f2', patch: '#b9773f', harness: '#c9473c', collar: '#3d6fb5' },
  premier:  { name: 'The Premier', outfit: 'suit', top: '#3b3e4a', tie: '#c0392b', hairStyle: 'bald', weight: 1.12 },
  engineer: { name: 'Chief Engineer', outfit: 'overalls', top: '#d9d2c2', pants: '#4b6b4f', hat: 'flatcap', hatCol: '#4a4038', glasses: 'round' },
  doctor:   { name: 'The Doctor', outfit: 'lab', shirt: '#e5c158', hair: '#4a3222', goatee: '#4a3222' },
  seller:   { name: 'Paper Seller', outfit: 'apron', top: '#6a9e5b', hat: 'cap', hatCol: '#b52a32' },
  kidA:     { name: 'Doctor\'s kid', kid: true, outfit: 'hoodie', top: '#e8b23a', hairStyle: 'pigtails', hair: '#6b4226' },
  kidB:     { name: 'Doctor\'s kid', kid: true, outfit: 'tee', top: '#5aa6c9', hair: '#3a2a22' },
  scientist:{ name: '2002 Scientist', outfit: 'suit', top: '#2d5a8c', shirt: '#f6f3ee', tie: '#e5c158', hair: '#e6e1d8', glasses: 'round', moustache: '#e6e1d8' },
};

Object.assign(CAST, {
  engB:   { outfit: 'overalls', top: '#c9d6e0', pants: '#4f5d6a', hat: 'hardhat', hatCol: '#e8b83a' },
  engC:   { outfit: 'vest', top: '#6b5a48', hair: '#2a1d16', glasses: 'round', moustache: '#2a1d16' },
  aide:   { outfit: 'uniform', hat: 'gendarme' },
  buyerA: { outfit: 'trench', top: '#8a6a4a', hat: 'fedora', hatCol: '#3e3a36' },
  buyerB: { outfit: 'dress', top: '#6b8fb0', hairStyle: 'bun', hair: '#c98a3e' },
  buyerC: { outfit: 'hoodie', top: '#7a4a6a', hat: 'beanie', hatCol: '#c63a2f' },
  seller2:{ outfit: 'apron', top: '#b5523e', hat: 'flatcap', hatCol: '#5a4a3a' },
  aud1:   { outfit: 'suit', top: '#3a4a6a', tie: '#c63a2f', hair: '#2a1d16', glasses: 'round' },
  aud2:   { outfit: 'suit', top: '#6b4a34', shirt: '#f2e6c4', hairStyle: 'bald', beard: '#8a8278' },
  aud3:   { outfit: 'dress', top: '#2f6f5a', hairStyle: 'long', hair: '#e0b04a' },
  aud4:   { outfit: 'suit', top: '#2b2f3d', tie: '#e5c158', hairStyle: 'curly', hair: '#3a2a22' },
  aud5:   { outfit: 'vest', top: '#8e1f24', hair: '#a8743f', glasses: 'aviator' },
  owner:  { outfit: 'tee', top: '#f2c94a', hat: 'cap', hatCol: '#2f6fb0', glasses: 'aviator' },
  cardog: { kind: 'dog', coat: '#e8c28a', patch: '#8a5a34', collar: '#c63a2f' },
  stray:  { kind: 'dog', coat: '#d9d4cc', patch: '#5a4a3a' },
});
