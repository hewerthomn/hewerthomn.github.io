# Gerar narração local dos posts

O script usa MLX-Audio com Kokoro no Apple Silicon para gerar arquivos MP3 em lote. Ele lê o texto de cada post Hugo, remove front matter, imagens, links, tabelas Markdown e blocos de código e divide o conteúdo em trechos curtos para reduzir truncamentos.

## O que ele processa

- Cada post publicado com index.md recebe uma faixa pt-BR.mp3.
- Um post só recebe faixa em inglês quando existe um index.en.md correspondente.
- Rascunhos com draft: true são ignorados. Use --include-drafts para incluí-los.
- Alex (pm_alex) é usado para português; Adam (am_adam) para inglês.
- A saída fica em static/audio/posts/<pasta-do-post>/<idioma>.mp3.
- Faixas existentes são puladas. Se a execução for interrompida, rode o mesmo comando novamente para continuar. --force recria as faixas.

O player do post aparece automaticamente no idioma correspondente quando o arquivo MP3 existe. O build do Hugo e o GitHub Actions não executam MLX nem baixam o modelo.

## Requisitos

macOS em Apple Silicon, Python 3.12, o ambiente uv tool mlx-audio, e ffmpeg. O primeiro uso do modelo pode baixar cerca de 330 MB do Hugging Face.

Instale o ffmpeg se necessário:

    brew install ffmpeg

No ambiente MLX-Audio já usado no teste do Kokoro, instale as dependências de texto:

    MLX_TTS_PY="$(uv tool dir)/mlx-audio/bin/python3"
    uv pip install --python "$MLX_TTS_PY" \
      "spacy>=3.8,<4" \
      "misaki[en]" \
      "torch==2.15.0"
    "$MLX_TTS_PY" -m spacy download en_core_web_sm

A versão 2.15.0 do Torch evita o erro torch.jit.script observado com a versão 2.16.0 nesse ambiente.

## Executar

Para gerar todas as faixas disponíveis:

    MLX_TTS_PY="$(uv tool dir)/mlx-audio/bin/python3"
    caffeinate -dimsu "$MLX_TTS_PY" scripts/generate_post_audio.py --all

caffeinate mantém o Mac acordado durante a execução. A geração é sequencial e pode levar algum tempo; o terminal mostra o post e o trecho atual.

Para testar ou gerar apenas um post:

    caffeinate -dimsu "$MLX_TTS_PY" scripts/generate_post_audio.py --slug 1-ondebus
    caffeinate -dimsu "$MLX_TTS_PY" scripts/generate_post_audio.py --slug ondebus --lang en-US

Prévia sem carregar o modelo:

    "$MLX_TTS_PY" scripts/generate_post_audio.py --all --dry-run

## Depois da geração

Ouça algumas faixas antes de adicioná-las ao site. Se estiverem boas, confira e inclua os arquivos no branch atual:

    git status --short static/audio
    git add static/audio
    git commit -m "Add generated blog post audio"

Os arquivos gerados ficam versionados no repositório e entram no site no deploy normal do Hugo. O script grava apenas os MP3s em static/audio; não modifica os textos dos posts nem publica o site. Revise as faixas antes de adicioná-las.

O phonemizer pode mostrar avisos de contagem de palavras, especialmente em português. Eles não interrompem a geração, mas o aviso Truncating len(ps) indica que o texto de um trecho passou do limite de fonemas do Kokoro e o áudio daquele trecho pode ter sido cortado. O padrão de 300 caracteres reduz esse risco. Tabelas Markdown são omitidas da narração porque saídas numéricas e código podem expandir muito no phonemizer. Se aparecer esse aviso, refaça a faixa afetada com um limite menor e --force, por exemplo: --slug 2-getlonlat --lang pt-BR --max-chars 250 --force.
