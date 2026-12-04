// Story cast: the approved design sheet (pick6_cast.js) plus new background extras (never reused from older videos).
export const CAST = {
  chris:    { name: 'Chris (the coder)', outfit: 'hoodie', top: '#3a5a8f', hairStyle: 'curly', hair: '#5a3a24', glasses: 'round' },
  derrick:  { name: 'Derrick (the bettor)', outfit: 'tee', top: '#e0763a', hat: 'cap', hatCol: '#2a7a4a', goatee: '#2a1d16' },
  glen:     { name: 'Glen (the friend)', outfit: 'tee', top: '#8a3a7a', hairStyle: 'spiky', hair: '#d8a640', weight: 1.1 },
  clerk:    { name: 'OTB clerk', outfit: 'suit', top: '#2f8f8a', shirt: '#f6f3ee', tie: '#e0a01a', hairStyle: 'long', hair: '#8a4a2a' },
  official: { name: 'Racing official', outfit: 'suit', top: '#8a6a3a', shirt: '#f6f3ee', tie: '#2f5aa0', hat: 'fedora', hatCol: '#5a4632', moustache: '#3a2a22' },
  jockey:   { name: 'Jockey', outfit: 'tee', top: '#f2c230', hat: 'cap', hatCol: '#d23a3a', kid: true },
  volponi:  { name: 'Volponi (43-1)', kind: 'horse', coat: '#9a6438', mane: '#2a1d16', cloth: '#1f6a3a', clothText: 'V', sock: true },
};
Object.assign(CAST, {
  // race-day crowd + reporters (new extras for this video)
  y1: { outfit: 'tee', top: '#f2c94a', hat: 'cap', hatCol: '#1f4fa8' },
  y2: { outfit: 'dress', top: '#e86ab0', hairStyle: 'long', hair: '#3a2a22' },
  y3: { outfit: 'suit', top: '#5a6b8a', shirt: '#f6f3ee', tie: '#c62f2f', hairStyle: 'bald', moustache: '#6a5a4a' },
  y4: { outfit: 'hoodie', top: '#c9473c', hairStyle: 'spiky', hair: '#1d1512' },
  y5: { outfit: 'dress', top: '#5aa6c9', hairStyle: 'bun', hair: '#d8d4cc', glasses: 'round' },
  y6: { outfit: 'vest', top: '#3aa05a', hat: 'straw' },
  y7: { outfit: 'tee', top: '#f4efe2', hat: 'flatcap', hatCol: '#6b5a48', beard: '#5a4a3a' },
  y8: { outfit: 'suit', top: '#d9c27a', shirt: '#f6f3ee', tie: '#1f6a3a', hairStyle: 'curly', hair: '#2a1d16' },
  rep1: { outfit: 'trench', top: '#7a8a9a', hat: 'fedora', hatCol: '#2a2a30', glasses: 'aviator' },
  rep2: { outfit: 'suit', top: '#a04a6a', shirt: '#f2e6c4', hairStyle: 'long', hair: '#e0a040' },
  judge: { outfit: 'suit', top: '#1d1a22', shirt: '#f6f3ee', tie: '#1d1a22', hairStyle: 'long', hair: '#d8d4cc', glasses: 'round' },
  // other jockeys (silks) and racehorses
  j1: { kid: true, outfit: 'tee', top: '#2f8fd0', hat: 'cap', hatCol: '#f4efe2' },
  j2: { kid: true, outfit: 'tee', top: '#e86ab0', hat: 'cap', hatCol: '#2a2a30' },
  j3: { kid: true, outfit: 'tee', top: '#f4efe2', hat: 'cap', hatCol: '#3aa05a' },
  j4: { kid: true, outfit: 'tee', top: '#8a3a7a', hat: 'cap', hatCol: '#f2c230' },
  h1: { kind: 'horse', coat: '#3a2a22', mane: '#1a1210', cloth: '#1f4fa8', clothText: '1', blaze: false },
  h2: { kind: 'horse', coat: '#c9a070', mane: '#f4efe6', cloth: '#c62f2f', clothText: '2' },
  h3: { kind: 'horse', coat: '#7a4a2a', mane: '#2a1d16', cloth: '#f2c230', clothText: '3', sock: true },
  h4: { kind: 'horse', coat: '#5a5a62', mane: '#2a2a30', cloth: '#8a3a7a', clothText: '4', blaze: false },
});
