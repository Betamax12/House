"""Cast parameters (approved design sheet v2) + extras."""
ADA = dict(h=1.5, hr=0.165, skin='#eecbb4', face='ada', top='#6d5a4e', sleeve='#6d5a4e', bottom='#4e4440', skirt=1, apron='#d8cdb8', hair='#8a4a2a',
           hairstyle='girl', scarf='#8a6a55', shawl='#5b4a52')
TOM = dict(h=1.12, hr=0.15, skin='#f0d0b8', face='tom', top='#d9d2c0', bottom='#5a4c3e', socks='#6a6a72', hair='#b07040', hairstyle='boy', hat='flatcap',
           hatc='#5a5248', braces=1, shw=0.13)
TOMBED = dict(TOM, hat=None)
MOTHER = dict(h=1.62, hr=0.16, skin='#e2bea4', face='mother', top='#2c3550', sleeve='#2c3550', bottom='#2c3550', skirt=1, hair='#5a3a28', hairstyle='bun', shawl='#7c7a78')
FOREMAN = dict(h=1.78, hr=0.165, skin='#d6a88c', face='foreman', top='#3a3430', sleeve='#3a3430', bottom='#2e2a28', hair='#2a2220', hairstyle='boy',
               hat='bowler', waistcoat='#5a3a2a', shw=0.19)
DOCTOR = dict(h=1.72, hr=0.16, skin='#dcb8a0', face='doctor', top='#22222a', sleeve='#22222a', bottom='#2a2a30', hair='#b8b8b8', hairstyle='grey',
              waistcoat='#3a3a44', coat='#22222a', specs=1, shw=0.17)
GIRLS = [dict(ADA, face='girl1', hair='#3a2a20', scarf='#5a5a4a', shawl='#4a5050', top='#5a5048', sleeve='#5a5048'),
         dict(ADA, face='girl2', hair='#1e1612', scarf='#6a4040', shawl='#504050', top='#4a4050', sleeve='#4a4050', h=1.46),
         dict(ADA, face='girl1', hair='#a87a40', scarf='#4a4a5a', shawl='#5a4a3a', top='#605040', sleeve='#605040', h=1.52),
         dict(ADA, face='girl2', hair='#5a3020', scarf='#3a4a3a', shawl='#3e3a44', top='#504848', sleeve='#504848', h=1.48)]
MEN = [dict(FOREMAN, face='man1', hat='bowler', waistcoat='#3a3a30', top='#3a3a40', sleeve='#3a3a40', h=1.74),
       dict(FOREMAN, face='man1', hat='flatcap', hatc='#4a4640', waistcoat=None, top='#4a3e34', sleeve='#4a3e34', h=1.7)]
LADY = dict(MOTHER, face='girl2', top='#4a2a34', sleeve='#4a2a34', bottom='#4a2a34', hat='bonnet', hatc='#2a2026', shawl=None)
WORKER = dict(h=1.76, hr=0.16, skin='#c89c7c', face='worker', top='#2a4a6a', sleeve='#2a4a6a', bottom='#2a3a50', hair='#1a1410', hairstyle='boy',
              hat='hardhat', hatc='#f0c020', vest_hv=1, respirator=1, shoes='#202020', shw=0.18)
OFFICER = dict(h=1.66, hr=0.16, skin='#e0b49a', face='girl1', top='#f0f0f0', sleeve='#f0f0f0', bottom='#2a3040', hair='#3a2a20', hairstyle='bun',
               hat='hardhat', hatc='#ffffff', vest_hv=1, shoes='#202020', fist='L', shw=0.16)
