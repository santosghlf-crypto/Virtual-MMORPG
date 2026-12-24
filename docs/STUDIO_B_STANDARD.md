# Padrão Studio B Refinado — Virtual Tabletop

**Versão 1.0 • aprovado por Gabriel em 24/12/2026**

Referência oficial: [Complexo SCP C-07 Refinado](https://github.com/santosghlf-crypto/Virtual-MMORPG/commit/54ed32fca7cd275a0ef2f0a067a76838ab3a8ade), com a aparência mostrada nas capturas da Godot. Aplica-se a todos os futuros cenários, sem obrigar a repetir a arquitetura, as cores ou o tema SCP. O preset de campanha define o universo e a atmosfera específicos.

## 1. Identidade artística
- **Ilustração com profundidade.** Objetos 3D devem parecer desenhos pintados que ganharam volume. Contornos escuros, detalhes próprios das superfícies, pinceladas localizadas, contraste legível. Nada de paredes e caixas genéricas com texturas coladas.
- **Forma antes da decoração.** Silhuetas reconhecíveis, chanfros, nichos, pés, puxadores, painéis e elementos reais de cada equipamento. Detalhes seguem a superfície, não são ruído aleatório.
- **Ambientes com identidade narrativa.** Uma sala deve ser reconhecível pela sua função, sem precisar de rótulos. Cores, arquitetura e objetos dependem do contexto. Uma instalação tecnológica não determina a paleta de uma floresta ou templo medieval.

## 2. Composição de mesa
Projetar a planta antes dos objetos. Agrupar e orientar móveis por função, preencher áreas sem obstruir corredores, portas ou miniaturas. Não usar densidade, quantidade de objetos ou tamanho como substitutos de qualidade. Para mundos grandes, dividir em abas independentes quando isso preservar legibilidade e desempenho. Não inventar personagens, eventos ou revelações que o mestre não pediu.

## 3. Luz
Manter iluminação real e localizada sempre que o cenário pedir, usando as opções que o renderizador mobile suporta. Reduzir realces estourados, evitar dupla sombra e procurar transições coerentes. Preservar luz solar em exteriores e perfis internos coerentes. Cenas escuras ou quentes são escolhas narrativas, não regras globais. Testar sombras no motor real e não prometer suavidade ou FPS sem medir.

## 4. Fábrica de produção
1. Briefing narrativo → planta funcional/blueprint → pontos obrigatórios de navegação.
2. Seleção/produção de objetos por função, com geometria otimizada.
3. Inkscape para arte autoral específica; Brushstroke Tools para pigmento nas superfícies compatíveis, convertido em atlas PNG. Em hulls cuboides o método de seis faces já foi verificado; superfícies orgânicas ou outras formas exigem teste UV separado. Reutilizar peças e materiais aprovados somente quando fizerem sentido.
4. Blender exporta GLB autocontido; VSCENE contém colisões e iluminação da engine. O VCAMPAIGN agrupa os mapas sem sobrescrever os anteriores. Não levar geometria de pinceladas em tempo real ao celular.
5. Validar na Godot 4.6 Compatibility, capturar o próprio modelo da entrega com vistas elevadas e detalhe, verificar arte e navegação.

## 5. Critérios de aceite
O preset estruturado [studio_b_refined_v1.json](../factory/presets/studio_b_refined_v1.json) consolida os critérios e limites técnicos. Uma entrega deve incluir cenário jogável, não apenas uma imagem. Texturas internas decodificadas, GLB/proveniência conferidos, navegação e colisões testadas; uma revisão deve preservar pelo menos 80% da área anteriormente acessível e todos os pontos obrigatórios. Para campanhas, testar ordem das abas e preservação dos grupos anteriores.

Antes de entregar, perguntar: **parece uma ilustração? é possível reconhecer a função da sala sem o nome? os itens estão onde seriam usados? as miniaturas circulam com facilidade? a iluminação comunica a atmosfera?**

Os limites no preset refletem as regras atuais e não garantem FPS no Motorola. A campanha de referência contém 125 objetos, 18 pontos de navegação, 176 obstáculos e 23 fontes de luz em três mapas; esses números são referência histórica, não metas fixas. O padrão é a qualidade da composição e da arte, não a contagem.

## 6. Evolução
A campanha aprovada é o mínimo, não o teto. Melhorias futuras devem preservar seus pontos fortes e ser demonstradas com comparação real antes/depois. A aprovação do estilo não implica aprovação de qualquer cenário novo, nem confirmação de desempenho físico no Android.
