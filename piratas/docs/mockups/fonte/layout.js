// Medidas da ilha Sucata (studs). Base dos mockups e, depois, do terreno em blocos.
// X = leste, Z = sul (no mapa, Z cresce para baixo). Andar no Roblox = 16 studs/s.
window.LAYOUT = {
  ilha: { largura: 2400, altura: 2000 },
  andar: 16,
  regioes: [
    { id: "porto",   nome: "Porto dos Caídos",   x: -220, z: 780,  r: 230, cor: "#C98B4A", alt: 8 },
    { id: "praia",   nome: "Praia dos Destroços", x: 470,  z: 690,  r: 260, cor: "#E8CF8E", alt: 4 },
    { id: "mata",    nome: "Mata Encharcada",    x: -660, z: 40,   r: 390, cor: "#3E8F5A", alt: 30 },
    { id: "cidade",  nome: "Cidade Afogada",     x: 720,  z: -80,  r: 360, cor: "#4F8FA8", alt: -6 },
    { id: "espinhaco", nome: "Espinhaço",        x: 20,   z: -330, r: 300, cor: "#8C7F72", alt: 420 },
    { id: "pe",      nome: "Pé da Cascata",      x: 0,    z: -770, r: 260, cor: "#7FD6E6", alt: 10 },
  ],
  caminhos: [
    ["porto", "praia"], ["porto", "mata"], ["praia", "cidade"], ["mata", "espinhaco"],
    ["cidade", "espinhaco"], ["espinhaco", "pe"], ["mata", "pe"], ["porto", "espinhaco"]
  ],
};
