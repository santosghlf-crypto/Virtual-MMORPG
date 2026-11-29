# Virtual MMORPG — Palco RPG 2.5D

Fase 1 / Godot 4.6 / GDScript / Android arm64. Sem servidor, regras de RPG específicas ou arte obrigatória.

## Usar
- Importe um cenário PNG/JPEG/WebP e até 16 personagens.
- Toque no personagem para selecionar; arraste somente um personagem já selecionado. Dois dedos deslocam e ampliam o palco. Toque duplo centraliza um personagem.
- Salve ou carregue o palco. O aplicativo também tenta salvar automaticamente ao terminar um gesto e ao ir para segundo plano.
- Apresentar esconde os painéis e bloqueia a edição; voltar ao editor restaura o controle. A câmera permanece disponível.
- Use 30 FPS para reduzir consumo ou 60 FPS para fluidez. No computador, arraste a área vazia para mover a câmera e use a roda para zoom.

## Arquitetura
`scripts/store.gd`: JSON versão 1, validação, cópia privada dos recursos, arquivo temporário e recuperação de um snapshot anterior. `stage.gd`: câmera, input, ordenação Y. `actor.gd`: sprite ancorado aos pés, seleção e sombra. `main.gd`: interface e coordenação. `tests/smoke.gd`: testes sem interface.

Imagens são copiadas para `user://stage/assets` como PNG; fundo reduzido a até 3072 px e personagens até 1024 px. Arquivos de origem até 32 MB. Há um único palco local nesta fase; recursos antigos permanecem no armazenamento para preservar referências. O aplicativo não solicita internet. A perspectiva depende da arte importada; não há geometria 3D real nem oclusão de paredes ainda. Sem camadas editáveis, obstáculos, eventos, áudio, campanhas ou exportação nesta fase. O seletor nativo requer Android 10+.

## Compilar
Abra o projeto no Godot 4.6. O GitHub Actions compila e testa, verifica a assinatura do APK e anexa o artefato quando todos os passos passam. O APK de teste usa assinatura de depuração, que pode variar entre builds; não desinstale o aplicativo com dados importantes sem backup. Ainda não há exportação de backup pelo app. Teste em aparelho físico é necessário antes de considerar o núcleo estável.

## Teste manual em Android
1. Importar PNG transparente, JPG e WebP pelo seletor do Android.
2. Selecionar, arrastar, mover com dois dedos, pinçar e tocar duas vezes.
3. Salvar, encerrar, reabrir e conferir posições e recursos, inclusive após mover o arquivo original.
4. Alternar 30/60 FPS e apresentar; verificar consumo e fluidez em cenas com 1 e 16 personagens.
5. Conferir interrupção por segundo plano e retomada.
