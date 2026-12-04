// Story cast: the approved design sheet (saltcoffee_cast.js) plus new background extras for the tongue and party worlds (never reused).
export const CAST = {
  ben:      { name: 'Old Ben', outfit: 'cardigan', top: '#8a6a4a', shirt: '#e9e2cf', hairStyle: 'bald', hair: '#f2f0ea', moustache: '#b9b2a6', pants: '#5a5f6b' },
  daughter: { name: 'Ana (his daughter)', outfit: 'dress', top: '#d9534f', hairStyle: 'bun', hair: '#3a2418' },
  dad:      { name: 'Marco (son-in-law)', outfit: 'tee', top: '#3f8f6f', hair: '#1e1714', goatee: '#1e1714', pants: '#33415c' },
  grandson: { name: 'Leo (grandson, films it)', outfit: 'hoodie', top: '#f2b733', hairStyle: 'spiky', hair: '#2a1d16', kid: true },
  granddau: { name: 'Pia (granddaughter)', outfit: 'dress', top: '#8a5bc4', hairStyle: 'pigtails', hair: '#4a2c1c', kid: true },
};
Object.assign(CAST, {
  // inside the mouth: bitter sensors (olive), sweet sensors (pink), the coffee's own flavours
  bs1: { kid: true, outfit: 'tee', top: '#6a7a2a', hat: 'beanie', hatCol: '#3e4a1a' },
  bs2: { kid: true, outfit: 'tee', top: '#5a6a2a', hairStyle: 'spiky', hair: '#3e4a1a' },
  bs3: { kid: true, outfit: 'tee', top: '#7a8a3a', hat: 'beanie', hatCol: '#4e5a22' },
  bs4: { kid: true, outfit: 'tee', top: '#62722a', hairStyle: 'curly', hair: '#2e3a12' },
  sw1: { kid: true, outfit: 'dress', top: '#f28ab0', hairStyle: 'pigtails', hair: '#e86ab0' },
  sw2: { kid: true, outfit: 'tee', top: '#f6a8c8', hat: 'cap', hatCol: '#e8506a' },
  choc: { outfit: 'suit', top: '#5a3420', shirt: '#efe0c8', tie: '#a06a3a', hat: 'bowler', hatCol: '#3a2010', moustache: '#3a2010' },
  cara: { outfit: 'dress', top: '#e0a040', hairStyle: 'long', hair: '#c07020' },
  // the party (the analogy)
  loud: { outfit: 'tee', top: '#ff6a2a', hat: 'cap', hatCol: '#2a2a30', goatee: '#2a1d16', weight: 1.15 },
  host: { outfit: 'tee', top: '#3aa0d0', hairStyle: 'curly', hair: '#2a1d16' },
  g1:   { outfit: 'dress', top: '#e8e04a', hairStyle: 'long', hair: '#5a2a1a' },
  g2:   { outfit: 'hoodie', top: '#9a4ad0', hairStyle: 'spiky', hair: '#f2c230' },
  g3:   { outfit: 'suit', top: '#2f8f6f', shirt: '#f6f3ee', tie: '#f2c230', hairStyle: 'bald', hair: '#3a2a22', moustache: '#3a2a22' },
});
